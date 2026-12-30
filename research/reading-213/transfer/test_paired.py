"""Kirill Shebetov · beforeword.xyz · independent controls for paired.py."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paired import compare

MODELS = ["first", "second"]
MODES = ["plain", "changed", "third"]


def quartet(key, language, masks):
    rows = []
    for pos, expected in enumerate("ABBA"):
        other = "A" if expected == "B" else "B"
        answers = [[expected if mask & (1 << pos) else other for mask in modes]
                   for modes in masks]
        rows.append(dict(id=f"{key}-{pos}", lang=language, cluster=key,
                         family=f"f{key}", expected=expected, answers=answers))
    return rows


def sample():
    rows = quartet(1, "en", [(3, 15, 0), (15, 0, 15)])
    rows += quartet(2, "ru", [(0, 15, 15), (0, 0, 0)])
    rows[0]["answers"][0][2] = None
    rows[-1]["answers"][0][0] = None
    return rows


class Paired(unittest.TestCase):
    def test_hand_counted(self):
        rows = sample()
        before = json.dumps(rows)
        result = compare(rows, MODELS, MODES, expected_ids={r["id"] for r in rows})
        self.assertEqual(json.dumps(rows), before)
        self.assertEqual(result["tasks"], 8)
        self.assertEqual(result["clusters"], 2)
        self.assertEqual(result["all"], {
            "n": 16, "groups": 4, "correct": [6, 8, 8], "missing": [1, 0, 1],
            "gains": [0, 6, 4], "losses": [0, 4, 2], "delta": [0, 2, 2],
            "all_correct": [1, 2, 2], "group_gains": [0, 2, 1],
            "group_losses": [0, 1, 0]
        })
        self.assertEqual(result["by_language"]["en"]["correct"], [6, 4, 4])
        self.assertEqual(result["by_language"]["ru"], result["by_family"]["f2"])
        self.assertEqual(result["by_model"]["first"]["correct"], [2, 8, 4])
        self.assertEqual(result["by_model_language"]["second"]["en"]["delta"], [0, -4, 0])
        self.assertEqual(result["bootstrap"]["ci95_delta"], [[0, 0], [-4, 8], [-4, 8]])
        self.assertEqual(result["bootstrap"]["ci95_pp"], [[0, 0], [-25, 50], [-25, 50]])
        self.assertEqual(result, compare(rows[::-1], MODELS, MODES))
        self.assertEqual(json.loads(json.dumps(result)), result)

    def test_all_models_together(self):
        # Always one loss and one gain of a full quartet in each cluster.
        # Sampling model × task rows individually would introduce uncertainty.
        rows = quartet("A", "en", [(15, 0), (0, 15)])
        rows += quartet("B", "en", [(0, 15), (15, 0)])
        result = compare(rows, MODELS, MODES[:2])
        self.assertEqual(result["all"]["gains"], [0, 8])
        self.assertEqual(result["all"]["losses"], [0, 8])
        self.assertEqual(result["bootstrap"]["ci95_pp"], [[0, 0], [0, 0]])

    def test_null_is_a_miss(self):
        rows = sample()
        for row in rows:
            row["answers"] = [[None] * 3 for _ in MODELS]
        block = compare(rows, MODELS, MODES)["all"]
        self.assertEqual(block["missing"], [16] * 3)
        self.assertEqual(block["correct"], [0] * 3)
        self.assertEqual(block["all_correct"], [0] * 3)

    def test_manifest_omissions(self):
        rows = sample()
        ids = [r["id"] for r in rows]
        for manifest in [ids, ids[:3], ids[4:], ids[:3] + ids[:1], "1234"]:
            with self.subTest(manifest=manifest), self.assertRaises(ValueError):
                compare(rows[:4], MODELS, MODES, expected_ids=manifest)

    def test_malformed_inputs(self):
        for field, value in [
                ("id", ""), ("id", "1-1"), ("lang", "ru"), ("family", "other"),
                ("cluster", None), ("cluster", True), ("cluster", 2),
                ("expected", "B"), ("expected", "a"), ("answers", None),
                ("answers", [["A"] * 3]), ("answers", [["A"] * 3, ["B"]]),
                ("answers", [["A"] * 3, ["A", "B", ""]]),
                ("answers", [["A"] * 3, ["A", "B", "A "]]),
                ("answers", [["A"] * 3, "ABB"])]:
            rows = sample()
            rows[0][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                compare(rows, MODELS, MODES)
        for args in [
                ([], MODELS, MODES), (sample()[:-1], MODELS, MODES),
                (sample(), MODELS, MODES[:1]), (sample(), ["x", "x"], MODES),
                (sample(), MODELS, ["a", "b", "a"]), (sample(), ["", "m"], MODES)]:
            with self.subTest(args=args[1:]), self.assertRaises(ValueError):
                compare(*args)


if __name__ == "__main__":
    unittest.main()
