"""Local tests for recheck.py with invented data only. No supplied results read."""
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest
import zlib
from collections import Counter
from itertools import product

import recheck


class SyntheticPanel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent)
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.root = root = Path(cls.tmp.name)
        cls.panel = root / "synthetic.jsonl"
        cls.mapping = root / "order.json"
        cls.rows = rows = []
        cls.keys = {}
        for family, domain, i in product(range(25), range(10), range(10)):
            group = str((family, domain, i))
            for lang, digit in product(("en", "ru"), "01"):
                uid = f"item-{len(rows)}"
                rows.append(dict(id=uid, family=f"f{family}", domain=f"d{domain}", group=group,
                                 lang=lang, probe_key=digit))
                cls.keys[uid] = digit
        cls.panel.write_text("".join(json.dumps(x) + "\n" for x in rows), encoding="utf-8")
        cls.order = ids = list(cls.keys)
        random.Random(9731).shuffle(ids)
        cls.mapping.write_text(json.dumps(ids), encoding="utf-8")
        cls.truth = {}
        for mode in range(3):
            by_id = {}
            for r in rows:
                key = r["probe_key"]
                wrong = "1" if key == "0" else "0"
                if mode == 0:
                    # Always correct on f0. Elsewhere only the RU pairs of f2 pass.
                    ok = r["family"] == "f0" or (r["family"] == "f2" and r["lang"] == "ru")
                elif mode == 1:
                    # Always correct on f1. Elsewhere only the EN pairs of f2 pass.
                    ok = r["family"] == "f1" or (r["family"] == "f2" and r["lang"] == "en")
                else:
                    ok = True
                by_id[r["id"]] = ["length" if mode == 1 else "stop", key if ok else wrong]
            cls.write_mode(0, mode, [by_id[x] for x in ids])
            defective = [["stop", cls.keys[x]] for x in ids]
            # Deliberately invalid even if a reply contains a recognisable digit.
            substitutions = (lambda k: k + "\n", lambda k: " " + k, lambda k: k + ".",
                             lambda k: int(k), lambda k: bool(int(k)), lambda k: None,
                             lambda k: [k], lambda k: {"answer": k}, lambda k: k + k,
                             lambda k: "０" if k == "0" else "１", lambda k: "")
            for i, change in enumerate(substitutions):
                defective[i] = ["length" if i % 2 else "stop", change(cls.keys[ids[i]])]
            for i, status in enumerate(("error", "STOP", "cancelled", None), len(substitutions)):
                defective[i] = [status, cls.keys[ids[i]]]
            defective[15] = ["length", cls.keys[ids[15]]]
            defective[16] = ["length", "1" if cls.keys[ids[16]] == "0" else "0"]
            cls.write_mode(1, mode, defective)
            rng = random.Random(23 + mode)
            records = []
            passed = set()
            # Generate a separate oracle from the random choice before writing files.
            for uid in ids:
                draw = rng.randrange(10)
                key = cls.keys[uid]
                if draw < 6:
                    records.append(["stop" if draw < 3 else "length", key])
                    passed.add(uid)
                elif draw == 6:
                    records.append(["stop", "1" if key == "0" else "0"])
                elif draw == 7:
                    records.append(["length", key + "\n"])
                elif draw == 8:
                    records.append(["filtered", key])
                else:
                    records.append(["stop", None])
            cls.truth[mode] = passed
            cls.write_mode(2, mode, records)

    @classmethod
    def write_mode(cls, model, mode, records):
        for offset in range(0, 10000, 1000):
            data = json.dumps(records[offset:offset + 1000]).encode("utf-8")
            (cls.root / f"{model}_p{mode}_{offset}").write_bytes(zlib.compress(data))

    def run_cli(self, model):
        command = [sys.executable, "-B", recheck.__file__, self.panel,
                   self.mapping, self.root, str(model)]
        result = subprocess.run(command, capture_output=True, check=True)
        self.assertEqual(result.stderr, b"")
        return json.loads(result.stdout)

    def test_cli_and_direction(self):
        report = self.run_cli(0)
        self.assertFalse(report["integrity"]["matches_frozen_panel"])
        self.assertEqual(len(report["integrity"]["batch_sha256"]), 30)
        self.assertEqual(report["modes"]["1"]["items"]["correct"], 600)
        self.assertEqual(report["modes"]["2"]["items"]["correct"], 10000)
        self.assertEqual(report["modes"]["0"]["ru_2of2"], 200)
        self.assertEqual(report["modes"]["0"]["en_2of2"], 100)
        self.assertEqual(report["modes"]["0"]["groups_4of4"], 100)
        diff = report["comparisons"]["p1_vs_p0"]
        self.assertEqual(diff["items"], dict(n=10000, wins=600, losses=600, both_correct=0,
                                            both_wrong=8800, delta=0))
        self.assertEqual(diff["ru"]["delta"], -200)
        self.assertEqual(diff["en"]["delta"], 200)
        self.assertEqual(diff["gained_both_pairs"], 100)
        self.assertEqual(diff["lost_both_pairs"], 100)
        self.assertEqual(diff["groups_4of4"]["wins"], 100)
        families = report["family_lists"]
        self.assertEqual(families["all_groups_correct"]["1"], ["f1"])
        self.assertEqual(len(families["all_groups_correct"]["2"]), 25)
        for subset in families["comparisons"]["p1_vs_p0"].values():
            self.assertEqual(subset, ["f1"])
        self.assertEqual(report["families"]["f2"]["comparisons"]["p1_vs_p0"]["gained_both_pairs"], 0)

    def test_rejections(self):
        report = self.run_cli(1)
        m = report["modes"]["2"]
        self.assertEqual(m["items"], dict(n=10000, valid_digit=9985, correct=9984))
        self.assertEqual(m["status"]["length"], dict(n=7, valid_digit=2, correct=1))
        self.assertEqual(m["status"]["other"], dict(n=4, valid_digit=0, correct=0))
        self.assertEqual(report["comparisons"]["p2_vs_p1"]["items_valid_in_both"]["n"], 9985)
        self.assertEqual(report["comparisons"]["p2_vs_p1"]["items"]["both_wrong"], 16)

    def test_independent_oracle(self):
        report = self.run_cli(2)
        for a, b in ((1, 0), (2, 0), (2, 1)):
            diff = report["comparisons"][f"p{a}_vs_p{b}"]
            for language in ("ru", "en", "items"):
                subset = [r for r in self.rows if language in ("items", r["lang"])]
                ac = Counter(r["group"] for r in subset if r["id"] in self.truth[a])
                bc = Counter(r["group"] for r in subset if r["id"] in self.truth[b])
                n = 4 if language == "items" else 2
                key = "groups_4of4" if n == 4 else f"{language}_2of2"
                self.assertEqual(diff[key]["wins"], sum(x == n and bc[g] < n for g, x in ac.items()))
                self.assertEqual(diff[key]["losses"], sum(x == n and ac[g] < n for g, x in bc.items()))
                self.assertEqual(report["modes"][str(a)][language]["correct"], sum(ac.values()))
                for sub in ("domains", "families"):
                    for measure in (language, key):
                        for field in ("wins", "losses", "both_correct", "both_wrong", "n", "delta"):
                            self.assertEqual(diff[measure][field], sum(
                                t["comparisons"][f"p{a}_vs_p{b}"][measure][field]
                                for t in report[sub].values()))

    def test_corruption(self):
        bad = self.root / "broken"
        payload = (self.root / "0_p1_0").read_bytes()
        for data in (payload[:-1], payload + b"junk", zlib.compress(b"[]"),
                     zlib.compress(json.dumps([["stop"]] * 1000).encode())):
            bad.write_bytes(data)
            with self.assertRaises(ValueError):
                recheck.read_batch(bad)
        with self.assertRaises(FileNotFoundError):
            recheck.recount(self.panel, self.mapping, self.root / "missing", 2)
        for mapping in (self.order[:-1], self.order[1:] + [self.order[-1]],
                        self.order[1:] + ["unknown"]):
            bad.write_text(json.dumps(mapping), encoding="utf-8")
            with self.assertRaises(ValueError):
                recheck.load_panel(self.panel, bad)


if __name__ == "__main__":
    unittest.main()
