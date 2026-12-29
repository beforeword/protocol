"""Offline tests for the optional SQLite + Wasmtime adapter."""
import multiprocessing
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE),str(HERE.parents[1])]
from host_extract import LocalHost, Unavailable

POLICY = "local-extract-once"
HALT = {"step": "HALT", "output": None}


def fixture(i, body="\ufeffe\u0301\x00\r\n🪶"):
    source = f"A [{body}]  Z"
    request = dict(run=str(i), file="file", revision="file")
    receipt = dict(request, source=source, status="ok", coverage="full")
    return dict(source=source, request=request), dict(grant="active", used=False, receipts=[receipt])


def prepare(path, barrier):
    global worker, gate
    worker = LocalHost(path)
    gate = barrier


def compete(pair):
    gate.wait(timeout=30)
    return worker.take(*pair)


class Checks(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)/"host.db"
        self.h = LocalHost(self.path, create=True)

    def test_restart_cancel_replay(self):
        second = LocalHost(self.path)
        for i, text in enumerate(("", "beforeword", "\ufeffe\u0301\x00\r\n🪶", "𐀀"*4088)):
            p,e = fixture(i,text)
            self.assertIsNone(self.h.issue(p))
            t=self.h.issue(p,POLICY)
            self.assertIsNone(second.issue(p,POLICY))
            self.assertFalse(second.cancel(t[:-1]+bytes([t[-1]^1])))
            self.assertEqual(second.take(t,e),dict(step="RETURN",output=text))
            self.assertEqual(self.h.take(t,e), HALT)
        p,e=fixture(5)
        t=self.h.issue(p,POLICY)
        self.assertTrue(second.cancel(t))
        self.assertFalse(self.h.cancel(t))
        self.assertEqual(self.h.take(t,e), HALT)

    def test_invalid_evidence(self):
        for i,key in enumerate(["run","file","revision","source","status","coverage","extra","used","grant","receipts"]):
            p,e=fixture(i)
            t=self.h.issue(p,POLICY)
            altered=e.copy()
            if key in e:
                altered[key]={"used":0,"receipts":e["receipts"]*2,"grant":"active "}[key]
            else:
                r=e["receipts"][0].copy()
                r[key]=r.get(key,"")+"!"
                altered["receipts"]=[r]
            self.assertEqual(self.h.take(t,altered),HALT)
            self.assertEqual(self.h.take(t,e),HALT)

    def test_race(self):
        p,e=fixture(7)
        t=self.h.issue(p,POLICY)
        ctx=multiprocessing.get_context("spawn")
        with ctx.Pool(4,prepare,(self.path,ctx.Barrier(4))) as pool:
            results=pool.map(compete,[(t,e)]*4,chunksize=1)
        self.assertEqual(sum(row["step"]=="RETURN" for row in results),1)

    def test_inert_and_bounds(self):
        p,e=fixture(8)
        for source in ["[x][y]","[\ud800]","["+"x"*4095+"]"]:
            self.assertIsNone(self.h.issue(dict(p,source=source),POLICY))
        self.assertIsNone(self.h.issue(dict(p,veto=False),POLICY))
        t=self.h.issue(p,POLICY)
        self.path.unlink()
        self.assertEqual(self.h.take(t,e),HALT)
        with self.assertRaises(Unavailable):
            LocalHost(self.path)


if __name__ == "__main__":
    unittest.main()
