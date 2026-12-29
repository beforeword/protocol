"""Synthetic conformance, restart and race tests. No provider, runtime logs or network."""
from concurrent.futures import ThreadPoolExecutor
import json
import multiprocessing
import os
from pathlib import Path
from subprocess import run
import sys
from tempfile import TemporaryDirectory
from threading import Event
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from integrations.decision.python.decision import DecisionHost, POLICY, Unavailable, WasmCheck
from integrations.decision.python import decision
from integrations.decision.python.demo import demo


def halt(reason):
    return {"step": "HALT", "output": None, "reason": reason}


def release(text):
    return {"step": "RELEASE", "output": text, "reason": "exact"}


def example(i, text="\ufeffe\u0301\0\r\n🚀"):
    source = "L[" + text + "]R"
    request = dict(run=str(i), file="file", revision="v1")
    receipt = dict(request, status="ok", coverage="full", source=source)
    return dict(source=source, request=request), dict(
        operator="allow", decision=dict(text="RESUME", finish="stop"),
        draft=dict(text=text, finish="stop"),
        host=dict(grant="active", used=False, receipts=[receipt]))


def cases():
    for index, text in enumerate(("", "beforeword", "\ufeffe\u0301\0\r\n🚀", "𐀀"*4092)):
        yield (*example("good"+str(index), text), release(text))
    mutations = [
        ("input", "extra", True), ("operator_veto", "operator", "veto"),
        ("operator_invalid", "operator", True), ("operator_invalid", "operator", "allow "),
        ("model_halt", "decision.text", "HALT"), ("decision_invalid", "decision.finish", "length"),
        ("decision_invalid", "decision.text", "RESUME\n"), ("decision_invalid", "decision.text", None),
        ("decision_invalid", "decision.extra", "RESUME"), ("decision_invalid", "decision", "RESUME"),
        ("grant", "host.grant", "revoked"), ("grant", "host.used", 0),
        ("grant", "host.extra", "ok"), ("grant", "host.used", True),
        ("receipt", "host.receipts", []), ("receipt", "host.receipts", [{}, {}]),
        ("receipt", "host.receipts", {}), ("receipt", "row.coverage", "prefix"),
        ("receipt", "row.status", "error"), ("receipt", "row.extra", True),
        ("provenance", "row.file", ""), ("provenance", "row.revision", "v2"),
        ("provenance", "row.run", "\ud800"), ("source", "row.source", False),
        ("source", "row.source", "Z[\ufeffe\u0301\0\r\n🚀]R"),
        ("draft_invalid", "draft.finish", "length"), ("draft_invalid", "draft.text", "\udfff"),
        ("draft_invalid", "draft.text", False), ("draft_invalid", "draft.text", "a"*4097),
        ("draft_invalid", "draft.extra", "ok"), ("draft_mismatch", "draft.text", ""),
        ("draft_mismatch", "draft.text", "\ufeffé\0\r\n🚀"),
    ]
    for i, (reason, field, value) in enumerate(mutations):
        data, ev = example(i)
        target, _, key = field.rpartition(".")
        bucket = ev["host"]["receipts"][0] if target == "row" else ev[target] if target else ev
        bucket[key] = value
        yield data, ev, halt(reason)
    for field, reason in (("outer", "input"), ("decision", "decision_invalid"),
                          ("host", "grant"), ("row", "receipt"), ("draft", "draft_invalid")):
        def selected(ev):
            if field == "row":
                return ev["host"]["receipts"][0]
            return ev if field == "outer" else ev[field]
        for key in selected(example(0)[1]):
            data, ev = example(f"remove.{field}.{key}")
            del selected(ev)[key]
            yield data, ev, halt(reason)
    for i, value in enumerate(("a"*512, "🪶"*128, "x"*513, "🚀"*129, "\ufeff", "\x85", "", "\udfff", 1)):
        data, ev = example(f"id{i}", "ok")
        data["request"]["file"] = ev["host"]["receipts"][0]["file"] = value
        yield data, ev, release("ok") if i in (0, 1, 5) else None
    for i, source in enumerate(("[a][b]", "][", "[\ud800]", "["+"x"*4095+"]", "x")):
        data, ev = example("invalid"+str(i))
        data["source"] = source
        yield data, ev, None


def worker(path, gate):
    global host, barrier
    host, barrier = DecisionHost(path), gate


def compete(job):
    action, ticket, evidence = job
    barrier.wait(timeout=30)
    if action == "issue":
        return host.issue(evidence, POLICY)
    return host.cancel(ticket) if action == "cancel" else host.take(ticket, evidence)


