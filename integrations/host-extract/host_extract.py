"""Kirill Shebetov · optional Python adapter for trusted local extraction."""
from hashlib import sha256

from core.reading.durable import Ledger, Unavailable
from integrations.wasm.durable_wasm import WasmCheck

_POLICY = "local-extract-once"
_REQUEST = ("run", "file", "revision")
# Whitespace and line terminators removed by ECMAScript String.prototype.trim.
_SPACE = "\t\n\v\f\r \u00a0\u1680\u2028\u2029\u202f\u205f\u3000\ufeff" + "".join(
    chr(i) for i in range(0x2000, 0x200b)
)
_EDIT = ("extract", {"left": "[", "right": "]"})


def _shape(obj, keys):
    if type(obj) is not dict or len(obj) != len(keys):
        raise ValueError()
    data = obj.copy()
    if not all(type(k) is str for k in data) or data.keys() != set(keys):
        raise ValueError()
    return data


def _id(request):
    # Length-prefix each UTF-8 field. Equal values in different fields are valid.
    raw = bytearray()
    for key in _REQUEST:
        text = request[key]
        if type(text) is not str or not 1 <= len(text) <= 512 or not text.strip(_SPACE):
            raise ValueError()
        part = text.encode("utf-8")
        if len(part) > 512:
            raise ValueError()
        raw.extend(len(part).to_bytes(2, "big"))
        raw.extend(part)
    return sha256(raw).digest()


def _bytes(source):
    if (type(source) is not str or len(source) > 4096 or source.count("[") != 1 or
            source.count("]") != 1 or source.index("[") >= source.index("]")):
        raise ValueError()
    return source.encode("utf-8")


def _evidence(host, key):
    data = _shape(host, ("grant", "used", "receipts"))
    rows = data["receipts"]
    if (type(data["grant"]) is not str or data["grant"] != "active" or data["used"] is not False or
            type(rows) is not list or len(rows) != 1):
        raise ValueError()
    receipt = _shape(rows[0], (*_REQUEST, "status", "coverage", "source"))
    if (type(receipt["status"]) is not str or receipt["status"] != "ok" or
            type(receipt["coverage"]) is not str or receipt["coverage"] != "full" or _id(receipt) != key):
        raise ValueError()
    return _bytes(receipt["source"])


class LocalHost:
    """Use a dedicated ledger for this policy. Only pass tickets between trusted workers."""
    def __init__(self, path, *, create=False):
        self._db = (Ledger.create(path, capacity=4096, checker=WasmCheck()) if create
                    else Ledger(path, checker=WasmCheck()))

    def issue(self, data=None, policy=None, *extra):
        if extra or type(policy) is not str or policy != _POLICY:
            return None
        try:
            original = _shape(data, ("source", "request"))
            key = _id(_shape(original["request"], _REQUEST))
            source = _bytes(original["source"])
            session = self._db.session(key.hex(), _POLICY)
            if session.halt(source, ttl=300)["accepted"]:
                nonce = session.grant(*_EDIT)
                if nonce is not None:
                    return key + nonce
        except (ValueError, Unavailable):
            return None
        return None

    def _pending(self, ticket, host=None, *, cancel=False):
        if type(ticket) is not bytes or len(ticket) != 64:
            return None
        key, nonce = ticket[:32], ticket[32:]
        session = self._db.session(key.hex(), _POLICY)
        # Same-checkout ledger internals let a cancellation authenticate the exact ticket.
        with self._db._write() as db:
            row = session._row(db, nonce)
            if not row or row["state"] != "granted":
                return None
            if cancel:
                session._close(db)
                return True
            try:
                source = _evidence(host, key)
                if source != row["source"]:
                    raise ValueError()
            except (ValueError, IndexError):
                session._close(db)
                return None
            return session, nonce, source

    def cancel(self, ticket=None, *extra):
        try:
            return bool(self._pending(ticket, cancel=True)) and not extra
        except Unavailable:
            return False

    def take(self, ticket=None, host=None, *extra):
        halt = {"step": "HALT", "output": None}
        try:
            pending = self._pending(ticket, None if extra else host)
            if pending:
                session, nonce, source = pending
                if session.resume(nonce, source, *_EDIT)["accepted"]:
                    result = session.take(nonce)
                    if result["accepted"] and result["step"] == "RETURN" and session.cancel():
                        return {"step":"RETURN", "output":result["output"].decode("utf-8")}
        except (Unavailable, ValueError):
            return halt
        return halt
