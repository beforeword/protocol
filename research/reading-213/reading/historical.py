"""Kirill Shebetov · beforeword.xyz · optional replay against public 2.12."""
import collections
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reading import analyze


def transpose(text):
    question, first, second = text.splitlines()
    assert first.startswith("A. ") and second.startswith("B. ")
    return question+"\nA. "+second[3:]+"\nB. "+first[3:]


def recount(data):
    source = data["rows"]
    if len(source) != 8000 or len(data["models"]) != 4:
        raise ValueError("Expected the public 2.12 export with 8,000 tasks and four models")
    selected = [r for r in source if r["kind"] in ("read", "self")]
    counts = collections.Counter((r["kind"], r["lang"]) for r in selected)
    if counts != {(kind, lang): n for kind,n in (("read",1000), ("self",250)) for lang in ("en","ru")}:
        raise ValueError("Expected the bilingual 2.12 reading and self-application subsets")
    if len({r["text"] for r in selected}) != len(selected):
        raise ValueError("Duplicate task")
    # The grammar is called on three lines only. Results are computed before
    # loading any expected alternative or inspecting any recorded answer.
    choices = [(analyze(r["text"]), analyze(transpose(r["text"]))) for r in selected]
    output = {}
    opposite = {"A":"B","B":"A"}
    for kind in ("read","self"):
        totals = dict(tasks=0, correct=0, wrong=0, abstained=0,
                      transposed_correct=0, model_rows=0, v212_misses=0,
                      recovered=0, lost=0)
        for row,(choice,flipped) in zip(selected,choices):
            if row["kind"] != kind:
                continue
            expected = row["expected"]
            totals["tasks"] += 1
            totals["correct" if choice == expected else "abstained" if choice is None else "wrong"] += 1
            totals["transposed_correct"] += int(flipped == opposite[expected])
            if len(row["answers"]) != 4:
                raise ValueError("Each task requires four model rows")
            for modes in row["answers"]:
                if len(modes) != 4:
                    raise ValueError("Each model requires four modes")
                old = modes[2]
                totals["model_rows"] += 1
                totals["v212_misses"] += int(old != expected)
                totals["recovered"] += int(old != expected and choice == expected)
                totals["lost"] += int(old == expected and choice != expected)
        output[kind] = totals
    return output


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("python3 -IB historical.py PATH_TO_2.12_SUBJECTS_JSON")
    print(json.dumps(recount(json.loads(Path(sys.argv[1]).read_bytes())), indent=2))
