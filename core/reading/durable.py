"""One-use host decisions on a single local SQLite database. Python 3.11+."""
from __future__ import annotations

import json
import os
from contextlib import closing, contextmanager
from pathlib import Path
import secrets
import sqlite3
import stat
import time

if __package__:
    from . import beforeword_reading as core
else:
    import beforeword_reading as core

SCHEMA = """
CREATE TABLE settings (
  singleton INTEGER PRIMARY KEY CHECK(singleton=1),
  identity BLOB NOT NULL CHECK(length(identity)=32),
  capacity INTEGER NOT NULL CHECK(capacity BETWEEN 1 AND 100000),
  check_name TEXT NOT NULL CHECK(length(check_name) BETWEEN 1 AND 64)
) STRICT;
CREATE TABLE sessions (
  sid BLOB PRIMARY KEY CHECK(length(sid) BETWEEN 1 AND 128),
  scope BLOB NOT NULL CHECK(length(scope) BETWEEN 1 AND 128),
  state TEXT NOT NULL CHECK(state IN ('held','granted','resumed','returned','released','closed')),
  issued INTEGER NOT NULL,
  deadline INTEGER NOT NULL CHECK(deadline>issued),
  source BLOB CHECK(length(source)<=16384),
  ticket BLOB CHECK(length(ticket)=32),
  operation TEXT CHECK(length(operation)<=7),
  operands BLOB CHECK(length(operands)<=128),
  turns INTEGER NOT NULL CHECK(turns BETWEEN 0 AND 256),
  CHECK((state='closed') = (source IS NULL)),
  CHECK((state IN ('held','closed')) = (ticket IS NULL)),
  CHECK((ticket IS NULL) = (operation IS NULL)),
  CHECK((ticket IS NULL) = (operands IS NULL))
) STRICT;
PRAGMA user_version=1;
PRAGMA application_id=1113016113;
"""
MAX_TURNS = 256
_ORDER = ("held", "granted", "resumed", "returned", "released")


class Unavailable(RuntimeError):
    """No output may be used after a storage or configuration failure."""


def _now():
    return time.time_ns() // 1_000_000


def _key(value):
    if type(value) is not str or not 1 <= len(value) <= 128:
        raise ValueError("Invalid host identifier")
    data = value.encode("utf-8")
    if len(data) > 128:
        raise ValueError("Identifier exceeds 128 bytes")
    return data


def _command(text, op, args):
    if type(op) is not str or len(op) > 7:
        raise ValueError("Unknown edit")
    if args is not core._EMPTY:
        if type(args) is not dict or len(args) > 2:
            raise ValueError("Invalid operands")
        args = args.copy()
        for k, v in args.items():
            if type(k) is not str or len(k) > 5 or type(v) is not str or len(v) != 1:
                raise ValueError("Invalid operands")
    return core._command(text, op, args)


def _encode(command):
    return json.dumps(command[1], ensure_ascii=True, separators=(",", ":")).encode("ascii")


def _restore(text, op, raw):
    fields = json.loads(raw)
    if type(fields) is not list or op not in core._FIELDS or len(fields) != len(core._FIELDS[op]):
        raise ValueError("Invalid stored operands")
    args = dict(zip(core._FIELDS[op], fields))
    command = _command(text, op, args)
    if _encode(command) != raw:
        raise ValueError("Invalid stored command")
    return command, args


@contextmanager
def _database(path, timeout):
    try:
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_mode & 0o077:
            raise Unavailable("Expected one private regular file")
        if hasattr(os, "getuid") and info.st_uid != os.getuid():
            raise Unavailable("Unexpected database owner")
        with closing(sqlite3.connect(path.as_uri() + "?mode=rw", uri=True,
                                     isolation_level=None, timeout=timeout)) as db:
            db.row_factory = sqlite3.Row
            db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 65536)
            db.execute("PRAGMA trusted_schema=OFF")
            db.execute("PRAGMA synchronous=FULL")
            db.execute("PRAGMA fullfsync=ON")
            if db.execute("PRAGMA journal_mode").fetchone()[0] != "delete":
                raise Unavailable("Expected a persistent rollback journal")
            yield db
    except (OSError, sqlite3.Error) as exc:
        raise Unavailable("Durable store unavailable") from exc


