"""Synthetic scoped-operation checks. No Node, network or recorded replies."""
import multiprocessing
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))
from integrations.decision.operation.python import OperationHost, ScopedOperationHost, POLICY
from integrations.wasm.durable_wasm import WasmCheck


def fixture(run, text="beforeword"):
    request = dict(run=str(run), file="文件", revision="v1")
    source = "source [" + text + "]"
    receipt = dict(request, status="ok", coverage="full", source=source)
    return dict(source=source, request=request), dict(
        operator="allow", operation=dict(text="EXTRACT", finish="stop"),
        decision=dict(text="RESUME", finish="stop"),
        host=dict(grant="active", used=False, receipts=[receipt]),
    )


def halt(reason):
    return dict(step="HALT", output=None, reason=reason)


def release(text):
    return dict(step="RELEASE", output=text, reason="exact")


class Unexpected(str):
    def __eq__(self, other):
        raise AssertionError("Authorization invoked untrusted equality")


def start(path, gate):
    global host, barrier
    host, barrier = ScopedOperationHost(path), gate


def race(job):
    op, data, evidence = job
    barrier.wait(timeout=20)
    if op == "issue":
        return host.issue(data, POLICY, "EXTRACT")
    return host.take(data, evidence)


class ScopeChecks(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "scoped.db"
        self.host = ScopedOperationHost(self.path, create=True)

    def test_unauthorized_inputs_retire_before_any_model_call(self):
        bad = [((), {}), ((POLICY,), {}), (("EXTRACT",), {}),
               ((None, "EXTRACT"), {}), (("model-extract-once", "EXTRACT"), {}),
               ((Unexpected(POLICY), "EXTRACT"), {}), ((POLICY, "EXTRACT", True), {}),
               ((POLICY, "EXTRACT"), {"operation": "EXTRACT"}),
               ((POLICY, "EXTRACT"), {"policy": POLICY}),
               ((POLICY, "EXTRACT"), {"operator": "veto"}),
               ((), {"operation": "EXTRACT"}), ((POLICY,), {"op": "EXTRACT"})]
        for value in ("", "HALT", "RESUME", "beforeword", "extract", "EXTRACT ",
                      "EXTRACT\n", "ЕXTRACT", "EXTRАCT", "\ufeffEXTRACT", "EXTRACT\0",
                      "\ud800", True, None, 0, b"EXTRACT", Unexpected("EXTRACT"),
                      {"text":"EXTRACT","finish":"stop"}, ["EXTRACT"]):
            bad.append(((POLICY, value), {}))
        with patch.object(WasmCheck, "__call__", side_effect=AssertionError("Unexpected WASM check")) as check:
            for i, (args, kwargs) in enumerate(bad):
                data, evidence = fixture(i, "EXTRACT")
                self.assertIsNone(self.host.issue(data, *args, **kwargs))
                again = ScopedOperationHost(self.path)
                self.assertIsNone(again.issue(data, POLICY, "EXTRACT"))
                self.assertIsNone(again.issue(dict(data, source="[changed]"), POLICY, "EXTRACT"))
                self.assertEqual(again.take(None, evidence), halt("ticket"))
            check.assert_not_called()
        db = sqlite3.connect(self.path)
        try:
            rows = db.execute("SELECT state,source,ticket,turns FROM sessions").fetchall()
        finally:
            db.close()
        self.assertEqual(rows, [("closed", None, None, 0)] * len(bad))

    def test_exact_unicode_and_restart(self):
        for i, text in enumerate(("", "HALT", "beforeword", "EXTRACT", "\ufeffe\u0301\r\n👩‍💻\0")):
            data, evidence = fixture(i, text)
            ticket = self.host.issue(data, policy=POLICY, operation="EXTRACT")
            self.assertIs(type(ticket), bytes)
            data["request"]["run"] = "changed"
            data["source"] = "[changed]"
            self.assertEqual(ScopedOperationHost(self.path).take(ticket, evidence), release(text))
            self.assertEqual(self.host.take(ticket, evidence), halt("repeat"))

    def test_application_cannot_supply_the_model_reply(self):
        for i, (key, value, reason) in enumerate((
                ("operation", {"text":"HALT","finish":"stop"}, "operation_invalid"),
                ("operation", {"text":"EXTRACT","finish":"length"}, "operation_invalid"),
                ("operation", None, "operation_invalid"),
                ("operator", "veto", "operator_veto"),
                ("decision", {"text":"HALT","finish":"stop"}, "model_halt"),
                ("decision", {"text":"RESUME ","finish":"stop"}, "decision_invalid"),
                ("host", {"grant":"active","used":False,"receipts":[]}, "receipt"),
                ("scope", "EXTRACT", "input"))):
            data, evidence = fixture(i)
            ticket = self.host.issue(data, POLICY, "EXTRACT")
            self.assertEqual(self.host.take(ticket, dict(evidence, **{key:value})), halt(reason))
            self.assertEqual(ScopedOperationHost(self.path).take(ticket, evidence), halt("repeat"))

    def test_malformed_input_and_explicit_cancel(self):
        data, evidence = fixture(0)
        for malformed in (dict(data, source="[] []"), dict(data, source="[\ud800]"),
                          dict(data, operation="EXTRACT"), dict(data, request=dict(data["request"], run=""))):
            self.assertIsNone(self.host.issue(malformed, POLICY, "EXTRACT"))
        ticket = self.host.issue(data, POLICY, "EXTRACT")
        self.assertTrue(ScopedOperationHost(self.path).cancel(ticket))
        self.assertFalse(self.host.cancel(ticket))
        self.assertEqual(self.host.take(ticket, evidence), halt("repeat"))
        self.assertIsNone(self.host.issue(data, POLICY, "EXTRACT"))

    def test_ordinary_ticket_cannot_enter_scoped_route(self):
        ordinary = OperationHost(self.path)
        hosts = (ordinary, self.host)
        for i in range(2):
            data, evidence = fixture(i)
            owner, other = hosts[i], hosts[1-i]
            ticket = owner.issue(data, POLICY, *(["EXTRACT"] if i else []))
            self.assertEqual(other.take(ticket, evidence), halt("ticket"))
            self.assertFalse(other.cancel(ticket))
            self.assertIsNone(other.issue(data, POLICY, *([] if i else ["EXTRACT"])))
            self.assertEqual(owner.take(ticket, evidence), release("beforeword"))

    def test_concurrent_workers(self):
        ctx = multiprocessing.get_context("spawn")
        data, evidence = fixture(1)
        with ctx.Pool(2, start, (self.path, ctx.Barrier(2))) as pool:
            tickets = pool.map(race, [("issue", data, None)] * 2, chunksize=1)
            self.assertEqual(tickets.count(None), 1)
            ticket = next(t for t in tickets if t is not None)
            results = pool.map(race, [("take", ticket, evidence)] * 2, chunksize=1)
            self.assertCountEqual(results, [release("beforeword"), halt("repeat")])


if __name__ == "__main__":
    unittest.main()
