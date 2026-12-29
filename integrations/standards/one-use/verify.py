"""Kirill Shebetov · beforeword.xyz · offline result comparator, Python 3.11+."""
import json
from pathlib import Path
import sys


def unique(items):
    result = dict(items)
    if len(result) != len(items):
        raise ValueError("Duplicate member")
    return result


def reject(_):
    raise ValueError("Unexpected number")


def parse(data):
    lines = data.decode("utf-8").split("\n")
    if lines[-1] == "":
        lines.pop()
    return [json.loads(line, object_pairs_hook=unique, parse_constant=reject,
                       parse_int=reject, parse_float=reject) for line in lines]


def verify(data):
    rows = parse(data)
    expected = parse(Path(__file__).with_name("expected.jsonl").read_bytes())
    if len(rows) != 28 or len(expected) != len(rows):
        raise ValueError("Expected exactly 28 traces")
    for i, (received, target) in enumerate(zip(rows, expected), 1):
        if received != target:
            raise ValueError(f"Mismatch in row {i} ({target['id']})")
    if sum(len(row["result"]) for row in rows) != 162:
        raise ValueError("Expected exactly 162 steps")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 -IB verify.py candidate.jsonl or - for stdin")
    try:
        data = sys.stdin.buffer.read() if sys.argv[1] == "-" else Path(sys.argv[1]).read_bytes()
        verify(data)
    except (ValueError, OSError) as exc:
        raise SystemExit(str(exc)) from None
    print("PASS 28 traces, 162 steps")
