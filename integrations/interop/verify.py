"""Check a candidate JSONL stream without loading a reference implementation."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BRANCHES = ("same", "changed", "grant", "quoted", "renewed", "spent")
COUNT = 1706
IDS = [f"G{i:03}/{name}" for i in range(1,251) for name in BRANCHES] + [f"C{i:03}" for i in range(1,207)]


def require(test, message):
    if not test:
        raise ValueError(message)


def unique(pairs):
    data = dict(pairs)
    require(len(data) == len(pairs), "Duplicate JSON key")
    return data


def invalid(value):
    raise ValueError("Invalid numeric value")


def encode(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True,
                      separators=(",", ":")).encode("utf-8")


def load(line):
    return json.loads(line.decode("utf-8"), object_pairs_hook=unique, parse_constant=invalid)


def manifest():
    for line in (HERE / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        digest, name = line.split("  ", 1)
        require(name in ("inputs.jsonl", "expected.jsonl"), "Unknown manifest entry")
        require(hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest, f"Changed fixture: {name}")


def verify(stream, expected):
    for index, uid in enumerate(IDS, 1):
        try:
            wire = stream.readline(1024 * 1024)
            require(wire, "Missing response")
            row = load(wire)
            require(type(row) is dict and set(row) == {"id", "results"}, "Expected id and results")
            require(row["id"] == uid and type(row["results"]) is list, "Wrong ID, order or result type")
            wanted = expected[index-1]
            require(len(row["results"]) == len(wanted), "Unexpected number of results")
            for step, (observed, key) in enumerate(zip(row["results"], wanted), 1):
                require(encode(observed) == encode(key), f"Mismatch at step {step}")
        except (TypeError, ValueError, RecursionError) as exc:
            raise ValueError(f"Line {index}, {uid}: {exc}") from exc
    require(not stream.read(1), "Unexpected data after final response")


def fixtures():
    manifest()
    inputs = (HERE / "inputs.jsonl").read_bytes()
    rows = [load(line) for line in inputs.splitlines()]
    answers = [load(line) for line in (HERE / "expected.jsonl").read_bytes().splitlines()]
    require(len(rows) == len(answers) == COUNT, "Changed row count")
    for uid, request, response in zip(IDS, rows, answers):
        require(request["id"] == response["id"] == uid, "Inconsistent IDs")
        require(len(request["steps"]) == len(response["results"]), f"Wrong number of outputs for {uid}")
    return inputs, [obj["results"] for obj in answers]


def selftest(inputs, expected):
    for cmd in ([sys.executable, "-IB", "reference.py"], ["node", "reference.mjs"]):
        data = subprocess.check_output(cmd, cwd=HERE, input=inputs, timeout=90)
        verify(io.BytesIO(data), expected)
        print(cmd[-1], "passed 1,500 study paths and 206 additional controls")
    row = load(data.splitlines()[0])
    row["results"][0][1] = 1
    first = encode(row) + b"\n"
    # In Python, True == 1. A receipt must nevertheless use a JSON boolean.
    for bad in (first + data.partition(b"\n")[2], data + b"{}\n", data.partition(b"\n")[2],
                data[:data.rfind(b"\n", 0, -1)+1], data.replace(b'{"id":', b'{"id":"x","id":', 1),
                b"\xff\n", b"{}\n"):
        try:
            verify(io.BytesIO(bad), expected)
        except ValueError:
            continue
        raise RuntimeError("Malformed control accepted")
    print("Rejected 7 malformed or incomplete controls")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", nargs="?", help="JSONL file or - for standard input")
    parser.add_argument("--self-test", action="store_true", help="Run both bundled examples")
    args = parser.parse_args()
    if args.self_test == bool(args.candidate):
        parser.error("Supply a candidate or --self-test")
    inputs, expected = fixtures()
    if args.self_test:
        selftest(inputs, expected)
    else:
        if args.candidate == "-":
            verify(sys.stdin.buffer, expected)
        else:
            with Path(args.candidate).open("rb") as stream:
                verify(stream, expected)
        print(f"PASS {COUNT}/{COUNT} rows, {sum(map(len,expected))} steps")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        raise SystemExit(str(exc)) from None
