"""beforeword 2.9 · UTF-8 records and one-use edits. Python 3.11+, standard library."""

from __future__ import annotations

import sys
from threading import Lock

if sys.version_info < (3, 11):
    raise RuntimeError("Use Python 3.11 or later.")

_FLAGS = dict(status="RECORD_ONLY", authority="NONE", finalMeaningAllowed=False, encoding="UTF-8")
_ROLES = ("source", "quote", "request", "metadata")
_FIELDS = {"extract": ("left", "right"), "wrap": ("left", "right"),
           "replace": ("old", "new"), "count": ("char",), "upper": (), "reverse": ()}
_UPPER = str.maketrans("abcdefghijklmnopqrstuvwxyz", "ABCDEFGHIJKLMNOPQRSTUVWXYZ")
_EMPTY = object()


def _require(test: bool) -> None:
    if not test:
        raise ValueError("Invalid input")


def _snapshot(data: bytes | bytearray, limit: int = 4096) -> str:
    _require(type(data) in (bytes, bytearray) and len(data) <= 4 * limit)
    text = bytes(data).decode("utf-8", "strict")
    _require(len(text) <= limit)
    return text


def _map(text: str) -> dict:
    cells, slots = [], []
    byte = unit = 0
    for i, c in enumerate(text):
        point = ord(c)
        end = byte + len(c.encode("utf-8"))
        stop = unit + (2 if point > 0xffff else 1)
        cells.append(dict(id=i, value=c, codePoint=f"U+{point:04X}", byteStart=byte,
                          byteEnd=end, utf16Start=unit, utf16End=stop))
        slots.append({"from": i, "to": i + 1})
        byte, unit = end, stop
    return dict(protocol="beforeword/1.0", **_FLAGS, source=text, cells=cells, slots=slots)


def record_input(data: bytes | bytearray, role: str = "source") -> dict:
    """Classify and map inert input. No role, even metadata, issues a grant."""
    _require(type(role) is str and role in _ROLES)
    return dict(step="RECORD", role=role, record=_map(_snapshot(data)), **_FLAGS)


def _receipt(step: str = "HALT", text: str | None = None, accepted: bool = False) -> dict:
    return dict(step=step, accepted=accepted, **_FLAGS,
                record=None if text is None else _map(text),
                output=None if text is None else text.encode("utf-8"))


def _command(text: str, op: str, args: object) -> tuple[str, tuple[str, ...]]:
    _require(type(op) is str and op in _FIELDS)
    if args is _EMPTY:
        args = {}
    _require(type(args) is dict and len(args) == len(_FIELDS[op]))
    # Copy first. A caller may change the original dictionary after grant.
    data = args.copy()
    _require(all(type(k) is str for k in data) and data.keys() == set(_FIELDS[op]))
    fields = tuple(data[k] for k in _FIELDS[op])
    for value in fields:
        _require(type(value) is str and len(value) == 1)
        value.encode("utf-8", "strict")
    if op == "extract":
        left, right = fields
        _require(text.count(left) == text.count(right) == 1 and text.index(left) < text.index(right))
    return op, fields


def _apply(text: str, command: tuple[str, tuple[str, ...]]) -> str:
    op, args = command
    if op == "upper":
        return text.translate(_UPPER)
    if op == "reverse":
        return text[::-1]
    if op == "replace":
        return text.replace(*args)
    if op == "wrap":
        return args[0] + text + args[1]
    if op == "count":
        return str(text.count(args[0]))
    if op == "extract":
        return text[text.index(args[0]) + 1:text.index(args[1])]
    raise RuntimeError("Unexpected operation")


class ByteReading:
    """Host-owned state for one original. Never give the caller or model the reader."""

    __slots__ = ("__lock", "__state", "__source", "__grant", "__result")

    def __init__(self) -> None:
        self.__lock = Lock()
        self.__state = "new"
        self.__source = self.__grant = self.__result = None

    def __reduce_ex__(self, protocol):
        raise TypeError("Reading sessions cannot be copied or serialized")

    def __reject(self) -> dict:
        self.__state = "closed"
        self.__source = self.__grant = self.__result = None
        return _receipt()

    def halt(self, data: bytes | bytearray) -> dict:
        with self.__lock:
            try:
                _require(self.__state == "new")
                self.__source = _snapshot(data)
            except ValueError:
                return self.__reject()
            self.__state = "held"
            return _receipt("HALT", self.__source, True)

    def __authorize(self, states: tuple[str, ...], op: str, args: object) -> bool:
        with self.__lock:
            try:
                _require(self.__state in states)
                self.__grant = _command(self.__source, op, args)
            except ValueError:
                self.__reject()
                return False
            self.__result = None
            self.__state = "granted"
            return True

    def grant(self, op: str, args: object = _EMPTY) -> bool:
        """Trusted host only. Bind one operation to this session's exact original."""
        return self.__authorize(("held",), op, args)

    def renew(self, op: str, args: object = _EMPTY) -> bool:
        """New host grant on the same original. Retire any previous pending comparison."""
        return self.__authorize(("returned", "released"), op, args)

    def resume(self, data: bytes | bytearray, op: str, args: object = _EMPTY) -> dict:
        with self.__lock:
            try:
                _require(self.__state == "granted" and _snapshot(data) == self.__source)
                _require(_command(self.__source, op, args) == self.__grant)
            except ValueError:
                return self.__reject()
            self.__state = "resumed"
            return _receipt("RESUME", accepted=True)

    def take(self) -> dict:
        """Local result only. No external response is implied."""
        with self.__lock:
            if self.__state != "resumed":
                return self.__reject()
            self.__result = _apply(self.__source, self.__grant)
            self.__grant = None
            self.__state = "returned"
            return _receipt("RETURN", self.__result, True)

    def release(self, candidate: bytes | bytearray | None = None, finish_reason: str | None = None) -> dict:
        """Check a separate completion exactly once, under the same lock as every transition."""
        with self.__lock:
            try:
                _require(self.__state == "returned" and type(finish_reason) is str and finish_reason == "stop")
                _require(_snapshot(candidate, 4098) == self.__result)
            except ValueError:
                return self.__reject()
            result = self.__result
            self.__state = "released"
            self.__result = None
            return _receipt("RELEASE", result, True)
