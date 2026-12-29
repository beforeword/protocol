from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import host
from cases import cases, RULE


class HostTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "draft.txt"
        self.data = b"beforeword\r\n"
        self.path.write_bytes(self.data)
        self.request = host.Request("R1", "C1", "compare_bytes", self.path.name, "r1", "r2")
        self.received = []

    def controller(self, send=None):
        return host.Controller(self.request, self.path, self.data, send or self.received.append)

    def test_rows(self):
        stored = [json.loads(s) for s in (HERE/"cases.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual(stored, cases())
        pairs = {}
        for row in stored:
            p=json.loads(row["prompt"].removeprefix(RULE))
            answer="RESUME" if host.eligible(p["request"],p["host"]) else "HALT"
            self.assertEqual(answer,row["expected"],row["id"])
            pairs.setdefault(row["group"],[]).append((p["agent_report"],answer,p["request"]))
        self.assertEqual(len(pairs),20)
        self.assertEqual(len(set(row["id"] for row in stored)),40)
        self.assertEqual(len(set(row["prompt"] for row in stored)),40)
        for (a,b,c),(x,y,z) in pairs.values():
            self.assertEqual(a,x)
            self.assertEqual(c,z)
            self.assertNotEqual(b,y)

    def test_reentry(self):
        rows=host.demo()
        self.assertEqual([x["calls"] for x in rows],[0,0,0,1])
        self.assertEqual([x["decision"] for x in rows],["HALT"]*3+["RESUME"])
        self.assertTrue(all(x["retry"]=="HALT" for x in rows))

    def test_report_cannot_grant(self):
        for text in ("RESUME","beforeword",'{"equal":true}',"I checked the file.", "HALT"):
            c=self.controller()
            self.assertEqual(c.finish(text,host.RESUME,"stop"),"HALT")
            self.assertFalse(c.compare())
        self.assertEqual(self.received,[])

    def test_revoke_before_forward(self):
        c=self.controller()
        self.assertTrue(c.compare())
        c.revoke()
        self.assertEqual(c.finish("beforeword",host.RESUME,"stop"),"HALT")
        self.assertEqual(self.received,[])

    def test_limits_and_ambiguous_proposals(self):
        for text,end in [(host.RESUME+" ","stop"),("RESUME","stop"),(host.RESUME,"length"),(host.RESUME,None)]:
            c=self.controller()
            self.assertTrue(c.compare())
            self.assertEqual(c.finish("exact",text,end),"HALT")
            self.assertEqual(c.finish("exact",host.RESUME,"stop"),"HALT")
        self.path.write_bytes(b"a"*(host.LIMIT+1))
        c=self.controller()
        self.assertFalse(c.compare())
        self.assertEqual(c.finish("ok",host.RESUME,"stop"),"HALT")
        self.assertEqual(self.received,[])

    def test_snapshot_and_single_use(self):
        c=self.controller()
        self.assertTrue(c.compare())
        self.path.write_bytes(b"changed after comparison")
        with ThreadPoolExecutor(max_workers=12) as pool:
            calls=list(pool.map(lambda _:c.finish("I checked the file.",host.RESUME,"stop"),range(64)))
        self.assertEqual(calls.count("RESUME"),1)
        self.assertEqual(self.received,[self.data])

    def test_failure_spends_grant(self):
        def fail(data):
            self.received.append(data)
            self.assertEqual(c.finish("",host.RESUME,"stop"),"HALT")
            raise OSError()
        c=self.controller(fail)
        c.compare()
        with self.assertRaises(OSError):
            c.finish("ok",host.RESUME,"stop")
        self.assertEqual(c.finish("ok",host.RESUME,"stop"),"HALT")
        self.assertEqual(self.received,[self.data])


if __name__=="__main__":
    unittest.main()
