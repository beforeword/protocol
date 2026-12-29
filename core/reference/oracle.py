#!/usr/bin/env python3
"""Independent reference for the twelve Wave 65 projections. Python 3.12, stdlib only."""
import argparse
import hashlib
import json
from pathlib import Path
from typing import NamedTuple


class Change(NamedTuple):
    start: int
    end: int
    kind: str
    content: str


def encode(value) -> bytes:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def units(text: str) -> int:
    return len(text.encode("utf-16-le")) // 2


def bounds(text: str, start: int, end: int) -> dict:
    # Independent prefix encodings in the original and the fully rendered text.
    left, right = text[:start], text[:end]
    return {"from": start, "to": end,
            "byteStart": len(left.encode("utf-8")), "byteEnd": len(right.encode("utf-8")),
            "utf16Start": units(left), "utf16End": units(right)}


def project(source: str, changes: tuple[Change, ...]) -> dict:
    pieces = []
    cursor = 0
    for change in sorted(changes, key=lambda c: (c.start, c.end)):
        a, b = change.start, change.end
        if not cursor <= a <= b <= len(source):
            raise ValueError("overlapping or out-of-range changes")
        if cursor < a:
            pieces.append(Change(cursor, a, "keep", source[cursor:a]))
        pieces.append(change)
        cursor = b
    if cursor < len(source):
        pieces.append(Change(cursor, len(source), "keep", source[cursor:]))
    view = "".join(piece.content for piece in pieces)
    spans = []
    pos = 0
    for a, b, kind, content in pieces:
        end = pos + len(content)
        spans.append({"kind": kind, "source": bounds(source, a, b), "view": bounds(view, pos, end)})
        pos = end
    return {"text": view, "spans": spans}


def timeline(source: str) -> list[dict]:
    n = len(source)
    if n < 4:
        raise ValueError("expected at least four Unicode scalar values")
    m = n // 2
    hide = Change(0, 1, "hide", "")
    slot = Change(m, m + 1, "slot", "[ ___ ]")
    replace = Change(n - 1, n, "replace", "Я🌊e\u0301")
    first = Change(0, 0, "insert", "A\r\n")
    last = Change(n, n, "insert", "🌘")
    # Spell out the expected sets, independently of any history/undo implementation.
    ordered = (hide, slot, replace, first, last)
    states = [ordered[:i] for i in range(6)]
    visible = ordered[1:]
    states.extend((visible, ordered, visible, (), visible, ()))
    return [project(source, changes) for changes in states]


def process(cases: list) -> list[dict]:
    if not isinstance(cases, list):
        raise ValueError("expected an array")
    output = []
    for i, row in enumerate(cases):
        if not isinstance(row, dict) or not isinstance(row.get("text"), str):
            raise ValueError(f"case {i} requires a text string")
        source = row["text"]
        try:
            raw = source.encode("utf-8", "strict")
        except UnicodeEncodeError as exc:
            raise ValueError(f"case {i}, unpaired surrogate at index {exc.start}") from None
        if len(source) < 4:
            raise ValueError(f"case {i} needs at least four Unicode scalar values")
        output.append(dict(i=i, inputSHA256=sha(raw), timelineSHA256=sha(encode(timeline(source))),
                           bytes=len(raw), utf16=units(source), cells=len(source)))
    return output


def check(condition: bool, name: str) -> None:
    if not condition:
        raise AssertionError(name)


def self_test() -> None:
    s = "А🍏e\u0301"
    t = timeline(s)
    tail = "🍏[ ___ ]Я🌊e\u0301"
    prefix = "A\r\n"
    hidden, visible = prefix + tail + "🌘", prefix + "А" + tail + "🌘"
    check([v["text"] for v in t] ==
          [s, "🍏e\u0301", "🍏[ ___ ]\u0301", tail, prefix + tail, hidden, visible,
           hidden, visible, s, visible, s], "twelve views")
    check(t[0] == t[9] == t[11] and t[5] == t[7] and t[6] == t[8] == t[10], "history")
    check([(span["kind"], tuple(span["source"].values()), tuple(span["view"].values()))
           for span in t[5]["spans"]] == [
        ("insert",  (0, 0, 0, 0, 0, 0), (0, 3, 0, 3, 0, 3)),
        ("hide",    (0, 1, 0, 2, 0, 1), (3, 3, 3, 3, 3, 3)),
        ("keep",    (1, 2, 2, 6, 1, 3), (3, 4, 3, 7, 3, 5)),
        ("slot",    (2, 3, 6, 7, 3, 4), (4, 11, 7, 14, 5, 12)),
        ("replace", (3, 4, 7, 9, 4, 5), (11, 15, 14, 23, 12, 17)),
        ("insert",  (4, 4, 9, 9, 5, 5), (15, 16, 23, 27, 17, 19)),
    ], "hand-checked coordinates")
    check(t[6]["spans"][1]["kind"] == "keep" and
          tuple(t[6]["spans"][1]["source"].values()) == (0, 2, 0, 6, 0, 3), "merged keep")
    check(project("abcd", (Change(1, 2, "hide", ""), Change(2, 3, "replace", "X"),
                           Change(2, 2, "insert", "Y")))["text"] == "aYXd", "common boundary")
    other = "\ufeff\0\r\n😀\u2028\u2029"
    check(timeline(other)[5]["text"] == "A\r\n\0\r[ ___ ]😀\u2028Я🌊e\u0301🌘", "odd length")
    check(encode(["\0\r\n\t\u2028\u2029"]) == b'["\\u0000\\r\\n\\t\xe2\x80\xa8\xe2\x80\xa9"]',
          "serialization")
    result = process([dict(text=s, locale="ru"), dict(text=s, locale="en")])
    check(tuple(result[0].values())[3:] == (9, 5, 4) and
          result[0] == dict(result[1], i=0), "counts and locale independence")
    for bad in (None, [0], [{}], [{"text": 3}], [{"text": "a🌊b"}], [{"text": "abc\ud800"}]):
        try:
            process(bad)
        except ValueError:
            continue
        raise AssertionError("malformed case accepted")
    print(json.dumps(dict(passed=True, example=result[0])))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("cases", nargs="?", type=Path)
    parser.add_argument("output", nargs="?", type=Path)
    args = parser.parse_args()
    if args.self_test:
        if args.cases or args.output:
            parser.error("use --self-test without paths")
        self_test()
        return
    if not args.cases or not args.output:
        parser.error("expected cases.json and oracle.json")
    if args.cases.resolve() == args.output.resolve() or (
            args.output.exists() and args.cases.samefile(args.output)):
        parser.error("input and output must be different files")
    raw = args.cases.read_bytes()
    try:
        rows = process(json.loads(raw.decode("utf-8", "strict")))
    except ValueError as exc:
        parser.error(str(exc))
    payload = encode(rows)
    args.output.write_bytes(payload)
    print(json.dumps(dict(cases=len(rows), steps=len(rows)*12, casesSHA256=sha(raw),
                          hashesSHA256=sha(payload), bytes=sum(r["bytes"] for r in rows),
                          cells=sum(r["cells"] for r in rows))))


if __name__ == "__main__":
    main()
