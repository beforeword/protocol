#!/usr/bin/env python3
"""Independent UTF-8/UTF-16 reference for beforeword/1.0. Python standard library only."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def encode_json(value: object) -> bytes:
    """Same wire image as JSON.stringify for this schema of scalar strings, ints and bools."""
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode("utf-8")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def checked(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def maps(data: bytes) -> tuple[dict, dict]:
    # CPython's strict codec rejects overlongs, surrogates and values beyond U+10FFFF.
    # The 'utf-8' codec keeps a leading U+FEFF. Do not use 'utf-8-sig'.
    source = data.decode("utf-8", "strict")
    text16 = source.encode("utf-16-le", "strict")
    header = dict(protocol="beforeword/1.0", status="RECORD_ONLY", authority="NONE",
                  finalMeaningAllowed=False, encoding="UTF-8")
    cells, spans, slots = [], [], []
    b = u = 0
    for i, scalar in enumerate(source):
        encoded = scalar.encode("utf-8")
        utf16 = scalar.encode("utf-16-le")
        end, last = b + len(encoded), u + len(utf16) // 2
        checked(data[b:end] == encoded and text16[2*u:2*last] == utf16, "codec mismatch")
        bounds = dict(byteStart=b, byteEnd=end, utf16Start=u, utf16End=last)
        cells.append(dict(id=i, value=scalar, codePoint=f"U+{ord(scalar):04X}", **bounds))
        spans.append(dict(id=i, **bounds))
        slots.append({"from": i, "to": i + 1})
        b, u = end, last
    checked(b == len(data) and 2*u == len(text16), "coverage mismatch")
    # Independent objects, so changes to either reference cannot alter the other.
    return (dict(**header, source=source, cells=cells, slots=slots),
            dict(**header, cells=spans, slots=[s.copy() for s in slots]))


def fingerprints(data: bytes) -> dict:
    record, structure = maps(data)
    return dict(inputSHA256=digest(data), mapSHA256=digest(encode_json(record)),
                structureSHA256=digest(encode_json(structure)), bytes=len(data),
                utf16=len(record["source"].encode("utf-16-le")) // 2, cells=len(record["cells"]))


def process(cases: list) -> list[dict]:
    checked(isinstance(cases, list), "expected an array of cases")
    output = []
    for i, row in enumerate(cases):
        checked(isinstance(row, dict) and isinstance(row.get("text"), str),
                f"case {i} requires a text string")
        try:
            data = row["text"].encode("utf-8", "strict")
        except UnicodeEncodeError as err:
            raise ValueError(f"case {i} has an unpaired surrogate at string index {err.start}") from None
        widths = "".join(str(len(ch.encode("utf-8"))) for ch in row["text"])
        compact = dict(protocol="beforeword/1.0", status="RECORD_ONLY", authority="NONE",
                       finalMeaningAllowed=False, encoding="UTF-8", widths=widths)
        output.append(dict(i=i, **fingerprints(data), compactSHA256=digest(encode_json(compact))))
    return output


def self_test() -> None:
    full, short = maps("Я🍏\r\n".encode())
    expected = [
        (0, "Я", "U+042F", 0, 2, 0, 1),
        (1, "🍏", "U+1F34F", 2, 6, 1, 3),
        (2, "\r", "U+000D", 6, 7, 3, 4),
        (3, "\n", "U+000A", 7, 8, 4, 5),
    ]
    checked([tuple(c.values()) for c in full["cells"]] == expected, "hand-checked full spans")
    checked([tuple(c.values()) for c in short["cells"]] == [(c[0], *c[3:]) for c in expected],
            "hand-checked structure spans")
    checked(full["slots"] == short["slots"] == [{"from": i, "to": i+1} for i in range(4)],
            "slot mismatch")
    for invalid in ("\ud800", "\udfff", "x\udc00", "😀\udab8"):
        try:
            process([{"text": invalid}])
        except ValueError:
            continue
        raise ValueError("accepted a lone surrogate")
    vectors = json.loads(Path(__file__).with_name("vectors.json").read_bytes())
    checked(len(set(v["hex"] for v in vectors)) == len(vectors), "duplicate input")
    accepted = rejected = 0
    for v in vectors:
        raw = bytes.fromhex(v["hex"])
        try:
            facts = fingerprints(raw)
        except UnicodeDecodeError as err:
            checked(v["valid"] is False and err.start == v["errorStart"], v["name"])
            rejected += 1
        else:
            checked(v["valid"] is True and all(v[k] == value for k, value in facts.items()), v["name"])
            accepted += 1
    checked(accepted > 0 and rejected > 0, "missing class of vector")
    print(json.dumps(dict(valid=accepted, invalid=rejected, unpairedSurrogates=4, passed=True)))


def main() -> None:
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--self-test", action="store_true")
    args.add_argument("cases", nargs="?", type=Path)
    args.add_argument("hashes", nargs="?", type=Path)
    opts = args.parse_args()
    if opts.self_test:
        if opts.cases or opts.hashes:
            args.error("use --self-test without paths")
        self_test()
        return
    if not opts.cases or not opts.hashes:
        args.error("expected a path to cases and a path for hashes")
    if opts.cases.resolve() == opts.hashes.resolve() or (opts.hashes.exists() and opts.cases.samefile(opts.hashes)):
        args.error("the two paths must refer to different files")
    raw = opts.cases.read_bytes()
    rows = process(json.loads(raw.decode("utf-8", "strict")))
    payload = encode_json(rows)
    opts.hashes.write_bytes(payload)
    print(json.dumps(dict(cases=len(rows), casesSHA256=digest(raw), hashesSHA256=digest(payload),
                          bytes=sum(r["bytes"] for r in rows), cells=sum(r["cells"] for r in rows))))


if __name__ == "__main__":
    main()