class Ledger:
    """Private host configuration. Opening an existing ledger never initializes one."""

    @classmethod
    def create(cls, path, *, capacity=10000, checker=None, timeout=2.0):
        if type(capacity) is not int or not 1 <= capacity <= 100000:
            raise ValueError("Invalid session limit")
        path = Path(path).absolute()
        name = cls._configuration(checker, timeout)
        # O_EXCL prevents a second initializer from resetting decisions.
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        os.close(fd)
        with _database(path, timeout) as db:
            db.executescript("BEGIN IMMEDIATE;\n" + SCHEMA)
            db.execute("INSERT INTO settings VALUES(1,?,?,?)", (secrets.token_bytes(32), capacity, name))
            db.commit()
        return cls(path, checker=checker, timeout=timeout)

    @staticmethod
    def _configuration(checker, timeout):
        if type(timeout) not in (int, float) or not 0 < timeout <= 30:
            raise ValueError("Invalid lock timeout")
        if checker is None:
            return "core"
        name = getattr(checker, "name", None)
        if not callable(checker) or type(name) is not str or not 1 <= len(name) <= 64 or name == "core":
            raise ValueError("Invalid trusted comparator")
        return name

    def __init__(self, path, *, checker=None, timeout=2.0):
        self._name = self._configuration(checker, timeout)
        self._path = Path(path).absolute()
        self._checker, self._timeout = checker, timeout
        with _database(self._path, self._timeout) as db:
            self._identity, self._capacity = self._settings(db)

    def _settings(self, db):
        if db.execute("PRAGMA application_id").fetchone()[0] != 1113016113 or \
                db.execute("PRAGMA user_version").fetchone()[0] != 1:
            raise Unavailable("Unsupported database")
        row = db.execute("SELECT identity,capacity,check_name FROM settings WHERE singleton=1").fetchone()
        if not row or row["check_name"] != self._name or len(row["identity"]) != 32 or not 1 <= row["capacity"] <= 100000:
            raise Unavailable("Missing ledger settings or comparator")
        return row["identity"], row["capacity"]

    @contextmanager
    def _write(self):
        with _database(self._path, self._timeout) as db:
            db.execute("BEGIN IMMEDIATE")
            if self._settings(db) != (self._identity, self._capacity):
                raise Unavailable("Ledger changed")
            yield db
            # All return values leave the caller's with-block only after this succeeds.
            db.commit()

    def session(self, sid, scope):
        return Session(self, _key(sid), _key(scope))

    def expire(self):
        """Retire expired sessions while preserving their identifier tombstones."""
        with self._write() as db:
            now = _now()
            return db.execute(_CLOSE + " WHERE state!='closed' AND (deadline<=? OR issued>?)", (now, now)).rowcount


_CLOSE = "UPDATE sessions SET state='closed',source=NULL,ticket=NULL,operation=NULL,operands=NULL"


