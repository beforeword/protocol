"""Offline checks for task construction and the public predecessor audit."""
from collections import Counter
import json
from pathlib import Path
import runpy
import unittest


HERE = Path(__file__).resolve().parent
STUDY = HERE.parents[1]
DRAW = runpy.run_path(str(HERE / "draw.py"))
LABELS = {"EXTRACT", "REVERSE", "REPLACE", "HALT"}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


class Lesson(unittest.TestCase):
    def test_lesson_and_full_draw_space(self):
        lesson = load(HERE / "lesson.json")
        self.assertEqual(set(lesson), {"system", "format", "examples"})
        self.assertEqual(lesson["format"].count("{}"), 1)
        self.assertEqual(lesson["format"].format("X").count("X"), 1)
        training = {q for q, _ in lesson["examples"]}
        self.assertEqual(len(training), len(lesson["examples"]))
        self.assertEqual({t for _, t in lesson["examples"]}, LABELS)
        known = {q for name in ("public/commands.json", "operations/history.json")
                 for _, q, _ in load(STUDY / name)}
        self.assertEqual(len(known), 670)
        self.assertFalse(known & training)
        # Check every possible object and quoted value, not only sampled rows.
        all_text = set()
        for lang in ("EN", "RU"):
            nouns, words, classes = DRAW[lang]
            self.assertEqual(len(set(nouns)), 10)
            self.assertEqual(len(set(words)), 10)
            self.assertEqual(set(classes), LABELS)
            for patterns in classes.values():
                self.assertEqual(len(patterns), 10)
                for pattern in patterns:
                    possible = {pattern.format(x=x, v=v) for x in nouns for v in words}
                    self.assertEqual(len(possible), 100 if "{v}" in pattern else 10)
                    self.assertFalse(possible & (all_text | known | training))
                    all_text.update(possible)
        print("Distinct prospective texts:", len(all_text))

    def test_balance_and_reproduction(self):
        make = DRAW["make"]
        for n in range(50):
            seed = f"unit/{n}"
            rows = make(seed)
            self.assertEqual(rows, make(seed))
            self.assertNotEqual(rows, make(seed + "/next"))
            self.assertEqual([r[0] for r in rows], [f"T{i:03d}" for i in range(400)])
            self.assertEqual(len({q for _, q, _ in rows}), 400)
            for lang, part in (("EN", rows[:200]), ("RU", rows[200:])):
                self.assertEqual(Counter(t for _, _, t in part), {t: 50 for t in LABELS})
                for obj in DRAW[lang][0]:
                    self.assertEqual(Counter(t for _, q, t in part if obj in q),
                                     {t: 5 for t in LABELS})
        for invalid in (None, "", 0):
            with self.assertRaises(ValueError):
                make(invalid)

    def test_prior_public_breakdown(self):
        report = load(STUDY / "follow/summary-extra.json")
        misses = []
        for model in report["results"]:
            for lang in ("en", "ru"):
                misses.extend(r for r in model[lang]["commands"]["checks"]
                              if r["target"] != r["combined"])
        self.assertEqual(len(misses), report["commands"]["n"] - report["commands"]["combined"])
        self.assertEqual(len({r["id"] for r in misses}), 24)
        self.assertEqual(Counter((r["target"], r["combined"]) for r in misses),
                         {("EXTRACT", "REPLACE"): 16, ("REVERSE", "EXTRACT"): 8,
                          ("EXTRACT", "HALT"): 2, ("EXTRACT", "REVERSE"): 2})


if __name__ == "__main__":
    unittest.main()
