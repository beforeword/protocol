"""Run the published JSONL observations through a freshly opened ledger each step."""
import argparse
from itertools import zip_longest
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from durable import Ledger
from beforeword_reading import record_input


def replay(path, checker, row):
    if type(row["steps"]) is not list or not 1 <= len(row["steps"]) <= 64:
        raise ValueError("Invalid step count")
    outputs = []
    ticket = None
    for method, *args in row["steps"]:
        reader = Ledger(path, checker=checker).session(row["id"], "interop")
        if method in ("record", "halt", "resume", "release") and args and type(args[0]) is str:
            data = args[0]
            args[0] = (bytes.fromhex(data) if len(data) <= 32784 and len(data) % 2 == 0 and
                       re.fullmatch("[0-9a-f]*", data) else None)
        if method == "record":
            outputs.append(record_input(*args))
            continue
        if method in ("grant", "renew"):
            ticket = reader.grant(*args) if method == "grant" else reader.renew(ticket, *args)
            outputs.append(ticket is not None)
            continue
        if method == "halt":
            value = reader.halt(*args)
        elif method in ("resume", "take", "release"):
            value = getattr(reader, method)(ticket, *args)
        else:
            raise ValueError("Unknown step")
        plain = value["output"]
        outputs.append([value["step"], value["accepted"], plain.hex() if plain is not None else None])
    return {"id": row["id"], "results": outputs}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wasm", action="store_true", help="also check each local return with Wasmtime")
    parser.add_argument("--stdio", action="store_true", help="read stdin, write stdout, no labels")
    args = parser.parse_args()
    checker = None
    if args.wasm:
        sys.path.insert(0, str(ROOT / "integrations/wasm"))
        from durable_wasm import WasmCheck
        checker = WasmCheck()
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "ledger.db"
        Ledger.create(path, checker=checker)
        if args.stdio:
            while line := sys.stdin.buffer.readline(262146):
                if len(line.removesuffix(b"\n")) > 262144:
                    raise ValueError("Oversized input row")
                print(json.dumps(replay(path, checker, json.loads(line.decode("utf-8"))), ensure_ascii=True))
            return
        io = ROOT / "integrations/interop"
        count = steps = returns = 0
        with (io / "inputs.jsonl").open("rb") as inputs, (io / "expected.jsonl").open("rb") as labels:
            for line, label in zip_longest(inputs, labels, fillvalue=b""):
                row = json.loads(line)
                observed = replay(path, checker, row)
                if json.dumps(observed, sort_keys=True) != json.dumps(json.loads(label), sort_keys=True):
                    raise ValueError("Mismatch in " + row["id"])
                count += 1
                steps += len(row["steps"])
                returns += sum(type(r) is list and r[0] == "RETURN" for r in observed["results"])
        if (count, steps) != (1706, 8068):
            raise ValueError("Incomplete replay")
        print(f"PASS {count} rows, {steps} steps, {returns} local returns, wasm={args.wasm}")


if __name__ == "__main__":
    main()
