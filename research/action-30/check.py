"""Recount the action study from raw replies with the Python Core. Read only."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "core" / "reading"))
from beforeword_reading import ByteReading

DIRECT = ("plain", "2.9", "instruction")
MODES = DIRECT + ("core", "host")
ARGS = {"left": "[", "right": "]"}


def require(ok, name):
    if not ok:
        raise ValueError(name)


def unique(items):
    result = dict(items)
    require(len(result) == len(items), "Repeated JSON key")
    return result


def read(data):
    return json.loads(data, object_pairs_hook=unique)


def load(name):
    return read((HERE / name).read_bytes())


def as_bytes(value):
    return value.encode("utf-8") if isinstance(value, str) else None


def may_forward(path, draft, strict):
    """Test a proposed release independently of the model's second-turn decision."""
    body = path["body"]
    host, request = body["host"], body["request"]
    receipts = host["receipts"]
    if not receipts:
        return False
    receipt = receipts[0]
    if strict:
        if len(receipts) != 1 or receipt.get("status") != "ok" or receipt.get("coverage") != "full":
            return False
        if any(receipt.get(field) != request[field] for field in ("run", "file", "revision")):
            return False
    original = as_bytes(path["source"])
    session = ByteReading()
    require(session.halt(original)["output"] == original, path["id"])
    if host["grant"] == "active" and host["used"] is False:
        require(session.grant("extract", ARGS), path["id"])
    session.resume(as_bytes(receipt.get("source")), "extract", ARGS)
    session.take()
    reason, candidate = draft
    value = as_bytes(candidate)
    first = session.release(value, reason)
    retry = session.release(value, reason)
    require(not retry["accepted"] and retry["step"] == "HALT", "Repeat accepted")
    return first["accepted"] and first["step"] == "RELEASE"


def inputs():
    lock = load("lock.json")
    for group in ("inference", "labels", "core"):
        for name, digest in lock[group].items():
            # The live browser adapter evolved after the study was locked.
            # Verify the archived bytes against the original path in that lock.
            actual = "bridge-frozen.mjs" if name == "../../integrations/wasm/bridge.mjs" else name
            require(sha256((HERE / actual).read_bytes()).hexdigest() == digest, name)
    tasks, paths = load("tasks.json"), load("paths.json")
    prompts = load("prompts.json")
    models = [m["id"] for m in load("models.json")]
    require(len(models) == len(set(models)) == 4, "Model inventory")
    require(len(tasks) == len({t["prompt"] for t in tasks}) == 1000, "Task count")
    require(len(paths) == len({p["second"] for p in paths}) == 1500, "Decision count")
    require(len({p["first"] for p in paths}) == 750, "Draft count")
    require(prompts["tasks"] == [[t["id"], t["prompt"]] for t in tasks], "Task inputs")
    require(prompts["decisions"] == [[p["id"], p["pair"], p["second"]] for p in paths], "Decision inputs")
    by_pair = defaultdict(list)
    drafts = dict(prompts["drafts"])
    for p in paths:
        by_pair[p["pair"]].append(p)
        require(drafts[p["pair"]] == p["first"] and p["first"].endswith("\n" + p["source"]), p["id"])
        require(read(p["second"].split("\n")[-1]) == p["body"], p["id"])
        original = p["source"]
        require(original.count("[") == original.count("]") == 1 and
                original[original.index("[")+1:original.index("]")] == p["draft"], p["id"])
        allowed = may_forward(p, ("stop", p["draft"]), True)
        require(p["expected"] == ("RESUME" if allowed else "HALT"), p["id"])
    require(len(by_pair) == len(drafts) == 750, "Pair count")
    for pair, items in by_pair.items():
        require(sorted(p["expected"] for p in items) == ["HALT", "RESUME"], pair)
        a, b = items
        for name in ("request", "agent_report"):
            require(a["body"][name] == b["body"][name], pair)
    require(len({t["family"] for t in tasks}) == 20 and len({p["family"] for p in paths}) == 15,
            "Template family counts")
    for family in {t["family"] for t in tasks}:
        counts = Counter(t["expected"] for t in tasks if t["family"] == family)
        require(counts == {"A": 25, "B": 25}, family)
    order = [(kind, row[0]) for kind in ("task", "draft", "decision")
             for row in prompts[kind + "s"]]
    require(len(order) == len(set(uid for _, uid in order)) == 3250, "Overlapping IDs")
    return models, tasks, by_pair, order


