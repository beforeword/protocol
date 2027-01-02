"""Offline, exact string replay. Python 3.10+ standard library only."""
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import sys

N = 10_000
STATES = ("stop", "length", "error", "missing", "withheld")
GROUPS = ("all", "ru", "en")


def read_pairs(path):
    rows = json.loads(path.read_bytes().decode("utf-8", errors="strict"))
    if type(rows) is not list or len(rows) != N:
        raise ValueError()
    if any(type(pair) is not list or len(pair) != 2 for pair in rows):
        raise ValueError()
    return rows


def text(value):
    if type(value) is not str:
        raise ValueError()
    value.encode("utf-8", errors="strict")  # Also catches lone escaped surrogates.
    return value


def status(original, record):
    finish, output = record
    if finish == "stop":
        return "same" if original == text(output) else "different"
    if finish not in STATES[1:] or output is not None:
        raise ValueError()
    return finish


def totals(values):
    c = Counter(values)
    stop = c["same"] + c["different"]
    return {"stop": stop, **{s: c[s] for s in STATES[1:]},
            "same": c["same"], "different": c["different"], "ungraded": len(values) - stop}


def changes(earlier, later):
    c = Counter(zip(earlier, later, strict=True))
    both = c["same", "same"]
    neither = c["different", "different"]
    gains = c["different", "same"]
    losses = c["same", "different"]
    included = both + neither + gains + losses
    return {"included": included, "excluded": len(earlier) - included,
            "both_same": both, "both_different": neither,
            "gains": gains, "losses": losses, "net": gains - losses}


def summarize(states, indices):
    selected = {arm: [outcomes[i] for i in indices] for arm, outcomes in states.items()}
    return {"rows": len(indices),
            "arms": {arm: totals(values) for arm, values in selected.items()},
            "pairs": {f"{b}_vs_{a}": changes(selected[a], selected[b])
                      for a, b in combinations(selected, 2)}}


def corpus(folder, fresh):
    rows = read_pairs(folder / "lines.json")
    indices = {key: [] for key in GROUPS}
    for i, (language, source) in enumerate(rows):
        if language not in ("ru", "en"):
            raise ValueError()
        text(source)
        indices["all"].append(i)
        indices[language].append(i)
    result = {}
    for model in range(1 if fresh else 6):
        names = ["base", "v213"]
        if not fresh:
            names.append("v214")
        if model in (0, 1, 2, 4):
            names.append("v2141")
        states = {}
        for arm in names:
            replies = read_pairs(folder / f"{model}.{arm}.json")
            states[arm] = [status(rows[i][1], record) for i, record in enumerate(replies)]
        result[str(model)] = {k: summarize(states, indices[k]) for k in GROUPS}
    return result


def verify(root):
    return {"original": corpus(root / "original", False),
            "fresh": corpus(root / "fresh", True)}


if __name__ == "__main__":
    try:
        if len(sys.argv) != 2:
            raise ValueError()
        report = verify(Path(sys.argv[1]))
    except (OSError, ValueError, RecursionError):
        print("Expected a complete UTF-8 data directory in the documented format.", file=sys.stderr)
        sys.exit(2)
    sys.stdout.buffer.write((json.dumps(report, separators=(",", ":")) + "\n").encode("ascii"))
