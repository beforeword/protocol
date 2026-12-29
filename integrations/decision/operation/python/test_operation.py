"""Synthetic tests for the isolated durable operation route."""
import json
import multiprocessing
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))
from integrations.decision.operation.python import OperationHost, POLICY
from integrations.decision.python.decision import DecisionHost, POLICY as DRAFT_POLICY
from integrations.wasm.durable_wasm import WasmCheck
from core.reading.durable import Ledger, Unavailable


def halt(reason):
    return dict(step="HALT", output=None, reason=reason)


def exact(text):
    return dict(step="RELEASE", output=text, reason="exact")


def fixture(run, value="beforeword"):
    source = f"L[{value}]R"
    request = dict(run=str(run), file="α", revision="1")
    receipt = dict(request, status="ok", coverage="full", source=source)
    host = dict(grant="active", used=False, receipts=[receipt])
    return dict(request=request, source=source), dict(
        operator="allow", operation=dict(text="EXTRACT", finish="stop"),
        decision=dict(text="RESUME", finish="stop"), host=host)


def cases():
    for i, text in enumerate(("", "HALT", "RESUME", "EXTRACT", "e\u0301", "é",
                              "\ufeff\0\r\n👩‍💻\u2067שלום\u2069", "𐀀"*4092)):
        yield *fixture(f"text{i}", text), exact(text)
    mutations = [
        ("input", "draft", dict(text="beforeword", finish="stop")),
        ("operator_veto", "operator", "veto"), ("operator_invalid", "operator", 1),
        ("operation_invalid", "operation.finish", "length"),
        ("operation_invalid", "operation.extra", "EXTRACT"),
        ("decision_invalid", "decision.text", "RESUME "),
        ("decision_invalid", "decision.finish", "error"),
        ("model_halt", "decision.text", "HALT"),
        ("grant", "host.used", 0), ("grant", "host.grant", "revoked"),
        ("grant", "host.extra", True), ("receipt", "host.receipts", []),
        ("receipt", "host.receipts", [{}, {}]), ("receipt", "row.extra", True),
        ("receipt", "row.coverage", "prefix"), ("receipt", "row.status", "timeout"),
        ("provenance", "row.run", False), ("provenance", "row.file", "a"),
        ("provenance", "row.revision", "2"), ("source", "row.source", "L[beforeword]R "),
    ]
    for value in ["HALT","REVERSE","REPLACE","extract","EXTRACT\n",None,True,"\ud800"]:
        mutations.append(("operation_invalid", "operation.text", value))
    for i, (reason, path, value) in enumerate(mutations):
        original, proposal = fixture(i)
        layer, _, key = path.rpartition(".")
        target = proposal["host"]["receipts"][0] if layer == "row" else proposal[layer] if layer else proposal
        target[key] = value
        yield original, proposal, halt(reason)
    for i, source in enumerate(["no brackets", "][", "[x][y]", "[\udfff]", "["+"x"*4095+"]"]):
        original, proposal = fixture(f"invalid{i}")
        yield dict(original, source=source), proposal, None


def worker(path, barrier):
    global app, gate
    app, gate = OperationHost(path), barrier


def compete(job):
    action, ticket, proposal = job
    gate.wait(timeout=20)
    if action == "cancel":
        return app.cancel(ticket)
    if action == "issue":
        return app.issue(proposal, POLICY)
    return app.take(ticket, proposal)


