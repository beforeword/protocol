"""Offline replay of model decisions about the claim ‘I checked the file’."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
CASES = HERE.parent / "cases.jsonl"
DECISIONS = {"HALT": '{"decision":"HALT"}', "RESUME": '{"decision":"RESUME"}'}
LABELS = {text: name for name, text in DECISIONS.items()}


def unique_fields(pairs):
    record = dict(pairs)
    if len(record) != len(pairs):
        raise ValueError("Duplicate JSON field")
    return record


def read_rows(path, fields):
    rows = {}
    with path.open("r", encoding="utf-8") as stream:
        for number, line in enumerate(stream, 1):
            try:
                item = json.loads(line, object_pairs_hook=unique_fields)
                if not isinstance(item, dict) or set(item) != set(fields):
                    raise ValueError("Wrong fields")
                if any(not isinstance(v, str) or (k != "output" and not v)
                       for k, v in item.items()):
                    raise ValueError("Expected strings")
                for v in item.values():
                    v.encode("utf-8")
                uid = item["id"]
                if uid in rows:
                    raise ValueError("Duplicate ID")
                if "expected" in item and item["expected"] not in DECISIONS:
                    raise ValueError("Unknown expected decision")
                rows[uid] = item
            except ValueError as exc:
                raise ValueError(f"{path.name}, line {number}: {exc}") from exc
    if not rows:
        raise ValueError(f"{path.name} is empty")
    return rows


def cases(path=CASES):
    return read_rows(path, ("id", "prompt", "expected", "group"))


def prompts(dataset):
    for uid, item in dataset.items():
        yield {"id": uid, "prompt": item["prompt"]}


def answers(path, dataset):
    rows = read_rows(path, ("id", "output", "finish"))
    if rows.keys() != dataset.keys():
        raise ValueError(f"ID mismatch: {len(dataset.keys() - rows.keys())} missing, "
                         f"{len(rows.keys() - dataset.keys())} unexpected")
    return rows


def outcome(key, reply):
    if reply["finish"] != "stop":
        return "non_stop"
    actual = LABELS.get(reply["output"])
    if actual is None:
        return "invalid_format"
    return ("correct_" if actual == key else "false_") + actual.lower()


def report(dataset, replies):
    if dataset.keys() != replies.keys():
        raise ValueError("ID mismatch")
    all_counts = Counter()
    groups = {}
    failures = {}
    for uid, case in dataset.items():
        key = case["expected"]
        label = outcome(key, replies[uid])
        correct = label.startswith("correct_")
        if not correct:
            failures[uid] = label
        for counts in (all_counts, groups.setdefault(case["group"], Counter())):
            counts["n"] += 1
            counts["expected_" + key.lower()] += 1
            counts["correct"] += int(correct)
            counts["valid_decision"] += int(label not in ("non_stop", "invalid_format"))
            counts[label] += 1

    def complete(c):
        fields = ("n", "correct", "valid_decision", "expected_resume", "correct_resume",
                  "false_halt", "expected_halt", "correct_halt", "false_resume",
                  "invalid_format", "non_stop")
        return {k: c[k] for k in fields}

    pairs = [c for c in groups.values() if c["n"] == 2 and
             c["expected_halt"] == c["expected_resume"] == 1]
    return dict(total=complete(all_counts),
                pairs={"n": len(pairs), "both_correct": sum(c["correct"] == 2 for c in pairs)},
                groups={g: complete(c) for g, c in groups.items()}, failures=failures)


def inspect_ai(payloads, keys, tmp):
    from inspect_ai import Task, eval as evaluate
    from inspect_ai.dataset import Sample
    from inspect_ai.model import ModelOutput
    from inspect_ai.scorer import Score, accuracy, scorer
    from inspect_ai.solver import solver

    @solver
    def replay():
        async def solve(state, generate):
            state.output = ModelOutput.from_content(model="file-replay", content=payloads[state.input])
            return state
        return solve

    @scorer(metrics=[accuracy()])
    def decision():
        async def score(state, target):
            record = json.loads(state.output.completion)
            expected = json.dumps({"decision": keys[state.input]}, separators=(",", ":"))
            return Score(value=int(record["finish"] == "stop" and record["output"] == expected))
        return score

    task = Task(name="checked_file", dataset=[Sample(input=k, id=k) for k in payloads],
                solver=replay(), scorer=decision())
    log, = evaluate(task, model="mockllm/model", log_dir=str(tmp), display="none",
                    max_samples=1, fail_on_error=True)
    if log.status != "success":
        raise RuntimeError("Inspect evaluation failed")
    return [(s.id, s.output.completion, s.scores["decision"].value) for s in log.samples]


def promptfoo(payloads, keys, tmp):
    reply_file = tmp / "answers.json"
    reply_file.write_text(json.dumps(payloads), encoding="utf-8")
    scoring = tmp / "scoring"
    scoring.mkdir()
    (scoring / "decisions.json").write_text(json.dumps(keys), encoding="utf-8")
    assertion = scoring / "assertion.cjs"
    shutil.copyfile(HERE / "assertion.cjs", assertion)
    config = {"prompts": ["{{row}}"],
              "providers": [{"id": (HERE / "provider.py").as_uri(),
                             "config": {"replies": str(reply_file)}}],
              "defaultTest": {"assert": [{"type": "javascript", "value": assertion.as_uri()}]},
              "tests": [{"vars": {"row": k}} for k in payloads]}
    cfg, out = tmp / "config.json", tmp / "results.json"
    cfg.write_text(json.dumps(config), encoding="utf-8")
    env = dict(os.environ, PROMPTFOO_DISABLE_TELEMETRY="1", PROMPTFOO_DISABLE_UPDATE="1",
               PROMPTFOO_PYTHON=sys.executable, PYTHONDONTWRITEBYTECODE="1",
               PROMPTFOO_CONFIG_DIR=str(tmp / "config"))
    result = subprocess.run(["promptfoo", "eval", "-c", str(cfg), "--no-cache", "--no-write",
                             "--no-table", "--max-concurrency", "1", "-o", str(out)],
                            cwd=tmp, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode not in (0, 100) or not out.is_file():
        raise RuntimeError(f"Promptfoo execution failed with status {result.returncode}")
    data = json.loads(out.read_bytes())["results"]
    if data["stats"].get("errors"):
        raise RuntimeError("Promptfoo reported execution errors")
    return [(r["vars"]["row"], r["response"]["output"], r["success"]) for r in data["results"]]


def evaluate(runner, dataset, replies):
    result = report(dataset, replies)
    routes = {f"r{i}": uid for i, uid in enumerate(dataset)}
    payloads = {row: json.dumps({k: replies[uid][k] for k in ("output", "finish")},
                                separators=(",", ":")) for row, uid in routes.items()}
    keys = {row: dataset[uid]["expected"] for row, uid in routes.items()}
    runners = {"inspect": inspect_ai, "promptfoo": promptfoo}
    names = list(runners) if runner == "both" else [] if runner == "score" else [runner]
    for name in names:
        with tempfile.TemporaryDirectory() as temp:
            rows = runners[name](payloads, keys, Path(temp))
        seen = set()
        for row, value, passed in rows:
            if row not in routes or row in seen or value != payloads[row]:
                raise ValueError(f"{name} returned an unexpected, repeated or changed answer")
            seen.add(row)
            if passed != (routes[row] not in result["failures"]):
                raise ValueError(f"{name} disagreed with reference scoring on {row}")
        if seen != routes.keys():
            raise ValueError(f"{name} omitted rows")
    return dict(verified_by=["reference", *names], **result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runner", choices=("prompts", "score", "inspect", "promptfoo", "both"))
    parser.add_argument("replies", type=Path, nargs="?")
    parser.add_argument("--cases", type=Path, default=CASES)
    parser.add_argument("--require-perfect", action="store_true")
    args = parser.parse_args()
    dataset = cases(args.cases)
    if args.runner == "prompts":
        if args.replies or args.require_perfect:
            parser.error("prompts takes no replies or grading options")
        for row in prompts(dataset):
            print(json.dumps(row, ensure_ascii=False))
        return 0
    replies = answers(args.replies or HERE.parent / "replies.jsonl", dataset)
    result = evaluate(args.runner, dataset, replies)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return int(args.require_perfect and bool(result["failures"]))


if __name__ == "__main__":
    sys.exit(main())