def crash(path, ticket):
    # Simulate process loss after Core commits the claim, before checking evidence.
    DecisionHost(path)._claim(ticket)
    os._exit(17)


class HostTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "ledger.db"
        self.host = DecisionHost(self.path, create=True)

    def test_python_and_node(self):
        rows, expected = [], []
        for original, evidence, result in cases():
            rows.append(dict(original=original, evidence=evidence, policy=POLICY))
            ticket = self.host.issue(original, POLICY)
            if result is None:
                self.assertIsNone(ticket)
                expected.append(None)
                continue
            pair = [self.host.take(ticket, evidence), self.host.take(ticket, evidence)]
            self.assertEqual(pair, [result, halt("repeat")], original["request"])
            expected.append(pair)
        node = run(["node", str(HERE / "parity.mjs")], input=json.dumps(rows), text=True,
                   capture_output=True, timeout=30)
        self.assertEqual(node.returncode, 0, node.stderr)
        self.assertEqual(json.loads(node.stdout), expected)

    def test_claim_and_restart(self):
        data, ev = example(1, "exact")
        self.assertIsNone(self.host.issue(data))
        self.assertIsNone(self.host.issue(data, POLICY, None))
        ticket = self.host.issue(data, POLICY)
        other = DecisionHost(self.path)
        data["request"]["file"] = "replacement"
        data["source"] = "[replacement]"
        self.assertIsNone(other.issue(dict(example(1)[0], source="[different]"), POLICY))
        for fake in [None, {}, bytearray(ticket), ticket[:-1]+bytes([ticket[-1]^1])]:
            self.assertEqual(other.take(fake, ev), halt("ticket"))
            self.assertFalse(other.cancel(fake))
        separate = DecisionHost(self.path.with_name("other.db"), create=True)
        self.assertIsNotNone(separate.issue(example(1)[0], POLICY))
        self.assertEqual(separate.take(ticket, ev), halt("ticket"))
        self.assertEqual(other.take(ticket, ev), release("exact"))
        self.assertEqual(DecisionHost(self.path).take(ticket, ev), halt("repeat"))
        for i in range(2, 6):
            data, ev = example(i)
            ticket = self.host.issue(data, POLICY)
            if i == 2:
                self.assertTrue(other.cancel(ticket))
            if i == 3:
                self.assertFalse(other.cancel(ticket, "extra"))
            if i == 4:
                self.assertEqual(other.take(ticket, ev, "extra"), halt("input"))
            if i == 5:
                self.assertEqual(other.take(ticket), halt("input"))
            self.assertEqual(self.host.take(ticket, ev), halt("repeat"))
            self.assertFalse(self.host.cancel(ticket))
            self.assertIsNone(other.issue(data, POLICY))

    def test_strict_types_and_priority(self):
        class Forged(str):
            def __eq__(self, value):
                raise AssertionError("caller hook executed")

        class Spoof(dict):
            def copy(self):
                raise AssertionError("caller hook executed")

        class Rows(list):
            def __getitem__(self, key):
                raise AssertionError("caller hook executed")

        for i, (field, value, reason) in enumerate([
            ("operator", Forged("allow"), "operator_invalid"),
            ("decision", Spoof(text="RESUME", finish="stop"), "decision_invalid"),
            ("host", dict(grant="active", used=False, receipts=Rows([{}])), "receipt"),
            ("draft", dict(text=Forged("x"), finish="stop"), "draft_invalid"),
            ("operator", "veto", "operator_veto"),
        ]):
            data, ev = example(i, "x")
            ticket = self.host.issue(data, POLICY)
            ev[field] = value
            if field == "operator":
                ev["decision"] = {}
            self.assertEqual(self.host.take(ticket, ev), halt(reason))
            self.assertEqual(self.host.take(ticket, example(i, "x")[1]), halt("repeat"))
        for bad in ("\ufeff", "🚀"*129, "\ud800", Forged("run"), 0):
            data, _ = example(8)
            data["request"]["run"] = bad
            self.assertIsNone(self.host.issue(data, POLICY))

    def test_malformed_named_invocation_spends_ticket(self):
        data, ev = example("named")
        ticket = self.host.issue(data=data, policy=POLICY)
        self.assertEqual(self.host.take(ticket=ticket, proposal=ev, extra=True), halt("input"))
        self.assertEqual(self.host.take(ticket, ev), halt("repeat"))
        data, ev = example("cancel")
        ticket = self.host.issue(data, POLICY)
        self.assertFalse(self.host.cancel(ticket=ticket, extra=False))
        self.assertEqual(self.host.take(ticket, ev), halt("repeat"))

    def test_rejects_before_computing(self):
        with patch.object(WasmCheck, "__call__", side_effect=RuntimeError("offline")) as check:
            for data, ev, expected in cases():
                if expected is None or expected["step"] != "HALT":
                    continue
                ticket = self.host.issue(data, POLICY)
                self.assertEqual(self.host.take(ticket, ev), expected)
                self.assertEqual(self.host.take(ticket, ev), halt("repeat"))
            check.assert_not_called()

    def test_claim_precedes_validation(self):
        data, ev = example("race", "x")
        other = DecisionHost(self.path)
        check = decision._check
        for mode, expected in (("allow", release("x")), ("veto", halt("operator_veto"))):
            data["request"]["run"] = ev["host"]["receipts"][0]["run"] = mode
            ticket = self.host.issue(data, POLICY)
            claimed, resume = Event(), Event()

            def paused(*args):
                claimed.set()
                if not resume.wait(15):
                    raise AssertionError("timed out")
                return check(*args)

            with patch.object(decision, "_check", paused), ThreadPoolExecutor(1) as pool:
                first = pool.submit(self.host.take, ticket, dict(ev, operator=mode))
                try:
                    self.assertTrue(claimed.wait(15))
                    self.assertFalse(other.cancel(ticket))
                    self.assertEqual(other.take(ticket, ev), halt("repeat"))
                    self.assertIsNone(other.issue(data, POLICY))
                finally:
                    resume.set()
                self.assertEqual(first.result(timeout=15), expected)

    def test_demo(self):
        rows = demo()
        self.assertEqual([r["result"] for r in rows],
                         [halt(reason) for reason in ("operator_veto", "model_halt", "decision_invalid",
                                                      "decision_invalid", "grant", "receipt", "provenance",
                                                      "source", "draft_mismatch")] + [release("beforeword")])
        self.assertTrue(all(r["replay"] == "repeat" for r in rows))

    def test_replacement_expiry_and_wasm_failure(self):
        data, ev = example(1, "x")
        ticket = self.host.issue(data, POLICY)
        with patch.object(WasmCheck, "__call__", return_value=b"wrong"):
            self.assertEqual(self.host.take(ticket, ev), halt("core"))
        self.assertEqual(self.host.take(ticket, ev), halt("repeat"))
        data, ev = example(2, "x")
        ticket = self.host.issue(data, POLICY)
        with patch("core.reading.durable._now", return_value=2**60):
            self.assertEqual(self.host.take(ticket, ev)["step"], "HALT")
        self.assertEqual(self.host.take(ticket, ev), halt("repeat"))
        data, ev = example(3)
        ticket = self.host.issue(data, POLICY)
        self.path.rename(self.path.with_suffix(".old"))
        with self.assertRaises(Unavailable):
            DecisionHost(self.path)
        replacement = DecisionHost(self.path, create=True)
        self.assertEqual(self.host.take(ticket, ev), halt("core"))
        self.assertEqual(replacement.take(ticket, ev), halt("ticket"))

    def test_process_loss_and_competition(self):
        ctx = multiprocessing.get_context("spawn")
        data, ev = example(1)
        ticket = self.host.issue(data, POLICY)
        p = ctx.Process(target=crash, args=(self.path, ticket))
        p.start()
        p.join(30)
        self.assertEqual(p.exitcode, 17)
        self.assertEqual(DecisionHost(self.path).take(ticket, ev), halt("repeat"))
        with ctx.Pool(4, worker, (self.path, ctx.Barrier(4))) as pool:
            data, ev = example("simultaneous", "exact")
            issued = pool.map(compete, [("issue", None, data)]*4, chunksize=1)
            self.assertEqual(issued.count(None), 3)
            ticket = next(t for t in issued if t is not None)
            self.assertEqual(self.host.take(ticket, ev), release("exact"))
            for i, actions in enumerate([["take"]*4, ["cancel"]+["take"]*3,
                                         ["veto"]+["take"]*3], start=2):
                data, ev = example(i, "exact")
                ticket = self.host.issue(data, POLICY)
                jobs = [(a, ticket, dict(ev, operator="veto") if a == "veto" else ev) for a in actions]
                outcomes = pool.map(compete, jobs, chunksize=1)
                winners = [o for o in outcomes if o not in [False, halt("repeat")]]
                self.assertEqual(len(winners), 1, outcomes)
                self.assertIn(winners[0], [release("exact")] +
                              ([True] if "cancel" in actions else []) +
                              ([halt("operator_veto")] if "veto" in actions else []))
                self.assertEqual(self.host.take(ticket, ev), halt("repeat"))


if __name__ == "__main__":
    unittest.main()
