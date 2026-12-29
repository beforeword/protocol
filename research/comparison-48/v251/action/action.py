"""beforeword · Kirill Shebetov · beforeword.xyz"""
import hashlib
import inspect
import os
import stat
from threading import Lock
from typing import NamedTuple


class Binding(NamedTuple):
    request: object
    run: object
    revoke: object


def _record(decision="HALT", invoked=False):
    return dict(status="RECORD_ONLY", authority="NONE", finalMeaningAllowed=False,
                operation="INSPECT_SNAPSHOT", decision=decision, invoked=invoked)


def _stamp(st):
    if not stat.S_ISREG(st.st_mode) or st.st_size > 1048576:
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


def bind_file(operation=None, path=None, sha256=None, callback=None, *args, **kwargs):
    """Only the trusted host constructs this binding and calls request()."""
    valid = (not args and not kwargs and type(operation) is str and operation == "INSPECT_SNAPSHOT"
             and type(path) is str and os.path.isabs(path) and "\0" not in path
             and type(sha256) is str and len(sha256) == 64
             and all(c in "0123456789abcdef" for c in sha256)
             and inspect.isfunction(callback) and not inspect.iscoroutinefunction(callback)
             and not inspect.isgeneratorfunction(callback) and not inspect.isasyncgenfunction(callback)
             and getattr(os, "O_NOFOLLOW", 0) and getattr(os, "O_NONBLOCK", 0))
    lock = Lock()
    fresh, token, pinned = True, None, None

    def revoke():
        nonlocal fresh, token
        with lock:
            fresh, token = False, None

    def request(*extra, **kw):
        nonlocal fresh, token, pinned
        with lock:
            allowed = fresh and valid and not extra and not kw
            fresh, token = False, None
            if not allowed:
                return _record()
            try:
                path.encode("utf-8")
                pinned = _stamp(os.lstat(path))
                token = object()
                return token
            except Exception:
                return _record()

    def run(*tickets, **kw):
        nonlocal fresh, token
        with lock:
            allowed = token is not None and len(tickets) == 1 and token is tickets[0] and not kw
            fresh, token = False, None
        if not allowed:
            return _record()
        try:
            data = _snapshot(path, sha256, pinned)
        except Exception:
            return _record()
        try:
            callback(data)
        except Exception:
            return _record("HALT", True)
        return _record("RETURNED", True)

    return Binding(request, run, revoke)
