"""Synthetic one-line controls. No corpus, credentials or external services required."""
import json
from pathlib import Path
from subprocess import run
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import pack


class Ink(unittest.TestCase):
    def test_identical_fast_path_checks_coverage_without_rasterization(self):
        pack._mask.cache_clear()
        with patch.object(pack, "_run", side_effect=AssertionError):
            for sample in ("beforeword", "Ы", "Смысл", "e\u0301", "a b", "🙂𐀀"):
                status = pack.compare(sample, sample)
                self.assertEqual(status, None if "𐀀" in sample else 1)
        self.assertEqual(pack._mask.cache_info().misses, 0)

    def test_distinct_inputs_both_go_through_the_raster_path(self):
        pack._mask.cache_clear()
        with patch.object(pack, "_run", wraps=pack._run) as shaped:
            self.assertEqual(pack.compare("A", "А"), 1)
            self.assertEqual(shaped.call_count, 2)
        self.assertNotEqual(pack._face.get_char_index(ord("A")), pack._face.get_char_index(ord("А")))
        self.assertEqual(pack._mask.cache_info().misses, 2)

    def test_homographs_and_nonidentical_outlines(self):
        for a, b in [("P", "Р"), ("O", "О"), ("o", "о"), ("а", "a"), ("слово", "cлoвo")]:
            self.assertNotEqual(a, b)
            self.assertEqual(pack.compare(a, b), 1)
        for a, b in [("0", "О"), ("к", "k"), ("И", "Й"), ("l", "I"), ("и", "ы")]:
            self.assertEqual(pack.compare(a, b), 0)

    def test_combining_marks_and_ligatures(self):
        for a, b in [("e\u0301", "é"), ("е\u0308", "ё"), ("и\u0306", "й"), ("ff", "ﬀ")]:
            self.assertNotEqual(a, b)
            self.assertEqual(pack.compare(a, b), 1)
        self.assertEqual(pack.compare("e\u0301", "è"), 0)
        self.assertEqual(pack.compare("е\u0308", "е"), 0)

    def test_spacing_and_final_pen_position(self):
        self.assertEqual(pack.compare("a b", "a\u00a0b"), 1)
        for a, b in [("a b", "a\u2009b"), (" a", "a"), ("a ", "a"), ("a b", "ab ")]:
            self.assertEqual(pack.compare(a, b), 0)
            self.assertEqual(pack.compare(b, a), 0)

    def test_absent_unsupported_and_multiline_inputs(self):
        for item in (None, 4, {}, [], False, "", " ", "\u00a0", "A\nB", "A\rB", "A\tB",
                     "A\u2028B", "A\u2029B", "A\0B", "A\u200bB", "A\u200dB", "\ufeffA",
                     "\ufffd", "\ud800", "\u034f", "A\ufe0f", "𐀀", "A𐀀B", "אב"):
            self.assertIsNone(pack.compare(item, item))
            self.assertIsNone(pack.compare("A", item))
        self.assertIsNone(pack.compare("𐀀", "𐀁"))

    def test_all_eligible_single_codepoints_produce_visible_masks(self):
        count = 0
        for cp, gid in pack._face.get_chars():
            if gid and pack._eligible(chr(cp)):
                self.assertIsNotNone(pack._run(chr(cp)))
                count += 1
        self.assertEqual(count, 5179)

    def test_cli_returns_one_position_per_pair_and_no_source_text(self):
        pairs = [["beforeword", "beforeword"], ["A", "А"], ["e\u0301", "é"], ["I", "l"],
                 ["𐀀", "𐀁"], ["x\ny", "xy"], ["", ""], ["only one"], None, [2, 3]]
        with TemporaryDirectory() as tmp:
            src = Path(tmp, "pairs.json")
            cmd = [sys.executable, "-B", str(Path(pack.__file__)), str(src)]
            src.write_text(json.dumps(pairs), encoding="utf8")
            result = run(cmd, check=True, capture_output=True)
            self.assertEqual(result.stdout, b"[1,1,1,0,null,null,null,null,null,null]\n")
            self.assertFalse(result.stderr)
            for broken in [b'[["beforeword",', b'\xff', b'{"beforeword":1}']:
                src.write_bytes(broken)
                result = run(cmd, capture_output=True)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, b"")
                self.assertNotIn(b"beforeword", result.stderr)


if __name__ == "__main__":
    unittest.main()