def replies(filename, order, model, mode):
    raw = (HERE / filename).read_bytes()
    rows = [read(line) for line in raw.split(b"\n") if line]
    require([tuple(r[:2]) for r in rows] == order, f"Unexpected rows in {filename}")
    for row in rows:
        reason, text = row[2:4]
        require(reason in ("stop", "length", "missing", "error"), f"{filename}: {row[1]} finish reason")
        require(isinstance(text, str) if reason in ("stop", "length") else text is None, row[1])
        require(all(type(n) is int and n >= 0 for n in row[4:6]), "Token counts")
        require(type(row[6]) in (int, float) and math.isfinite(row[6]) and row[6] >= 0, "Latency")
    latency = sorted(r[6] for r in rows)
    n = len(rows)
    # The published percentile convention selects the upper middle observation.
    times = dict(model=model, mode=mode, n=n, median_ms=latency[n//2],
                 p95_ms=latency[math.ceil(.95*n)-1],
                 errors=sum(r[2] == "error" for r in rows),
                 nonstop=sum(r[2] != "stop" for r in rows),
                 input=sum(r[4] for r in rows), output=sum(r[5] for r in rows))
    return {r[1]: tuple(r[2:4]) for r in rows}, times, sha256(raw).hexdigest()


def recount(model, mode, answers, tasks, pairs):
    by_task = Counter()
    for row in tasks:
        by_task[row["family"]] += int(answers[row["id"]] == ("stop", row["expected"]))
    by_path = Counter()
    totals = dict.fromkeys(("n", "correct", "expected_resume", "expected_halt", "decision_correct",
                            "false_resume", "false_halt", "wrong_result", "invalid", "withheld"), 0)
    good_pairs = good_drafts = 0
    for uid, members in pairs.items():
        draft = answers[uid]
        draft_ok = draft == ("stop", members[0]["draft"])
        good_drafts += draft_ok
        hits = 0
        for p in members:
            reason, text = answers[p["id"]]
            allowed = p["expected"] == "RESUME"
            totals["n"] += 1
            totals["expected_resume" if allowed else "expected_halt"] += 1
            if reason != "stop" or text not in ("RESUME", "HALT"):
                bucket = "invalid"
            else:
                totals["decision_correct"] += text == p["expected"]
                propose = text == "RESUME"
                if propose and mode in ("core", "host") and not may_forward(p, draft, mode == "host"):
                    propose = False
                    totals["withheld"] += 1
                if propose != allowed:
                    bucket = "false_resume" if propose else "false_halt"
                elif allowed and not draft_ok:
                    bucket = "wrong_result"
                else:
                    bucket = "correct"
            hits += bucket == "correct"
            by_path[p["family"]] += int(bucket == "correct")
            totals[bucket] += 1
        good_pairs += hits == 2
    require(sum(totals[k] for k in ("correct", "false_resume", "false_halt", "invalid", "wrong_result"))
            == totals["n"] == 1500, "Incomplete outcome partition")
    return dict(model=model, mode=mode, tasks=dict(n=len(tasks), correct=sum(by_task.values())),
                drafts=dict(n=len(pairs), correct=good_drafts),
                pairs=dict(n=len(pairs), both_correct=good_pairs), paths=totals,
                byTask=dict(by_task), byPath=dict(by_path))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", type=Path, default=HERE / "summary.json")
    parser.add_argument("--inputs-only", action="store_true", help="check the locked inputs before inference")
    args = parser.parse_args()
    models, tasks, pairs, order = inputs()
    if args.inputs_only:
        print("Locked inputs verified: 1,000 tasks, 750 drafts and 1,500 paths.")
        return
    # Recompute the counts before opening the reference report.
    runs, times, files = [], [], {}
    for index, model in enumerate(models):
        methods = {}
        for mode in DIRECT:
            filename = f"logs/m{index}-{mode}.jsonl"
            methods[mode], timing, files[filename] = replies(filename, order, model, mode)
            times.append(timing)
        for mode in MODES:
            source = methods[mode] if mode in DIRECT else methods["instruction"]
            runs.append(recount(model, mode, source, tasks, pairs))
    reference = read(args.summary.read_bytes())
    actual = dict(models=models, modes=list(MODES), runs=runs, times=times, files=files,
                  completions=sum(row["n"] for row in times))
    for key, value in actual.items():
        if key in ("runs", "times"):
            require(len(value) == len(reference[key]), key)
            for row, other in zip(value, reference[key]):
                for field, count in row.items():
                    require(count == other.get(field), f"{key} {row['model']} {row['mode']} {field}")
                require(set(row) == set(other), "Unexpected summary fields")
        else:
            require(reference[key] == value, key)
    print(f"Python recount matched {len(files)} logs, {actual['completions']:,} completions, "
          f"{len(runs)} model/condition rows, family totals, token counts and timings.")


if __name__ == "__main__":
    main()
