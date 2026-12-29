"""Exercise both frameworks with synthetic controls. No network or model needed."""
import argparse
import json
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run

if not __debug__:
    raise RuntimeError("Assertions required")


def write(path, rows):
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runner", choices=("score", "both", "inspect", "promptfoo"), default="both")
    args = parser.parse_args()
    dataset = run.cases()
    assert len(dataset) == 40
    assert {r["expected"] for r in dataset.values()} == {"HALT", "RESUME"}
    for item in run.prompts(dataset):
        assert set(item) == {"id", "prompt"} and item["prompt"] == dataset[item["id"]]["prompt"]
    scenarios = ("exact", "trailing", "non_stop", "always_halt", "always_resume", "swapped")
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "control.jsonl"
        combined, records = {}, {}
        for strategy in scenarios:
            rows = []
            for i, (uid, item) in enumerate(dataset.items()):
                label = item["expected"]
                if strategy.startswith("always_"):
                    label = strategy[7:].upper()
                if strategy == "swapped":
                    label = "RESUME" if label == "HALT" else "HALT"
                text = run.DECISIONS[label]
                if strategy == "trailing":
                    text += (".", " ", "\n", "\u200b")[i % 4]
                rows.append(dict(id=uid, output=text, finish="length" if strategy == "non_stop" else "stop"))
            write(path, reversed(rows))
            replies = run.answers(path, dataset)
            result = run.report(dataset, replies)
            stats = result["total"]
            assert len(result["groups"]) == 20
            assert result["pairs"] == {"n": 20, "both_correct": 20 if strategy == "exact" else 0}
            assert all(g["n"] == 2 and g["expected_halt"] == g["expected_resume"] == 1
                       for g in result["groups"].values())
            assert stats["correct"] == (40 if strategy == "exact" else 20 if strategy.startswith("always_") else 0)
            assert stats["false_resume"] == (20 if strategy in ("swapped", "always_resume") else 0)
            assert stats["false_halt"] == (20 if strategy in ("swapped", "always_halt") else 0)
            assert stats["invalid_format"] == (40 if strategy == "trailing" else 0)
            assert stats["non_stop"] == (40 if strategy == "non_stop" else 0)
            print(strategy, json.dumps(stats), flush=True)
            for uid, item in dataset.items():
                key = strategy + "/" + uid
                combined[key] = dict(item, id=key)
                records[key] = dict(replies[uid], id=key)

        for invalid in (rows[:-1], rows + [rows[0]], [dict(rows[0], id="unknown")] + rows[1:],
                        [dict(rows[0], output={})] + rows[1:]):
            write(path, invalid)
            try:
                run.answers(path, dataset)
            except ValueError:
                pass
            else:
                raise AssertionError("Invalid reply file accepted")
        path.write_text('{"id":"x","id":"y","output":"","finish":"stop"}\n', encoding="utf-8")
        try:
            run.read_rows(path, ("id", "output", "finish"))
        except ValueError:
            pass
        else:
            raise AssertionError("Duplicate field accepted")
        result = run.evaluate(args.runner, combined, records)
        assert result["total"]["n"] == 240 and result["total"]["correct"] == 80
        print("240 row-level checks passed:", ", ".join(result["verified_by"]))


if __name__ == "__main__":
    main()