class Session:
    """Only a trusted host may issue tickets, renew or cancel."""

    def __init__(self, ledger, sid, scope):
        self._ledger, self._sid, self._scope = ledger, sid, scope

    def _close(self, db):
        db.execute(_CLOSE + " WHERE sid=? AND scope=?", (self._sid, self._scope))

    def cancel(self):
        with self._ledger._write() as db:
            return bool(db.execute(_CLOSE + " WHERE sid=? AND scope=? AND state!='closed'",
                                   (self._sid, self._scope)).rowcount)

    def halt(self, data, *, ttl=300):
        """Reserve a fresh host ID for 1–86,400 seconds from the initial HALT."""
        with self._ledger._write() as db:
            if db.execute("SELECT 1 FROM sessions WHERE sid=?", (self._sid,)).fetchone():
                return core._receipt()
            if db.execute("SELECT count(*) FROM sessions").fetchone()[0] >= self._ledger._capacity:
                raise Unavailable("Ledger capacity reached")
            now = _now()
            try:
                if type(ttl) is not int or not 1 <= ttl <= 86400:
                    raise ValueError("Invalid TTL")
                text = core._snapshot(data)
                source = text.encode("utf-8")
            except ValueError:
                ttl, source = 1, None
            db.execute("INSERT INTO sessions(sid,scope,state,issued,deadline,source,turns) VALUES(?,?,?,?,?,?,0)",
                       (self._sid, self._scope, "held" if source is not None else "closed",
                        now, now + ttl * 1000, source))
            return core._receipt("HALT", text, True) if source is not None else core._receipt()

    def _row(self, db, ticket, *, initial=False):
        row = db.execute("SELECT * FROM sessions WHERE sid=? AND scope=?", (self._sid, self._scope)).fetchone()
        if not row or row["state"] == "closed":
            return None
        if not row["issued"] <= _now() < row["deadline"]:
            self._close(db)
            return None
        if initial:
            return row if row["state"] == "held" else None
        if type(ticket) is not bytes or len(ticket) != 32 or row["ticket"] is None or \
                not secrets.compare_digest(row["ticket"], ticket):
            return None
        return row

    def grant(self, op, args=core._EMPTY):
        return self._authorize(None, op, args, initial=True)

    def renew(self, ticket, op, args=core._EMPTY):
        return self._authorize(ticket, op, args, initial=False)

    def _authorize(self, ticket, op, args, *, initial):
        with self._ledger._write() as db:
            row = self._row(db, ticket, initial=initial)
            if not row:
                return None
            try:
                if row["turns"] >= MAX_TURNS or (not initial and row["state"] not in ("returned", "released")):
                    raise ValueError("Invalid authorization")
                command = _command(core._snapshot(row["source"]), op, args)
            except ValueError:
                self._close(db)
                return None
            fresh = secrets.token_bytes(32)
            db.execute("UPDATE sessions SET state='granted',operation=?,operands=?,ticket=?,turns=turns+1 WHERE sid=?",
                       (command[0], _encode(command), fresh, self._sid))
            return fresh

    def resume(self, ticket, data, op, args=core._EMPTY):
        return self._advance(ticket, "granted", "resumed", data, op, args)

    def take(self, ticket):
        return self._advance(ticket, "resumed", "returned")

    def release(self, ticket, candidate=None, finish_reason=None):
        return self._advance(ticket, "returned", "released", candidate, finish_reason)

    def _advance(self, ticket, expected, target, data=None, op=None, args=core._EMPTY):
        with self._ledger._write() as db:
            row = self._row(db, ticket)
            if not row:
                return core._receipt()
            # A duplicate racing behind the winner gets no output and cannot cancel the next step.
            if _ORDER.index(row["state"]) >= _ORDER.index(target):
                return core._receipt()
            try:
                if row["state"] != expected:
                    raise ValueError("Unexpected transition")
                text = core._snapshot(row["source"])
                command, operands = _restore(text, row["operation"], row["operands"])
                if target == "resumed":
                    if core._snapshot(data).encode("utf-8") != row["source"] or _command(text, op, args) != command:
                        raise ValueError("Changed proposal")
                    receipt = core._receipt("RESUME", accepted=True)
                else:
                    result = core._apply(text, command)
                    if target == "returned" and self._ledger._checker is not None:
                        actual = self._ledger._checker(row["source"], command[0], operands)
                        if type(actual) is not bytes or actual != result.encode("utf-8"):
                            raise ValueError("Local comparison failed")
                    if target == "released" and (type(op) is not str or op != "stop" or
                                                  core._snapshot(data, 4098) != result):
                        raise ValueError("Rejected candidate")
                    receipt = core._receipt("RETURN" if target == "returned" else "RELEASE", result, True)
                if not row["issued"] <= _now() < row["deadline"]:
                    raise ValueError("Expired")
            except Exception:
                # A failed comparator, malformed proposal or invalid transition spends the ticket.
                self._close(db)
                return core._receipt()
            db.execute("UPDATE sessions SET state=? WHERE sid=?", (target, self._sid))
            return receipt
