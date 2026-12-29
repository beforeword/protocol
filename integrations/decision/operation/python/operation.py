"""Kirill Shebetov · beforeword.xyz · durable model-selected extraction."""
from hashlib import sha256
from secrets import token_bytes

from core.reading.durable import Ledger, Unavailable
from integrations.decision.python.decision import (
    _IDS, _Reject, _completion, _halt, _key, _literal, _shape,
)
from integrations.wasm.durable_wasm import WasmCheck

POLICY = "model-operation-once"
_PREFIX = b"OP1"


class _OperationCheck(WasmCheck):
    # The Core ledger verifies its checker identity on every transaction.
    # Changing the route or the pinned WASM module changes this identity.
    name = sha256(POLICY.encode("ascii") + b"\0" + bytes.fromhex(WasmCheck.name)).hexdigest()


def _authorize(proposal, key, original):
    data = _shape(proposal, ("operator", "operation", "decision", "host"), "input")
    if _literal(data["operator"], "veto"):
        raise _Reject("operator_veto")
    if not _literal(data["operator"], "allow"):
        raise _Reject("operator_invalid")
    if _completion(data["operation"], "operation_invalid") != b"EXTRACT":
        raise _Reject("operation_invalid")
    decision = _completion(data["decision"], "decision_invalid")
    if decision == b"HALT":
        raise _Reject("model_halt")
    if decision != b"RESUME":
        raise _Reject("decision_invalid")

    host = _shape(data["host"], ("grant", "used", "receipts"), "grant")
    if not _literal(host["grant"], "active") or host["used"] is not False:
        raise _Reject("grant")
    rows = host["receipts"]
    if type(rows) is not list:
        raise _Reject("receipt")
    snapshot = rows[:2]
    if len(snapshot) != 1:
        raise _Reject("receipt")
    record = _shape(snapshot[0], (*_IDS, "status", "coverage", "source"), "receipt")
    if not _literal(record["status"], "ok") or not _literal(record["coverage"], "full"):
        raise _Reject("receipt")
    if _key(record) != key:
        raise _Reject("provenance")
    if not _literal(record["source"], original.decode("utf-8")):
        raise _Reject("source")
    return record["source"].encode("utf-8")


class OperationHost:
    """Application-owned. Never expose the ledger or tickets to a model."""

    __slots__ = ("__ledger",)

    def __init__(self, path, *, create=False):
        if type(create) is not bool:
            raise ValueError("Expected a boolean creation flag")
        check = _OperationCheck()
        self.__ledger = (Ledger.create(path, capacity=4096, checker=check) if create
                         else Ledger(path, checker=check))
        if self.__ledger._capacity != 4096:
            raise Unavailable("Expected a dedicated operation ledger")

    def _session(self, ticket):
        if type(ticket) is not bytes or len(ticket) != 67 or not ticket.startswith(_PREFIX):
            raise _Reject("ticket")
        scope = POLICY + ":" + sha256(ticket).hexdigest()
        return self.__ledger.session(ticket[3:35].hex(), scope)

    def issue(self, data=None, policy=None, *extra, **kwargs):
        if extra or kwargs or not _literal(policy, POLICY):
            return None
        try:
            pair = _shape(data, ("source", "request"), "input")
            key = _key(_shape(pair["request"], _IDS, "provenance"))
            source = pair["source"]
            if (type(source) is not str or len(source) > 4096 or source.count("[") != 1
                    or source.count("]") != 1 or source.index("[") > source.index("]")):
                return None
            ticket = _PREFIX + key + token_bytes(32)
            held = self._session(ticket).halt(source.encode("utf-8"), ttl=300)
            if held["accepted"] and held["step"] == "HALT":
                return ticket
        except (OSError, ValueError, RuntimeError):
            pass
        return None

    def cancel(self, ticket=None, *extra, **kwargs):
        try:
            session = self._session(ticket)
            with self.__ledger._write() as db:
                if session._row(db, None, initial=True) is None:
                    return False
                session._close(db)
                return not extra and not kwargs
        except (Unavailable, ValueError):
            return False

    def _claim(self, ticket):
        session = self._session(ticket)
        # Core atomically claims the ticket before proposal validation. A
        # failed proposal or a worker lost after this commit cannot be retried.
        nonce = session.grant("extract", {"left": "[", "right": "]"})
        with self.__ledger._write() as db:
            if nonce is None:
                known = db.execute("SELECT 1 FROM sessions WHERE sid=? AND scope=?",
                                   (session._sid, session._scope)).fetchone()
                raise _Reject("repeat" if known else "ticket")
            row = session._row(db, nonce)
            if not row or row["state"] != "granted":
                raise _Reject("core")
            return session, nonce, row["source"]

    def take(self, ticket=None, proposal=None, *extra, **kwargs):
        try:
            session, nonce, original = self._claim(ticket)
            try:
                if extra or kwargs:
                    raise _Reject("input")
                supplied = _authorize(proposal, ticket[3:35], original)
                resume = session.resume(nonce, supplied, "extract", {"left": "[", "right": "]"})
                if not resume["accepted"] or resume["step"] != "RESUME":
                    raise _Reject("core")
                result = session.take(nonce)  # Private Core result, checked by Wasmtime.
                expected = original[original.index(b"[")+1:original.index(b"]")]
                if (not result["accepted"] or result["step"] != "RETURN"
                        or type(result["output"]) is not bytes or result["output"] != expected):
                    raise _Reject("core")
                replay = session.take(nonce)
                if replay["accepted"] or replay["step"] != "HALT" or replay["output"] is not None:
                    raise _Reject("core")
            finally:
                closed = session.cancel()
            # This route has no model-written draft. The application grants
            # RELEASE only for the verified Core bytes after durable closure.
            if closed:
                return dict(step="RELEASE", output=result["output"].decode("utf-8"), reason="exact")
        except _Reject as exc:
            return _halt(str(exc))
        except (OSError, ValueError, RuntimeError):
            pass
        return _halt("core")
