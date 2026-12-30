"""Kirill Shebetov · beforeword.xyz · replay disclosed grammar, offline."""
from pathlib import Path
from collections import Counter, defaultdict
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT)]
from revised import analyze


def inspect(rows):
    groups = defaultdict(list)
    for row in rows:
        if row["kind"] in ("read", "self"):
            groups[row["kind"]].append(row)
    result = {}
    for kind, items in groups.items():
        predictions = [analyze(x["text"]) for x in items]
        assert len({x["text"] for x in items}) == len(items)
        matches = Counter()
        questions = defaultdict(list)
        clusters = defaultdict(list)
        for item, choice in zip(items,predictions):
            correct = item["expected"] == choice
            matches["correct" if correct else "abstained" if choice is None else "wrong"] += 1
            questions[item["text"].splitlines()[0]].append(correct)
            if "cluster" in item:
                clusters[item["cluster"]].append(correct)
        result[kind] = dict(tasks=len(items),correct=matches["correct"],
                            abstained=matches["abstained"],wrong=matches["wrong"],
                            questions=len(questions),
                            questions_all_correct=sum(map(all, questions.values())))
        if clusters:
            assert all(len(group) == 2 for group in questions.values())
            assert all(len(group) == (4 if kind == "read" else 2) for group in clusters.values())
            result[kind].update(clusters=len(clusters),
                                clusters_all_correct=sum(map(all, clusters.values())))
    return result


if __name__ == "__main__":
    if len(sys.argv) > 2:
        raise SystemExit("python3 -IB check.py [PATH_TO_2.12_SUBJECTS_JSON]")
    import questions
    study = inspect(questions.generate((ROOT / "draw.key").read_text(encoding="utf-8").strip()))
    assert (study["read"]["tasks"],study["self"]["tasks"]) == (6000,3000)
    result = {"2.13-retrospective": study}
    if len(sys.argv) == 2:
        old = json.loads(Path(sys.argv[1]).read_bytes())["rows"]
        assert len(old) == 8000
        result["2.12-regression"] = inspect(old)
    print(json.dumps(result,indent=2))
    if any(r["wrong"] or r["abstained"] for edition in result.values() for r in edition.values()):
        raise SystemExit(1)
