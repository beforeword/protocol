"""Offline tests for persistent host control, including independent processes."""
import contextlib
import multiprocessing
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import durable
from durable import Ledger, Unavailable

SOURCE = "\ufeff [beforeword]  e\u0301\r\n\x00".encode()
ANSWER = b"beforeword"
OP = ("extract", {"left": "[", "right": "]"})
PROCESS = multiprocessing.get_context("spawn")
WORKERS = 8


def opened(path):
    return Ledger(path, timeout=10).session("a", "owner/turn")


def init_pool(barrier):
    global gate
    gate = barrier


def contend(task):
    path, name, args = task
    reader = opened(path)
    gate.wait(timeout=30)
    value = getattr(reader, name)(*args)
    return os.getpid(), value


def terminate_at_commit(path, ticket, after):
    ledger = Ledger(path)
    write = ledger._write

    @contextlib.contextmanager
    def abrupt():
        with write() as db:
            yield db
            if not after:
                os._exit(31)
        os._exit(32)

    ledger._write = abrupt
    ledger.session("a", "owner/turn").take(ticket)
    raise AssertionError("Crash hook was not reached")


class Host(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "ledger.db"
        self.db = Ledger.create(self.path)
        self.r = opened(self.path)

    def grant(self, source=SOURCE, command=OP):
        self.assertTrue(self.r.halt(source)["accepted"])
        ticket = self.r.grant(*command)
        self.assertIs(type(ticket), bytes)
        return ticket

    def ready(self):
        ticket = self.grant()
        self.assertTrue(opened(self.path).resume(ticket, SOURCE, *OP)["accepted"])
        return ticket

    def reject(self, value):
        self.assertEqual([value["step"], value["accepted"], value["output"], value["record"]],
                         ["HALT", False, None, None])

    def test_process_race(self):
        with PROCESS.Pool(WORKERS, init_pool, (PROCESS.Barrier(WORKERS),)) as workers:
            def race(method, *args):
                values = workers.map(contend, [(self.path, method, args)] * WORKERS, chunksize=1)
                self.assertEqual(len({pid for pid, _ in values}), WORKERS)
                winners = []
                for _, value in values:
                    if type(value) is dict:
                        if value["accepted"]:
                            winners.append(value)
                        else:
                            self.reject(value)
                    elif value:
                        winners.append(value)
                self.assertEqual(len(winners), 1, method)
                return winners[0]

            self.assertEqual(race("halt", SOURCE)["output"], SOURCE)
            t = race("grant", *OP)
            self.assertEqual(race("resume", t, SOURCE, *OP)["step"], "RESUME")
            self.assertEqual(race("take", t)["output"], ANSWER)
            self.assertEqual(race("release", t, ANSWER, "stop")["output"], ANSWER)
            newer = race("renew", t, *OP)
            self.assertNotEqual(t, newer)
            self.assertTrue(race("cancel"))
            self.reject(opened(self.path).resume(newer, SOURCE, *OP))

    def test_crash_before_and_after_commit(self):
        ticket = self.ready()
        for after in (False, True):
            child = PROCESS.Process(target=terminate_at_commit, args=(self.path, ticket, after))
            child.start()
            child.join(30)
            if child.is_alive():
                child.kill()
                child.join()
            self.assertEqual(child.exitcode, 32 if after else 31)
        # Neither dying worker returned a result. Only the second transaction committed.
        self.reject(opened(self.path).take(ticket))
        self.assertEqual(opened(self.path).release(ticket, ANSWER, "stop")["output"], ANSWER)
        self.reject(opened(self.path).release(ticket, ANSWER, "stop"))

    def test_replay_and_fresh_ticket(self):
        ticket = self.ready()
        self.assertEqual(self.r.take(ticket)["output"], ANSWER)
        fresh = opened(self.path).renew(ticket, *OP)
        self.assertNotEqual(ticket, fresh)
        self.reject(self.r.release(ticket, ANSWER, "stop"))
        self.assertTrue(self.r.resume(fresh, SOURCE, *OP)["accepted"])
        self.assertEqual(self.r.take(fresh)["output"], ANSWER)
        self.reject(self.r.release(ticket, ANSWER, "stop"))
        self.assertTrue(self.r.release(fresh, ANSWER, "stop")["accepted"])
        self.reject(self.r.release(fresh, ANSWER, "stop"))

    def test_cancellation_all_phases(self):
        for i in range(5):
            reader = self.db.session(str(i), "scope")
            reader.halt(SOURCE)
            t = reader.grant(*OP) if i else None
            if i >= 2:
                reader.resume(t, SOURCE, *OP)
            if i >= 3:
                reader.take(t)
            if i >= 4:
                reader.release(t, ANSWER, "stop")
            self.assertTrue(reader.cancel())
            reader = Ledger(self.path).session(str(i), "scope")
            self.assertFalse(reader.cancel())
            self.reject(reader.halt(SOURCE))
            self.assertIsNone(reader.grant(*OP))
            self.assertIsNone(reader.renew(t, *OP))
            self.reject(reader.resume(t, SOURCE, *OP))
            self.reject(reader.take(t))
            self.reject(reader.release(t, ANSWER, "stop"))
        with contextlib.closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM sessions WHERE source IS NOT NULL OR ticket IS NOT NULL").fetchone()[0], 0)

    def test_failed_edits_spend_ticket(self):
        for i, (source, op, args) in enumerate([
            (SOURCE.replace(b"  ", b" "), *OP), (SOURCE.replace(b"\r\n", b"\n"), *OP),
            (SOURCE.replace(b"e\xcc\x81", "é".encode()), *OP), (SOURCE, "upper", {}),
            (SOURCE, "extract", {"left": "[", "right": " "}), (SOURCE, "extract", dict(OP[1], x=1)),
            (b"\xff", *OP), (b"x" * 16385, *OP), (None, *OP),
        ]):
            r = self.db.session(str(i), "scope")
            r.halt(SOURCE)
            ticket = r.grant(*OP)
            self.reject(r.resume(ticket, source, op, args))
            self.reject(r.resume(ticket, SOURCE, *OP))
            self.assertIsNone(r.grant(*OP))

    def test_release_false_completion(self):
        for i, (candidate, reason) in enumerate([(ANSWER, "length"), (None, "stop"), (ANSWER + b"\n", "stop"),
                                                 (ANSWER, None), (b"x" * 16393, "stop"), (b"\xff", "stop")]):
            r = self.db.session(str(i), "scope")
            r.halt(SOURCE)
            t = r.grant(*OP)
            r.resume(t, SOURCE, *OP)
            r.take(t)
            self.reject(r.release(t, candidate, reason))
            self.reject(r.release(t, ANSWER, "stop"))
            self.assertIsNone(r.renew(t, *OP))

    def test_wrong_scope_wrong_ticket(self):
        t = self.grant()
        other = self.db.session("a", "another/turn")
        self.reject(other.resume(t, SOURCE, *OP))
        self.assertFalse(other.cancel())
        for wrong in (None, b"", "not a ticket", bytes(32), bytearray(t)):
            self.reject(self.r.resume(wrong, SOURCE, *OP))
        self.assertTrue(self.r.resume(t, SOURCE, *OP)["accepted"])
        self.assertEqual(self.r.take(t)["output"], ANSWER)

    def test_bounds_snapshots_and_zero_length(self):
        for key in ("", "x"*129, "😄"*33, "\ud800", None, 5):
            with self.assertRaises(ValueError):
                self.db.session(key, "scope")
        for index, source in enumerate((b"\xff", b"a"*4097, b"x"*16385, None, memoryview(b"x"))):
            reader = self.db.session(str(index), "test")
            self.reject(reader.halt(source))
            self.reject(reader.halt(b"x"))
        for i, ttl in enumerate((True, 0, -1, 86401, 1.0, None)):
            self.reject(self.db.session("ttl"+str(i), "test").halt(b"x", ttl=ttl))
        original = bytearray(b"[]")
        operands = dict(OP[1])
        ticket = self.grant(original, ("extract", operands))
        original[0] = 0
        operands.clear()
        self.assertTrue(self.r.resume(ticket, b"[]", *OP)["accepted"])
        self.assertEqual(self.r.take(ticket)["output"], b"")
        self.assertEqual(self.r.release(ticket, b"", "stop")["output"], b"")
        cp = chr(0x10ffff)
        r = self.db.session("boundary", "test")
        r.halt(cp.encode()*4096)
        args = ("wrap", {"left": cp, "right": cp})
        t = r.grant(*args)
        r.resume(t, cp.encode()*4096, *args)
        self.assertEqual(len(r.take(t)["output"]), 16392)
        self.assertEqual(len(r.release(t, cp.encode()*4098, "stop")["output"]), 16392)

    def test_stale_clock_and_expiry(self):
        with patch.object(durable, "_now", return_value=1000):
            self.r.halt(SOURCE, ttl=1)
            t = self.r.grant(*OP)
            self.db.session("other", "scope").halt(b"x", ttl=1)
        with patch.object(durable, "_now", return_value=999):
            self.reject(self.r.resume(t, SOURCE, *OP))
        with patch.object(durable, "_now", return_value=2000):
            self.assertEqual(self.db.expire(), 1)
            self.assertEqual(self.db.expire(), 0)
        with patch.object(durable, "_now", return_value=1001):
            self.reject(self.r.resume(t, SOURCE, *OP))

    def test_capacity_and_database_loss(self):
        with self.assertRaises(FileExistsError):
            Ledger.create(self.path)
        path = self.path.with_name("tiny.db")
        tiny = Ledger.create(path, capacity=1)
        a = tiny.session("a", "x")
        a.halt(b"a")
        self.assertTrue(a.cancel())
        with self.assertRaises(Unavailable):
            tiny.session("b", "x").halt(b"b")
        path.unlink()
        with self.assertRaises(Unavailable):
            a.halt(b"a")
        self.assertFalse(path.exists())
        Ledger.create(path)
        with self.assertRaises(Unavailable):
            a.halt(b"a")
        os.chmod(path, 0o644)
        with self.assertRaises(Unavailable):
            Ledger(path)

    def test_busy_no_receipt(self):
        t = self.ready()
        waiter = Ledger(self.path, timeout=.01).session("a", "owner/turn")
        with contextlib.closing(sqlite3.connect(self.path)) as db:
            db.execute("BEGIN IMMEDIATE")
            with self.assertRaises(Unavailable):
                waiter.take(t)
        self.assertEqual(waiter.take(t)["output"], ANSWER)

    def test_bad_comparator_and_no_downgrade(self):
        class Broken:
            name = "test-double"

            def __call__(self, source, op, args):
                if source == b"a":
                    raise RuntimeError("simulated trap")
                return b"unexpected"
        path = self.path.with_name("check.db")
        ledger = Ledger.create(path, checker=Broken())
        with self.assertRaises(Unavailable):
            Ledger(path)
        for original in (b"a", b"b"):
            r = ledger.session(original.decode(), "scope")
            r.halt(original)
            t = r.grant("upper")
            r.resume(t, original, "upper")
            self.reject(r.take(t))
            self.reject(r.release(t, original.upper(), "stop"))
            self.assertIsNone(r.renew(t, "upper"))


if __name__ == "__main__":
    unittest.main()
