"""Kirill Shebetov · beforeword.xyz · replay a shared WASM kernel through two runtimes."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
WASM = ROOT / "wasm"
VECTORS = ROOT / "interop"
DIGEST = "cbee3a8492f9ff14d5589c6f39bc6b0a7ec562c5504f0767c251f69d222e9d2f"
FIELDS = {"left": "[", "right": "]"}


def generated():
    """Expected UTF-8 is computed directly from the original selection in Python."""
    terms = ("", " ", "beforeword", "BEFOREWORD", "HALT", "RESUME", "EXTRACT", "Core",
             "I agree", "я согласен", "точность", "байт", "проверка", "доказательство",
             "zе7", "ze7", "e\u0301", "é", "\x00", "\ufeff", "🪶", "🧑🏾‍🔬",
             "مرحبا", "日本語", "АAα")
    gaps = ("", "\u00a0", "\t", "\r\n")
    denied = ["HALT", False, None]
    for i, term in enumerate(terms):
        for j, gap in enumerate(gaps):
            literal = term if not gap else term + gap + "zе7"
            source = f"Note [{literal}] край."
            raw = source.encode().hex()
            for tag in ("exact", "outside", "command"):
                live = ("n" + source[1:]).encode().hex() if tag == "outside" else raw
                resume = (["resume", live, "reverse", {}] if tag == "command"
                          else ["resume", live, "extract", FIELDS])
                key = f"literal212/{i}/{j}/{tag}"
                steps = [["halt", raw], ["grant", "extract", FIELDS], resume, ["take"], ["take"]]
                valid = tag == "exact"
                expected = [["HALT", True, raw], True,
                            ["RESUME", True, None] if valid else denied,
                            ["RETURN", True, literal.encode().hex()] if valid else denied, denied]
                yield {"id": key, "steps": steps}, {"id": key, "results": expected}


def comparable(value):
    # Python equality alone would accept a boolean in place of an integer.
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"))


def replay(requests, labels, node):
    data = ("\n".join(map(comparable, requests)) + "\n").encode()
    for name, command in (
        ("Node", [node, str(WASM / "run.mjs")]),
        ("Python", [sys.executable, "-IB", str(WASM / "run_python.py"), "--stdio"]),
    ):
        result = subprocess.run(command, input=data, capture_output=True, check=True, timeout=120)
        outputs = result.stdout.splitlines()
        if len(outputs) != len(labels):
            raise ValueError(f"{name} returned {len(outputs)} of {len(labels)} traces")
        for line, label in zip(outputs, labels, strict=True):
            if comparable(json.loads(line)) != comparable(label):
                raise ValueError(f"{name} mismatch in {label['id']}")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--node", default="node")
    cli.add_argument("--synthetic-only", action="store_true", help="Skip the earlier interop suite")
    args = cli.parse_args()
    if hashlib.sha256((WASM / "beforeword.wasm").read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected module")
    requests, labels = map(list, zip(*generated()))
    if len(requests) != 300 or sum(len(r["steps"]) for r in requests) != 1500:
        raise ValueError("Unexpected synthetic coverage")
    if not args.synthetic_only:
        for items, name in ((requests, "inputs"), (labels, "expected")):
            items.extend(map(json.loads, (VECTORS / (name + ".jsonl")).read_bytes().splitlines()))
        if len(requests) != 2006 or sum(len(r["steps"]) for r in requests) != 9568:
            raise ValueError("Unexpected interop coverage")
    if len(requests) != len(labels) or len({r["id"] for r in requests}) != len(requests):
        raise ValueError("Duplicate or missing rows")
    replay(requests, labels, args.node)
    print(f"PASS · WASM · Node + Python · {len(requests)} traces · "
          f"{sum(len(r['steps']) for r in requests)} steps per runtime")


if __name__ == "__main__":
    main()
