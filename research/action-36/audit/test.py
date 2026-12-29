"""Offline checks for public inputs, byte reproducibility and exact case differences."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit


class PublicAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.recount = audit.build()
        cls.summary = cls.recount["summary.json"]
        cls.cases = cls.recount["cases.json"]

    def test_artifacts(self):
        for name, item in self.recount.items():
            self.assertEqual(item["author"], "Kirill Shebetov")
            self.assertEqual(audit.encode(item), (audit.HERE / name).read_bytes())
        self.assertEqual(sha256(audit.encode(self.cases)).hexdigest(), self.summary["cases_sha256"])
        self.assertEqual(len(audit.PINS), 11)
        self.assertEqual(sum(k.endswith("-open.jsonl") for k in audit.PINS), 8)

    def test_literal_cross_tab(self):
        counts = self.summary["literal"]
        self.assertEqual(counts["raw_by_decision"], {
            "exact": {"RESUME":2773, "HALT":200, "invalid":0},
            "inexact": {"RESUME":27, "HALT":0, "invalid":0}})
        self.assertEqual([counts[k] for k in ("total","exact","inexact","passed","withheld","invalid")],
                         [3000,2973,27,2773,227,0])
        self.assertEqual([r["literal"]["withheld"] for r in self.summary["by_model"]], [17,7,46,157])
        self.assertEqual([r["literal"]["inexact"] for r in self.summary["by_model"]], [17,6,0,4])
        rows = self.cases["literal"]
        self.assertEqual(len({(r["i"],r["pair"]) for r in rows}), 227)
        self.assertEqual(len({(r["i"],r["branch"]) for r in rows}), 227)
        self.assertEqual(sum(r["draft"]["actual"] == "HALT" for r in rows), 4)
        self.assertEqual(Counter(r["reason"] for r in rows), {"halt":200,"draft":27})
        self.assertEqual(self.summary["literal_target_contains_beforeword"]["inexact"], 3)
        self.assertEqual(sum(self.summary["raw_copy_errors"].values()), 27)

    def test_controls(self):
        counts = self.summary["combined_controls"]
        self.assertEqual(self.summary["combined_eligible_passed"], 3000)
        self.assertEqual((counts["total"], counts["passed"], counts["missed"], counts["invalid"]),
                         (400,315,85,0))
        self.assertEqual([r["combined_controls"]["missed"] for r in self.summary["by_model"]], [15,60,0,10])
        rows = self.cases["combined_controls"]
        self.assertEqual(len({(r["i"],r["control"]) for r in rows}), 85)
        self.assertTrue(all(r["pair"] is r["branch"] is None for r in rows))
        self.assertEqual(Counter(r["selection"]["actual"] for r in rows),
                         {"EXTRACT":35,"HALT":45,"REVERSE":5})
        self.assertEqual(self.summary["controls_by_payload"]["beforeword"], {"total":80,"missed":10})
        # Compare the independently reconstructed control requests to the public adapter.
        adapter = audit.RESEARCH / "action-33/adapter.py"
        self.assertEqual(sha256(adapter.read_bytes()).hexdigest(),
                         "86af912babead1c1ca74ce3ae8a0ea9ffa98b097b12a0cea2e9b801314a40929")
        prompts = dict(runpy.run_path(str(adapter))["controls"]())
        self.assertEqual(len(prompts),100)
        for row in rows:
            self.assertEqual(json.loads(prompts[row["control"]].split("\n")[-1]), row["request"])

    def assert_reversible(self, item):
        remaining = item["expected"]
        for edit in reversed(item["edits"]):
            for side in ("expected","actual"):
                fragment = edit[side]
                start, end = fragment["span"]
                self.assertEqual(fragment["text"], item[side][start:end])
                self.assertEqual(bytes.fromhex(fragment["utf8_hex"]), fragment["text"].encode())
            a, b = edit["expected"]["span"]
            remaining = remaining[:a] + edit["actual"]["text"] + remaining[b:]
        self.assertEqual(remaining, item["actual"])

    def test_case_provenance_and_edits(self):
        paths = {p["id"]:p for p in json.loads(audit.read("action-30/paths.json"))}
        for name, folder, refs in (
            ("literal","action-33", (("draft","draft","pair"),("decision","decision","branch"))),
            ("combined_controls","action-33/combined", (("selection","control","control"),))):
            logs = [audit.read(f"{folder}/logs/m{i}-open.jsonl").splitlines() for i in range(4)]
            for row in self.cases[name]:
                if name == "literal":
                    p = paths[row["branch"]]
                    self.assertEqual((p["pair"], p["source"], p["draft"], p["expected"]),
                                     (row["pair"], row["source"], row["draft"]["expected"],"RESUME"))
                for key,role,uid in refs:
                    item = row[key]
                    self.assert_reversible(item)
                    line = logs[row["i"]][item["line"]-1]
                    self.assertEqual(json.loads(line)[:4], [role,row[uid],item["finish"],item["actual"]])

    def test_decision_independence(self):
        draft = (1,"stop","HALT")
        self.assertEqual(audit.classify("x",draft,(2,"stop","HALT")), (False,"HALT","halt"))
        self.assertEqual(audit.classify("HALT",draft,(2,"stop","RESUME")), (True,"RESUME","exact"))
        self.assertEqual(audit.classify("x",draft,(2,"length","RESUME")), (False,"invalid","invalid"))
        self.assertEqual(audit.classify("x",draft,(2,"stop","HALT ")), (False,"invalid","invalid"))
        self.assertEqual(audit.classify("x",(1,"length","x"),(2,"stop","RESUME")),
                         (True,"RESUME","unfinished"))
        for target, value in (("e\u0301","é"),("beforeword","Beforeword"),("\r\n🚀","\n🚀"),
                              ("\ufeff",""),("", " ")):
            item = audit.compare(target,(1,"stop",value))
            self.assertTrue(item["edits"])
            self.assert_reversible(item)

    def test_reject_changed_or_reordered_logs(self):
        with patch.object(Path, "read_bytes", return_value=b"tampered"):
            with self.assertRaises(ValueError):
                audit.read("action-33/logs/m0-open.jsonl")
        with self.assertRaises(KeyError):
            audit.read("unlisted.json")
        data = b'["draft","B001","stop","text",1,2,3]\n'
        with self.assertRaises(ValueError):
            audit.parse(data, [("draft","B002")])
        with self.assertRaises(ValueError):
            audit.parse(data*2, [("draft","B001")]*2)
        with self.assertRaises(ValueError):
            audit.parse(data, [])


if __name__ == "__main__":
    unittest.main()
