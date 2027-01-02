"""Offline selection checks. Python 3.9+, standard library only."""
from bisect import bisect_left
from pathlib import Path
import json
import math
import re
import sys


class SelectionError(Exception):
    def __init__(self, code, offset=None):
        self.result = {"code": code, "offset": offset}


def integer(n, limit=2**53 - 1):
    if type(n) is int and 0 <= n <= limit:
        return n
    if type(n) is float and n.is_integer() and 0 <= n <= limit and math.copysign(1, n) > 0:
        return int(n)
    raise SelectionError("INVALID_RANGE")


def valid_text(s):
    if not isinstance(s, str):
        raise SelectionError("INVALID_STRING")
    try:
        s.encode("utf-16-le")
    except UnicodeEncodeError as exc:
        raise SelectionError("INVALID_UTF16", len(s[:exc.start].encode("utf-16-le")) // 2) from None
    return s


def original(q):
    if ("source" in q) == ("hex" in q):
        raise SelectionError("INVALID_INPUT")
    if "source" in q:
        return valid_text(q["source"]).encode("utf-8")
    h = q["hex"]
    if not isinstance(h, str) or not re.fullmatch("(?:[0-9a-f]{2})*", h):
        raise SelectionError("INVALID_HEX")
    return bytes.fromhex(h)


class Record:
    def __init__(self, data):
        try:
            self.source = data.decode("utf-8", errors="strict")
        except UnicodeDecodeError as exc:
            raise SelectionError("INVALID_UTF8", exc.start) from None
        self.data = data
        self.u16 = self.source.encode("utf-16-le")
        self.byte = [0]
        self.units = [0]
        for scalar in self.source:
            self.byte.append(self.byte[-1] + len(scalar.encode("utf-8")))
            self.units.append(self.units[-1] + (2 if ord(scalar) > 65535 else 1))
        self.lines = []
        start = 0
        for match in re.finditer(r"\r\n|[\r\n]", self.source):
            self.lines.append((self.units[start], self.units[match.start()]))
            start = match.end()
        self.lines.append((self.units[start], self.units[-1]))

    def boundary(self, axis, pos):
        if axis == "line":
            if type(pos) is not list or len(pos) != 2:
                raise SelectionError("INVALID_RANGE")
            start, end = self.lines[integer(pos[0], len(self.lines) - 1)]
            pos = min(start + integer(pos[1]), end)
            axis = "utf16"
        if axis == "scalar":
            return integer(pos, len(self.source))
        if axis not in ("byte", "utf16"):
            raise SelectionError("INVALID_RANGE")
        offsets = self.byte if axis == "byte" else self.units
        offset = integer(pos, offsets[-1])
        i = bisect_left(offsets, offset)
        if offsets[i] != offset:
            raise SelectionError("NOT_BOUNDARY", offset)
        return i

    def extract(self, axis, start, stop):
        a = self.boundary(axis, start)
        b = self.boundary(axis, stop)
        if a > b:
            raise SelectionError("INVALID_RANGE")
        p, q = self.byte[a], self.byte[b]
        u, v = self.units[a], self.units[b]
        exact = self.source[a:b]
        part = self.data[p:q]
        if exact.encode("utf-8") != part or self.u16[2*u:2*v].decode("utf-16-le") != exact:
            raise RuntimeError("slice mismatch")
        span = {"from": a, "to": b, "byteStart": p, "byteEnd": q, "utf16Start": u, "utf16End": v}
        return {"span": span, "exact": exact, "hex": part.hex()}


def select(q):
    try:
        if type(q) is not dict:
            raise SelectionError("INVALID_INPUT")
        record = Record(original(q))
        result = record.extract(q.get("axis"), q.get("from"), q.get("to"))
        if "repeat" in q:
            result["same"] = valid_text(q["repeat"]) == result["exact"]
        return result
    except SelectionError as failure:
        return failure.result


def parse(data):
    return json.loads(data.decode("utf-8"), parse_int=lambda x: -0.0 if x == "-0" else int(x))


def emit(value):
    sys.stdout.buffer.write(json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8", "backslashreplace") + b"\n")


def equivalent(a, b):
    if type(a) is int and type(b) is float:
        return b.is_integer() and a == b and math.copysign(1, b) > 0
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(equivalent(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(equivalent(x, y) for x, y in zip(a, b))
    return a == b


def main(args):
    if args and args[0] == "--extract" and len(args) == 4:
        try:
            part = Record(sys.stdin.buffer.read()).extract(args[1], parse(args[2].encode()), parse(args[3].encode()))
        except SelectionError as error:
            print(json.dumps(error.result), file=sys.stderr)
            return 1
        sys.stdout.buffer.write(bytes.fromhex(part["hex"]))
        return 0
    if args in (["--one"], ["--batch"]):
        request = parse(sys.stdin.buffer.read())
        if args == ["--batch"] and not isinstance(request, list):
            raise ValueError("expected array")
        emit(select(request) if args == ["--one"] else [select(q) for q in request])
        return 0
    rows = parse(Path(__file__).with_name("vectors.json").read_bytes())
    if args == ["--requests"]:
        emit([r["request"] for r in rows])
        return 0
    if args not in ([], ["--verify"], ["--emit"]):
        raise ValueError("unknown arguments")
    output = parse(sys.stdin.buffer.read()) if args == ["--verify"] else [select(r["request"]) for r in rows]
    if not isinstance(output, list) or len(rows) != len(output) or not rows:
        raise ValueError("answer count")
    for row, got in zip(rows, output):
        if not equivalent(row["expected"], got):
            raise ValueError("mismatch " + row["id"])
    emit(output if args == ["--emit"] else {"matched": len(rows), "rejections": sum("code" in x for x in output)})
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except (UnicodeError, ValueError, TypeError, OSError) as error:
        sys.exit(str(error))
