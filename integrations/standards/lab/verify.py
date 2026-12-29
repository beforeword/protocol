"""Offline comparison of saved candidate rows. Standard library only, no project runtime."""
import argparse
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
MAX_LINE = 65536
COUNTS = dict(map=39, utf16=11, span=45, boundary=45, validate=84, identity=6)


def require(test, message):
    if not test:
        raise ValueError(message)


def unique(items):
    obj = dict(items)
    require(len(obj) == len(items), "Duplicate member")
    return obj


def integer(text):
    number = Decimal(text)
    require(number.is_finite() and not number.is_signed() and number <= 9007199254740991 and
            number == number.to_integral_value(), "Invalid output number")
    return int(number)


def load(line):
    require(0 < len(line) <= MAX_LINE and line.endswith(b"\n"), "Missing, oversized or unterminated row")
    value = json.loads(line.decode("utf-8", "strict"), object_pairs_hook=unique, parse_int=integer,
                       parse_float=integer, parse_constant=integer)
    require(type(value) is dict and set(value) == {"id", "result"}, "Invalid response envelope")
    return value


def canonical(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, allow_nan=False)


def labels():
    manifest = (HERE / "SHA256SUMS").read_text(encoding="ascii").splitlines()
    require(len(manifest) == len({line.split("  ")[-1] for line in manifest}) == 3, "Incomplete manifest")
    for line in manifest:
        digest, name = line.split("  ")
        require(name in ("inputs.jsonl", "expected.jsonl", "../draft-shebetov-beforeword-protocol-00.xml"),
                "Unexpected manifest path")
        require(sha256((HERE/name).read_bytes()).hexdigest() == digest, "Changed fixture " + name)
    data = (HERE/"expected.jsonl").read_bytes()
    expected = [load(row) for row in data.splitlines(keepends=True)]
    ids = [json.loads(line)["id"] for line in (HERE/"inputs.jsonl").read_bytes().splitlines()]
    names = [f"{k}-{n:03d}" for k,v in COUNTS.items() for n in range(1,v+1)]
    require([row["id"] for row in expected] == ids and sorted(ids) == sorted(names),
            "Unexpected fixture order or size")
    return data, expected


def verify(source, expected, quiet=False):
    passed = dict.fromkeys(COUNTS, 0)
    failed = []
    for label in expected:
        tag = label["id"]
        try:
            actual = load(source.readline(MAX_LINE+1))
        except (ValueError, InvalidOperation, RecursionError) as exc:
            raise ValueError(f"Unreadable candidate at {tag}") from exc
        if canonical(actual) != canonical(label):
            failed.append(tag)
        else:
            passed[tag.split("-")[0]] += 1
    require(not source.read(1), "Extra output after final row")
    if not quiet:
        print(" ".join(f"{k}={passed[k]}/{n}" for k,n in COUNTS.items()))
    require(not failed, f"{len(failed)} mismatches, first affected IDs {failed[:8]}")
    if not quiet:
        print(f"PASS {len(expected)}/{len(expected)} rows")


def self_test(data, expected):
    verify(BytesIO(data), expected, True)
    reordered = b"".join(json.dumps(dict(reversed(list(row.items()))), ensure_ascii=False).encode()+b"\n"
                         for row in expected)
    verify(BytesIO(reordered), expected, True)
    lines = data.splitlines(keepends=True)
    failures = [data[:-1], b"".join(lines[:-1]), data + lines[-1], lines[1]+lines[0]+b"".join(lines[2:]),
                data.replace(b'false', b'0', 1), data.replace(b'"id":', b'"id":"a","\\u0069d":', 1),
                data.replace(b'"id":0', b'"id":-0', 1), data.replace(b'"id":0', b'"id":0.5', 1),
                data.replace(b'"id":0', b'"id":NaN', 1), b"\xff" + data, b" "*MAX_LINE + data,
                data.replace(b'"recovered":""', b'"recovered":"00"', 1)]
    for i, bad in enumerate(failures):
        try:
            verify(BytesIO(bad), expected, True)
        except ValueError:
            continue
        raise ValueError(f"Accepted corrupted example {i}")
    print(f"PASS 2 equivalent outputs, {len(failures)} corrupted outputs rejected")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", nargs="?", help="path or - for stdin")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test == bool(args.candidate):
        parser.error("Choose a candidate or --self-test")
    try:
        data, expected = labels()
        if args.self_test:
            self_test(data, expected)
        elif args.candidate == "-":
            verify(sys.stdin.buffer, expected)
        else:
            with Path(args.candidate).open("rb") as stream:
                verify(stream, expected)
    except (OSError, ValueError, InvalidOperation, RecursionError) as exc:
        raise SystemExit(f"FAIL {exc}")
