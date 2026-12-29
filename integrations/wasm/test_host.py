"""Race eight Wasmtime instances against the same host-issued ticket."""
import multiprocessing
from pathlib import Path
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "core" / "reading")]
from durable import Ledger, Unavailable
from durable_wasm import WasmCheck

WORKERS = 8
SOURCE = "A[beforeword] e\u0301\r\n".encode()
EDIT = ("extract", {"left": "[", "right": "]"})


def worker(path, barrier):
    global process_db, gate
    process_db = Ledger(path, timeout=15, checker=WasmCheck())
    gate = barrier


def compete(job):
    step, ticket = job
    reader = process_db.session("a", "scope")
    gate.wait(timeout=30)
    if step == "RETURN":
        return reader.take(ticket)
    return reader.release(ticket, b"beforeword", "stop")


class ConcurrentCheck(unittest.TestCase):
    def test_wasm_processes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.db"
            host = Ledger.create(path, checker=WasmCheck())
            with self.assertRaises(Unavailable):
                Ledger(path)
            r = host.session("a", "scope")
            self.assertTrue(r.halt(SOURCE)["accepted"])
            ticket = r.grant(*EDIT)
            self.assertTrue(r.resume(ticket, SOURCE, *EDIT)["accepted"])
            ctx = multiprocessing.get_context("spawn")
            with ctx.Pool(WORKERS, worker, (path, ctx.Barrier(WORKERS))) as pool:
                for step in ("RETURN", "RELEASE"):
                    rows = pool.map(compete, [(step, ticket)] * WORKERS, chunksize=1)
                    self.assertEqual(sum(row["accepted"] for row in rows), 1)
                    for row in rows:
                        if row["accepted"]:
                            self.assertEqual((row["step"], row["output"]), (step, b"beforeword"))
                        else:
                            self.assertEqual((row["step"], row["output"]), ("HALT", None))
            self.assertTrue(r.cancel())
            self.assertIsNone(r.renew(ticket, *EDIT))

    def test_largest_result_and_invalid_bytes(self):
        check = WasmCheck()
        cp = chr(0x10ffff)
        self.assertEqual(check(cp.encode()*4096, "wrap", {"left": cp, "right": cp}), cp.encode()*4098)
        for bad in (b"x"*4097, b"\xff", b"x"*16385, b"\xed\xa0\x80"):
            with self.assertRaises(ValueError):
                check(bad, "upper", {})


if __name__ == "__main__":
    unittest.main()
