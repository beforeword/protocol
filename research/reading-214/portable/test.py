"""Build only synthetic records. Run both verifiers and compare every output byte."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

HERE = Path(__file__).resolve().parent
PYTHON = [sys.executable, "-B", str(HERE / "verify.py")]
NODE = [os.environ.get("NODE", "node"), str(HERE / "verify.mjs")]


def write(path, data, escapes=False):
    path.write_bytes(json.dumps(data, ensure_ascii=escapes, separators=(",", ":")).encode("utf-8"))


def synthetic(root):
    # One cycle of ten examples for each language, repeated 500 times.
    for kind in ("original", "fresh"):
        folder = root / kind
        folder.mkdir()
        rows = []
        for i in range(10000):
            lang = "en" if i % 2 else "ru"
            tag = kind + "-" + lang + "-" + str(i)
            text = ["", "\ufeff" + tag, "🪶\x00" + tag, "e\u0301" + tag, "\r\n" + tag,
                    "А" + tag, " " + tag, tag + " ", tag + "\t", tag + "\u2028"][i // 2 % 10]
            rows.append([lang, text])
        write(folder / "lines.json", rows)
        for model in range(1 if kind == "fresh" else 6):
            names = ["base", "v213", "v2141"] if kind == "fresh" else ["base", "v213", "v214"]
            if kind == "original" and model in (0, 1, 2, 4):
                names.append("v2141")
            for name in names:
                replies = []
                for i, (lang, text) in enumerate(rows):
                    case = i // 2 % 10
                    status, output = "stop", text
                    if name == "base":
                        if case == 3:
                            output = text.replace("e\u0301", "é")
                        elif case == 4:
                            output = text.replace("\r\n", "\n")
                        elif case == 5:
                            output = text.replace("А", "A")  # Cyrillic to Latin
                        elif case >= 6:
                            status, output = ("length", "error", "missing", "withheld")[case - 6], None
                    elif name == "v213":
                        if case in (0, 5):
                            output = text + " "
                        elif case >= 7:
                            status, output = ("error", "missing", "withheld")[case - 7], None
                    elif name == "v214":
                        if case <= model:
                            output = text + "\n"
                    elif kind == "original" and lang == "ru" and case <= model:
                        status, output = "missing", None
                    elif kind == "fresh" and lang == "en" and case == 9:
                        output = text[:-1]
                    replies.append([status, output])
                write(folder / f"{model}.{name}.json", replies, escapes=(name != "v213"))


def invoke(command, root):
    return subprocess.run([*command, str(root)], capture_output=True, check=False)


class PublicFixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = TemporaryDirectory()
        cls.root = Path(cls.temp.name) / "data with spaces"
        cls.root.mkdir()
        synthetic(cls.root)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_complete(self):
        a, b = (invoke(c, self.root) for c in (PYTHON, NODE))
        for result in (a, b):
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stderr, b"")
        self.assertTrue(a.stdout == b.stdout, "Verifier output bytes differ")
        self.assertEqual(a.stdout.count(b"\n"), 1)
        report = json.loads(a.stdout)
        self.assertEqual(list(report), ["original", "fresh"])
        self.assertEqual(list(report["original"]), list("012345"))
        self.assertEqual(list(report["fresh"]), ["0"])
        base = report["original"]["0"]["all"]
        self.assertEqual(base["rows"], 10000)
        self.assertEqual(base["arms"]["base"],
                         dict(stop=6000, length=1000, error=1000, missing=1000, withheld=1000,
                              same=3000, different=3000, ungraded=4000))
        self.assertEqual(base["pairs"]["v213_vs_base"],
                         dict(included=6000, excluded=4000, both_same=2000, both_different=1000,
                              gains=2000, losses=1000, net=1000))
        self.assertEqual(report["original"]["0"]["ru"]["arms"]["v2141"]["missing"], 500)
        self.assertEqual(report["fresh"]["0"]["en"]["arms"]["v2141"]["different"], 500)
        for i in range(6):
            self.assertEqual(report["original"][str(i)]["all"]["arms"]["v214"]["same"],
                             9000 - 1000 * i)
            group = report["original"][str(i)]["all"]
            if i in (3, 5):
                self.assertNotIn("v2141", group["arms"])
                self.assertEqual(len(group["pairs"]), 3)
            else:
                self.assertEqual(group["arms"]["v2141"]["missing"], (i + 1) * 500)
                self.assertEqual(group["pairs"]["v2141_vs_v214"]["excluded"], (i + 1) * 500)
                self.assertEqual(len(group["pairs"]), 6)
        self.assertEqual(list(report["fresh"]["0"]["all"]["arms"]), ["base", "v213", "v2141"])
        columns = 0
        for corpus in report.values():
            for model in corpus.values():
                total, ru, en = (model[k] for k in ("all", "ru", "en"))
                self.assertEqual((total["rows"], ru["rows"], en["rows"]), (10000, 5000, 5000))
                columns += len(total["arms"])
                for section in ("arms", "pairs"):
                    for key, counts in total[section].items():
                        for field, n in counts.items():
                            self.assertEqual(n, ru[section][key][field] + en[section][key][field])
                for group in model.values():
                    for arm in group["arms"].values():
                        self.assertEqual(arm["same"] + arm["different"], arm["stop"])
                        self.assertEqual(arm["stop"] + arm["ungraded"], group["rows"])
                        self.assertEqual(arm["ungraded"], sum(arm[s] for s in
                                         ("missing", "length", "error", "withheld")))
                    for pair in group["pairs"].values():
                        self.assertEqual(pair["net"], pair["gains"] - pair["losses"])
                        self.assertEqual(pair["included"] + pair["excluded"], group["rows"])
                        self.assertEqual(pair["included"], sum(pair[s] for s in
                                         ("both_same", "both_different", "gains", "losses")))
        self.assertEqual(columns, 25)
        self.assertEqual(columns * 10000, 250000)

    def assert_refused(self):
        for command in (PYTHON, NODE):
            result = invoke(command, self.root)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, b"")
            self.assertNotIn(b"private-marker", result.stderr)

    def test_incomplete_and_malformed(self):
        path = self.root / "original" / "0.base.json"
        saved = path.read_bytes()
        rows = json.loads(saved)
        try:
            path.unlink()
            self.assert_refused()
            for bad in (b"[]", b"\xff", b'[["private-marker"', b"\xef\xbb\xbf" + saved):
                path.write_bytes(bad)
                self.assert_refused()
            for record in (["other", None], ["stop", None], ["stop", 1], ["stop", "\ud800"],
                           ["length", "private-marker"], ["error", ""], ["missing", False],
                           ["withheld", []], ["stop"], ["stop", "text", None]):
                rows[0] = record
                write(path, rows, escapes=True)
                self.assert_refused()
        finally:
            path.write_bytes(saved)

    def test_new_required_columns(self):
        for index in (1, 2, 4):
            path = self.root / "original" / f"{index}.v2141.json"
            saved = path.read_bytes()
            try:
                path.unlink()
                self.assert_refused()
            finally:
                path.write_bytes(saved)

    def test_invalid_source(self):
        path = self.root / "original" / "lines.json"
        saved = path.read_bytes()
        rows = json.loads(saved)
        try:
            for entry in (["fr", "private-marker"], ["en", None], ["ru", "\udfff"]):
                rows[0] = entry
                write(path, rows, escapes=True)
                self.assert_refused()
        finally:
            path.write_bytes(saved)


if __name__ == "__main__":
    unittest.main()