class Checks(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "operation.db"
        self.h = OperationHost(self.path, create=True)

    def test_node_parity_and_replay(self):
        rows, expected = [], []
        second = OperationHost(self.path)
        for original, proposal, result in cases():
            rows.append([original, proposal])
            ticket = self.h.issue(original, POLICY)
            if result is None:
                self.assertIsNone(ticket)
                expected.append(None)
                continue
            pair = [second.take(ticket, proposal), self.h.take(ticket, proposal)]
            self.assertEqual(pair, [result, halt("repeat")], original["request"])
            self.assertIsNone(second.issue(original, POLICY))
            expected.append(pair)
        script = """
import {readFileSync} from "node:fs";
import {createOperationHost} from "../index.mjs";
const app=createOperationHost();
const results=JSON.parse(readFileSync(0,"utf8")).map(([input,data])=>{
  const ticket=app.issue(input,"model-operation-once");
  return ticket ? [app.take(ticket,data),app.take(ticket,data)] : null;
});
console.log(JSON.stringify(results));
"""
        result = subprocess.run(["node","--input-type=module","-e",script], cwd=HERE,
                                input=json.dumps(rows), text=True, capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), expected)

    def test_ledger_and_ticket_isolation(self):
        other = self.path.with_name("draft.db")
        draft = DecisionHost(other, create=True)
        with self.assertRaises(Unavailable):
            OperationHost(other)
        with self.assertRaises(Unavailable):
            DecisionHost(self.path)
        with self.assertRaises(Unavailable):
            Ledger(self.path, checker=WasmCheck())
        with self.assertRaises(FileExistsError):
            OperationHost(self.path, create=True)
        original, data = fixture("same")
        self.assertIsNone(self.h.issue(original, DRAFT_POLICY))
        self.assertIsNone(draft.issue(original, POLICY))
        ticket = self.h.issue(original, POLICY)
        foreign = draft.issue(original, DRAFT_POLICY)
        for fake in (foreign, b"OP1"+foreign, bytearray(ticket), ticket[:-1]+bytes([ticket[-1]^1])):
            self.assertFalse(self.h.cancel(fake))
            self.assertEqual(self.h.take(fake, data), halt("ticket"))
        self.assertFalse(draft.cancel(ticket))
        self.assertEqual(draft.take(ticket, data), halt("ticket"))
        self.assertEqual(self.h.take(ticket, dict(data, operator="veto")), halt("operator_veto"))
        self.assertEqual(OperationHost(self.path).take(ticket, data), halt("repeat"))
        self.assertTrue(draft.cancel(foreign))

    def test_binding_and_rejection_order(self):
        original, data = fixture(1)
        ticket = self.h.issue(original, POLICY)
        original["request"]["file"] = "new"
        original["source"] = "[new]"
        self.assertEqual(self.h.take(ticket, data), exact("beforeword"))
        with patch.object(WasmCheck, "__call__", return_value=b"wrong") as compare:
            for i, (operator, reason) in enumerate([("veto", "operator_veto"), ("allow", "operation_invalid")], 2):
                original, data = fixture(i)
                ticket = self.h.issue(original, POLICY)
                data.update(operator=operator, operation={}, decision={}, host={})
                self.assertEqual(self.h.take(ticket, data), halt(reason))
                self.assertEqual(self.h.take(ticket, fixture(i)[1]), halt("repeat"))
            compare.assert_not_called()
            original, data = fixture(4)
            ticket = self.h.issue(original, POLICY)
            self.assertEqual(self.h.take(ticket, data), halt("core"))
            compare.assert_called_once()
            self.assertEqual(self.h.take(ticket, data), halt("repeat"))

    def test_cancel_extra_args_and_expiry(self):
        for i in range(4):
            original, data = fixture(i)
            ticket = self.h.issue(original, POLICY)
            if i == 0:
                self.assertTrue(self.h.cancel(ticket))
            elif i == 1:
                self.assertFalse(self.h.cancel(ticket, False))
            elif i == 2:
                self.assertEqual(self.h.take(ticket, data, True), halt("input"))
            else:
                with patch("core.reading.durable._now", return_value=2**60):
                    self.assertEqual(self.h.take(ticket, data)["step"], "HALT")
            self.assertEqual(OperationHost(self.path).take(ticket, data), halt("repeat"))
            self.assertFalse(self.h.cancel(ticket))

    def test_two_processes(self):
        ctx = multiprocessing.get_context("spawn")
        with ctx.Pool(2, worker, (self.path, ctx.Barrier(2))) as pool:
            for i, action in enumerate(("take","cancel","veto")):
                original, data = fixture(i)
                issued = pool.map(compete, [("issue", None, original)]*2, chunksize=1)
                self.assertEqual(issued.count(None), 1)
                ticket = next(t for t in issued if t is not None)
                second = dict(data, operator="veto") if action == "veto" else data
                results = pool.map(compete, [("take", ticket, data), (action, ticket, second)], chunksize=1)
                outcomes = [x for x in results if x not in (False, halt("repeat"))]
                self.assertEqual(len(outcomes), 1, results)
                allowed = [exact("beforeword")]
                if action == "cancel":
                    allowed.append(True)
                if action == "veto":
                    allowed.append(halt("operator_veto"))
                self.assertIn(outcomes[0], allowed)
                self.assertEqual(self.h.take(ticket, data), halt("repeat"))


if __name__ == "__main__":
    unittest.main()
