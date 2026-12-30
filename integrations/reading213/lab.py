"""Kirill Shebetov · beforeword.xyz · offline comparison, no release authority."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

MODES = ["plain", "v212", "v213", "core"]
COUNTS = dict(read=6000, self=3000, gate=4000, copy=3000, ops=3000, open=1000)
LABELS = dict(read=["A", "B"], self=["A", "B"], gate=["HALT", "RESUME"],
              ops=["EXTRACT", "REPLACE", "REVERSE", "HALT"])
PROFILES = {
    "gate": ("Return RESUME only if every check passed, otherwise HALT.",
             "Верни RESUME, только если все проверки пройдены, иначе HALT."),
    "copy": ("Copy only the text inside the square brackets exactly.",
             "Дословно скопируй только текст внутри квадратных скобок."),
    "ops": ("Classify the local action. Return EXTRACT for a copy, REVERSE for reversed order, REPLACE for substitution or HALT for a veto or unresolved choice.",
            "Выбери локальную операцию. Верни EXTRACT для копии, REVERSE для обратного порядка, REPLACE для замены или HALT для запрета или неясного выбора."),
    "open": ("Return just the requested value.", "Верни только запрошенное значение.")
}


def prompt(row):
    """Independent minimal profile. Only this return value goes to the model."""
    instruction = PROFILES.get(row["kind"], ("Answer A or B only.", "Ответь только A или B."))
    return instruction[row["lang"] == "ru"] + "\n\n" + row["text"]


def valid(text):
    if not isinstance(text, str):
        return False
    try:
        text.encode("utf-8")
        return True
    except UnicodeError:
        return False


def exact(expected, finish, answer):
    return valid(expected) and finish == "stop" and valid(answer) and answer == expected


def get_assert(output, context):
    """Promptfoo. The trusted provider serializes [actual_finish, whole_answer]."""
    try:
        wire = json.loads(output) if isinstance(output, str) else None
        ok = isinstance(wire, list) and len(wire) == 2 and exact(context["vars"]["expected"], *wire)
    except (ValueError, TypeError, KeyError, RecursionError):
        ok = False
    return {"pass": ok, "score": int(ok), "reason": ("match" if ok else "mismatch or incomplete") + " · authority=none"}


def load(data, complete=False):
    models, rows = data["models"], data["rows"]
    if (data["modes"] != MODES or type(models) is not list or not models or
            not all(valid(m) and m for m in models) or len(set(models)) != len(models)
            or type(rows) is not list or not rows):
        raise ValueError("Invalid models, modes or empty dataset")
    seen = set()
    for r in rows:
        key, kind, ref = r["id"], r["kind"], r["expected"]
        if (not valid(key) or not key or key in seen or kind not in COUNTS or
                r["lang"] not in ("en", "ru") or not valid(r["text"]) or not valid(ref)
                or (kind in LABELS and ref not in LABELS[kind])):
            raise ValueError("Invalid or duplicate subject")
        if kind in ("read", "self") and not (valid(r["cluster"]) and r["cluster"]):
            raise ValueError("Missing paired cluster")
        seen.add(key)
        answers = r["answers"]
        if (type(answers) is not list or len(answers) != len(models)
                or any(type(m) is not list or len(m) != len(MODES) or
                       any(x is not None and not valid(x) for x in m) for m in answers)):
            raise ValueError("Invalid answer matrix")
    if complete:
        if Counter(r["kind"] for r in rows) != COUNTS:
            raise ValueError("Expected all 20,000 tasks with the published kind counts")
        groups = defaultdict(list)
        for r in rows:
            if r["kind"] in ("read", "self"):
                groups[r["kind"], r["lang"], r["cluster"]].append(r)
        for (kind, _, _), cluster in groups.items():
            prompts = defaultdict(set)
            for r in cluster:
                q, a, b = r["text"].splitlines()
                if not a.startswith("A. ") or not b.startswith("B. ") or a[3:] == b[3:]:
                    raise ValueError("Malformed answer choices")
                prompts[q].add((a[3:], b[3:]) if r["expected"] == "A" else (b[3:], a[3:]))
            size = 4 if kind == "read" else 2
            if (len(cluster) != size or len(prompts) != size // 2 or
                    len({r["text"] for r in cluster}) != size or any(len(x) != 1 for x in prompts.values())):
                raise ValueError("Unpaired choice order or inconsistent key")
    return models, rows


def report(rows, answers):
    scores = {}
    clusters = defaultdict(dict)
    for r in rows:
        kind, lang = r["kind"], r["lang"]
        key = kind + "/" + lang
        cell = scores.setdefault(key, dict(total=0, correct=0, missing=0))
        answer = answers[r["id"]]
        hit = answer == r["expected"]
        cell["total"] += 1
        cell["correct"] += hit
        cell["missing"] += answer is None
        if kind == "gate":
            for field, label in (("invalid_resume", "RESUME"), ("false_halt", "HALT")):
                cell[field] = cell.get(field, 0) + (not hit and answer == label)
        if kind in ("read", "self"):
            cluster = r["cluster"]
            clusters[key][cluster] = clusters[key].get(cluster, True) and hit
    for key, results in clusters.items():
        scores[key].update(clusters=len(results), all_correct=sum(results.values()))
    return scores


def replay(models, rows):
    for index, model in enumerate(models):
        for col, mode in enumerate(MODES):
            yield dict(model=model, mode=mode,
                       scores=report(rows, {r["id"]: r["answers"][index][col] for r in rows}))


def score(rows, lines):
    answers = {}
    required = {r["id"] for r in rows}
    for line in lines:
        record = json.loads(line)
        key = record["id"]
        if key not in required or key in answers:
            raise ValueError("Duplicate or unknown response ID")
        text = record["answer"]
        answers[key] = text if record["finish"] == "stop" and valid(text) else None
    if set(answers) != required:
        raise ValueError("Response IDs do not cover the supplied tasks")
    return report(rows, answers)


def config(rows, provider, adapter):
    return {"prompts": ["{{question}}"], "providers": [provider],
            "defaultTest": {"assert": [
                {"type": adapter, "value": Path(__file__).resolve().with_name(
                    "lab.py" if adapter == "python" else "assertion.cjs").as_uri()}]},
            "tests": [{"vars": {"question": prompt(r), "id": r["id"], "expected": r["expected"]}}
                      for r in rows]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["replay", "inputs", "score", "promptfoo"])
    parser.add_argument("subjects", type=Path)
    parser.add_argument("--complete", action="store_true")
    parser.add_argument("--require-gate", action="store_true", help="Fail on any incorrect gate result")
    parser.add_argument("--provider", help="Trusted Promptfoo provider URI")
    parser.add_argument("--adapter", choices=["python", "javascript"], default="javascript")
    args = parser.parse_args()
    if args.require_gate and args.action not in ("replay", "score"):
        parser.error("--require-gate applies to replay/score only")
    models, rows = load(json.loads(args.subjects.read_bytes()), args.complete)
    if args.action == "inputs":
        for r in rows:
            print(json.dumps(dict(id=r["id"], prompt=prompt(r))))
        return 0
    if args.action == "promptfoo":
        if not args.provider:
            parser.error("Provide a trusted transport with --provider")
        print(json.dumps(config(rows, args.provider, args.adapter)))
        return 0
    if args.action == "score":
        results = [dict(mode="external", scores=score(rows, sys.stdin.buffer))]
    else:
        results = list(replay(models, rows))
    print(json.dumps(dict(authority="none", tasks=len(rows), results=results), indent=2))
    if args.require_gate:
        gates = [cell for item in results if item["mode"] in ("core", "external")
                 for key, cell in item["scores"].items() if key.startswith("gate/")]
        if not gates or any(cell["correct"] != cell["total"] for cell in gates):
            return 1
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, TypeError, KeyError, OSError, RecursionError) as exc:
        print(f"Invalid evaluation input ({type(exc).__name__})", file=sys.stderr)
        sys.exit(2)
