"""Host-owned, one-attempt extraction with Core, SQLite and Wasmtime."""

from hashlib import sha256
from secrets import token_bytes

from core.reading.durable import Ledger, Unavailable
from integrations.wasm.durable_wasm import WasmCheck

POLICY = "model-extract-once"
_IDS = ("run", "file", "revision")
# ECMAScript trim, for parity with the Node host.
_SPACE = "\t\n\v\f\r \u00a0\u1680\u2028\u2029\u202f\u205f\u3000\ufeff" + "".join(
    map(chr, range(0x2000, 0x200b))
)


def _halt(reason):
    return {"step": "HALT", "output": None, "reason": reason}


class _Reject(ValueError):
    pass


def _shape(value, fields, reason):
    # Never dispatch to an input object's copy, equality or conversion hooks.
    if type(value) is not dict or len(value) != len(fields):
        raise _Reject(reason)
    items = tuple(value.items())
    if len(items) != len(fields) or any(type(k) is not str for k, _ in items):
        raise _Reject(reason)
    data = dict(items)
    if data.keys() != set(fields):
        raise _Reject(reason)
    return data


def _literal(value, expected):
    return type(value) is str and value == expected


def _key(request):
    raw = bytearray()
    for name in _IDS:
        text = request[name]
        if type(text) is not str or not 1 <= len(text) <= 512 or not text.strip(_SPACE):
            raise _Reject("provenance")
        try:
            part = text.encode("utf-8")
        except UnicodeError:
            raise _Reject("provenance") from None
        if len(part) > 512:
            raise _Reject("provenance")
        raw.extend(len(part).to_bytes(2, "big"))
        raw.extend(part)
    return sha256(raw).digest()


def _completion(value, reason):
    pair = _shape(value, ("text", "finish"), reason)
    text = pair["text"]
    if not _literal(pair["finish"], "stop") or type(text) is not str or len(text) > 4096:
        raise _Reject(reason)
    try:
        return text.encode("utf-8")
    except UnicodeError:
        raise _Reject(reason) from None


def _check(proposal, key, source):
    data = _shape(proposal, ("operator", "host", "decision", "draft"), "input")
    if _literal(data["operator"], "veto"):
        raise _Reject("operator_veto")
    if not _literal(data["operator"], "allow"):
        raise _Reject("operator_invalid")
    label = _completion(data["decision"], "decision_invalid")
    if label == b"HALT":
        raise _Reject("model_halt")
    if label != b"RESUME":
        raise _Reject("decision_invalid")
    host = _shape(data["host"], ("grant", "used", "receipts"), "grant")
    if not _literal(host["grant"], "active") or host["used"] is not False:
        raise _Reject("grant")
    rows = host["receipts"]
    if type(rows) is not list or len(rows) != 1:
        raise _Reject("receipt")
    snapshot = rows[:2]
    if len(snapshot) != 1:
        raise _Reject("receipt")
    row = _shape(snapshot[0], (*_IDS, "status", "coverage", "source"), "receipt")
    if not _literal(row["status"], "ok") or not _literal(row["coverage"], "full"):
        raise _Reject("receipt")
    if _key(row) != key:
        raise _Reject("provenance")
    if not _literal(row["source"], source.decode("utf-8")):
        raise _Reject("source")
    draft = _completion(data["draft"], "draft_invalid")
    # UTF-8 never embeds ASCII brackets in another scalar's octets. Match the
    # original bytes before resuming, even if the local checker is unavailable.
    if draft != source[source.index(b"[")+1:source.index(b"]")]:
        raise _Reject("draft_mismatch")
    return draft


class DecisionHost:
    """Keep the database, tickets, operator, host evidence and Python runtime private."""

    __slots__ = ("__ledger",)

    def __init__(self, path, *, create=False):
        if type(create) is not bool:
            raise ValueError("Expected an explicit creation flag")
        check = WasmCheck()
        self.__ledger = (Ledger.create(path, capacity=4096, checker=check) if create
                         else Ledger(path, checker=check))
        if self.__ledger._capacity != 4096:
            raise Unavailable("Expected a dedicated decision ledger")

    def _session(self, ticket):
        # The durable scope authenticates this random host ticket, including
        # after Core discards the internal nonce when closing a session.
        if type(ticket) is not bytes or len(ticket) != 64:
            raise _Reject("ticket")
        scope = POLICY + ":" + sha256(ticket).hexdigest()
        return self.__ledger.session(ticket[:32].hex(), scope)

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
            ticket = key + token_bytes(32)
            held = self._session(ticket).halt(source.encode("utf-8"), ttl=300)
            if held["accepted"] and held["step"] == "HALT":
                return ticket
        except (OSError, ValueError, RuntimeError):
            pass
        return None

    def cancel(self, ticket=None, *extra, **kwargs):
        try:
            session = self._session(ticket)
            # Only an unclaimed ticket can be cancelled, in the same SQLite
            # transaction as the state check. A loser cannot stop a winner.
            with self.__ledger._write() as db:
                if session._row(db, None, initial=True) is None:
                    return False
                session._close(db)
                return not extra and not kwargs
        except (Unavailable, ValueError):
            return False

    def _claim(self, ticket):
        session = self._session(ticket)
        # Core commits held -> granted before any part of the proposal is
        # inspected. Only this process gets the separate, private Core nonce.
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
            session, nonce, source = self._claim(ticket)
            try:
                if extra or kwargs:
                    raise _Reject("input")
                draft = _check(proposal, ticket[:32], source)
                resumed = session.resume(nonce, source, "extract", {"left": "[", "right": "]"})
                if not resumed["accepted"] or resumed["step"] != "RESUME":
                    raise _Reject("core")
                local = session.take(nonce)  # Core compares its result with Wasmtime.
                if not local["accepted"] or local["step"] != "RETURN":
                    raise _Reject("core")
                if local["output"] != draft:
                    raise _Reject("core")
                result = session.release(nonce, draft, "stop")
                if not result["accepted"] or result["step"] != "RELEASE" or result["output"] != draft:
                    raise _Reject("core")
            finally:
                closed = session.cancel()
            if closed:
                return {"step": "RELEASE", "output": draft.decode("utf-8"), "reason": "exact"}
        except _Reject as exc:
            return _halt(str(exc))
        except (OSError, ValueError, RuntimeError):
            pass
        return _halt("core")
