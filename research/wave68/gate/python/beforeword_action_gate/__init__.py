"""beforeword · Kirill Shebetov · beforeword.xyz"""
import hashlib
import inspect
import os
import stat
from threading import Lock
from typing import Callable, NamedTuple
from types import FunctionType

__all__ = ["Binding", "bind_file", "bind_reply"]
_LIMIT = 1048576


class Binding(NamedTuple):
    """Keep all three functions in the trusted controller."""
    request: Callable[[], object]
    run: Callable[..., dict]
    revoke: Callable[[], None]


def _stamp(st):
    if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1 or not 0 <= st.st_size <= _LIMIT:
        raise ValueError
    return st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns


def _snapshot(path, expected, pinned):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        st = os.fstat(fd)
        if _stamp(st) != pinned:
            raise ValueError
        parts, left = [], st.st_size
        while left:
            piece = os.read(fd, left)
            if not piece:
                raise ValueError
            parts.append(piece)
            left -= len(piece)
        data = b"".join(parts)
        if (os.read(fd, 1) or hashlib.sha256(data).hexdigest() != expected
                or _stamp(os.fstat(fd)) != pinned or _stamp(os.lstat(path)) != pinned):
            raise ValueError
        return data
    finally:
        os.close(fd)


def _callback(fn):
    return (type(fn) is FunctionType and not inspect.iscoroutinefunction(fn)
            and not inspect.isgeneratorfunction(fn) and not inspect.isasyncgenfunction(fn))


def _bind(operation, valid, prepare, verify, deliver):
    pid, lock = os.getpid(), Lock()
    fresh, token, pinned = True, None, None

    def receipt(decision="HALT", invoked=False):
        return dict(status="RECORD_ONLY", authority="NONE", finalMeaningAllowed=False,
                    operation=operation, decision=decision, invoked=invoked)

    def revoke():
        nonlocal fresh, token, pinned
        if os.getpid() == pid:
            with lock:
                fresh, token, pinned = False, None, None

    def request(*extra, **kw):
        nonlocal fresh, token, pinned
        if os.getpid() != pid:
            return receipt()
        with lock:
            allowed = fresh and valid and not extra and not kw
            fresh, token, pinned = False, None, None
            if not allowed:
                return receipt()
            try:
                pinned = prepare()
                token = object()
                return token
            except Exception:
                return receipt()

    def run(*args, **kw):
        nonlocal fresh, token, pinned
        if os.getpid() != pid:
            return receipt()
        with lock:
            allowed = token is not None and args and token is args[0] and not kw
            state = pinned
            fresh, token, pinned = False, None, None
        if not allowed:
            return receipt()
        try:
            data = verify(state, args[1:])
        except Exception:
            return receipt()
        try:
            deliver(data)
        except Exception:
            return receipt("HALT", True)
        return receipt("RETURNED", True)

    return Binding(request, run, revoke)


def bind_file(operation=None, path=None, sha256=None, callback=None, *args, **kwargs) -> Binding:
    """Inspect the same regular-file snapshot that was checked against a trusted pin."""
    valid = (not args and not kwargs and type(operation) is str and operation == "INSPECT_SNAPSHOT"
             and type(path) is str and os.path.isabs(path) and "\0" not in path
             and type(sha256) is str and len(sha256) == 64
             and all(c in "0123456789abcdef" for c in sha256) and _callback(callback)
             and getattr(os, "O_NOFOLLOW", 0) and getattr(os, "O_NONBLOCK", 0))

    def prepare():
        path.encode("utf-8")
        return _stamp(os.lstat(path))

    def verify(identity, extra):
        if extra:
            raise ValueError
        return _snapshot(path, sha256, identity)

    return _bind("INSPECT_SNAPSHOT", valid, prepare, verify, callback)


def bind_reply(operation=None, expected=None, callback=None, *args, **kwargs) -> Binding:
    """Hold an entire completion. Deliver the received bytes only on an exact match."""
    valid = (not args and not kwargs and type(operation) is str and operation == "RELEASE_EXACT"
             and type(expected) is bytes and len(expected) <= _LIMIT and _callback(callback))

    def verify(reference, extra):
        if len(extra) != 1 or type(extra[0]) is not dict or len(extra[0]) != 3:
            raise ValueError
        row = extra[0].copy()
        if (len(row) != 3 or any(type(k) is not str for k in row)
                or type(row["status"]) is not str or row["status"] != "ok"
                or type(row["finish_reason"]) is not str or row["finish_reason"] != "stop"
                or type(row["answer"]) is not bytes or row["answer"] != reference):
            raise ValueError
        return row["answer"]

    return _bind("RELEASE_EXACT", valid, lambda: expected, verify, callback)
