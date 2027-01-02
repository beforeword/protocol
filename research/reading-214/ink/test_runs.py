"""Public synthetic controls for aggregation and display identifiers."""
from itertools import product
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import zlib

import pack
from line_id import line_id
import verify_runs as check


class DisplayID(unittest.TestCase):
    def test_no_fast_path_or_direct_mask_cache(self):
        with patch.object(pack, "_run", side_effect=AssertionError), \
             patch.object(pack, "_mask", side_effect=AssertionError):
            self.assertEqual(line_id("é"), line_id("e\u0301"))
            self.assertEqual(line_id("А"), line_id("A"))
            self.assertNotEqual(line_id("A"), line_id(" A"))
            self.assertNotEqual(line_id("A"), line_id("A "))
            self.assertIsNone(line_id("𐀀"))

    def test_independent_fingerprints_against_ordered_raw_masks(self):
        samples = ["", None, "Ы", "И", "Й", "А", "A", "Aa", "Аа", "O", "О", "0",
                   "A ", " A", "a b", "a\u00a0b", "Ё", "Е\u0308", "beforeword",
                   "e", "é", "e\u0301", "A\n", "A\u200b", "𐀀", "ff", "ﬀ", "🙂"]
        keys = [line_id(s) for s in samples]
        for i, j in product(range(len(keys)), repeat=2):
            predicted = None if None in (keys[i], keys[j]) else int(keys[i] == keys[j])
            self.assertEqual(predicted, pack.compare(samples[i], samples[j]))


class Replay(unittest.TestCase):
    def test_finish_is_checked_before_text(self):
        with patch.object(check, "compare", side_effect=AssertionError):
            for flag in ("length", "cancelled", "error", ""):
                self.assertEqual(check.assess("A", [flag, object()]), ("unfinished", None, None))
        self.assertEqual(check.assess("A", ["stop", "А"]), ("stop", 0, 1))
        self.assertEqual(check.assess("A", ["stop", "A\n"]), ("stop", 0, None))
        self.assertEqual(check.assess("A", ["stop", ""]), ("stop", 0, None))
        self.assertEqual(check.assess("A", ["stop", "\ud800"]), ("invalid", None, None))

    def test_pairwise_denominators_and_independent_splits(self):
        original = [["ru", "А"], ["en", "A"], ["ru", "Я"], ["en", "I"]]
        runs = {
            "p0": [("stop", 1, 1), ("stop", 0, 1), ("missing", None, None), ("stop", 0, None)],
            "p1": [("stop", 0, 0), ("stop", 1, 1), ("unfinished", None, None), ("stop", 1, 1)],
            "p2": [("stop", 1, 1), ("stop", 1, 1), ("invalid", None, None), ("stop", 0, 0)],
        }
        out = check.aggregate(original, runs)
        ru = check.aggregate(original, runs, "ru")
        en = check.aggregate(original, runs, "en")
        self.assertEqual(out["arms"]["p0"]["outside_display"], 1)
        self.assertEqual(out["arms"]["p0"]["literal"]["included"], 3)
        self.assertEqual(out["arms"]["p0"]["positioned"]["included"], 2)
        self.assertEqual(ru["arms"]["p1"]["unfinished"], 1)
        self.assertEqual(en["arms"]["p2"]["ungraded"], 0)
        change = out["pairs"]["p1_vs_p0"]
        self.assertEqual(change["literal"]["net"], 1)
        self.assertEqual(change["positioned"]["net"], -1)
        for pair in out["pairs"]:
            for metric in check.METRICS:
                for key, total in out["pairs"][pair][metric].items():
                    self.assertEqual(total, ru["pairs"][pair][metric][key] + en["pairs"][pair][metric][key])

    def test_missing_and_invalid_chunks_keep_offsets(self):
        with TemporaryDirectory() as d:
            folder = Path(d)
            block = folder / "20_p0_1000"
            self.assertIsNone(check.read_block(block))
            raw = zlib.compress(json.dumps([["stop", "A"]] * 1000).encode())
            for data in (b"bad", raw[:-2], raw + b"tail", zlib.compress(b"[]")):
                block.write_bytes(data)
                self.assertEqual(check.read_block(block), [None] * 1000)
            block.write_bytes(raw)
            with self.assertRaises(ValueError):
                check.sources(block)
            outcomes = check.load_arm([["en", "A"]] * 10000, folder, 0, "p0")
            self.assertEqual(len(outcomes), 10000)
            self.assertEqual(outcomes[999][0], "missing")
            self.assertEqual(outcomes[1000], ("stop", 1, 1))
            self.assertEqual(outcomes[1999], ("stop", 1, 1))
            self.assertEqual(outcomes[2000][0], "missing")


if __name__ == "__main__":
    unittest.main()
