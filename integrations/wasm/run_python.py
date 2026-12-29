"""Wasmtime 51.0.0 · Python 3.11+. Replay trusted interoperability vectors.
Default: compare all rows with ../interop/expected.jsonl. With --stdio the
caller supplies lines of input and receives results, without reading labels.
"""
from pathlib import Path
from itertools import zip_longest
import argparse
import json
import re
import sys
import wasmtime

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "interop"
METHOD = ("", "halt", "grant", "resume", "take", "release", "renew", "record")
ROLES = ("", "source", "quote", "request", "metadata")
OPS = ("", "upper", "reverse", "replace", "count", "wrap", "extract")
FIELDS = ((), (), (), ("old", "new"), ("char",), ("left", "right"), ("left", "right"))
FLAGS = dict(status="RECORD_ONLY", encoding="UTF-8", authority="NONE", finalMeaningAllowed=False)
CAP = 16392
MAX_LINE = 262144
LIMITS = (None, (2, 2), (2, 3), (3, 4), (1, 1), (1, 3), (2, 3), (3, 3))


def params(name, values=None):
    invalid = (0, -1, -1)
    if name not in OPS[1:] or type(values) is not dict:
        return invalid
    op = OPS.index(name)
    if values.keys() != set(FIELDS[op]):
        return invalid
    points = [-1, -1]
    for i, key in enumerate(FIELDS[op]):
        value = values[key]
        if type(value) is not str or len(value) != 1:
            return invalid
        points[i] = ord(value)
    return (op, *points)


def mapped(api, store, role, data):
    cells = []
    for index in range(api["cells"](store)):
        cp, start, end, first, last = (api["cell"](store, index, j) for j in range(5))
        cells.append(dict(id=index, codePoint=f"U+{cp:04X}", value=chr(cp), byteStart=start,
                          byteEnd=end, utf16Start=first, utf16End=last))
    slots = [{"from": i, "to": i+1} for i in range(len(cells))]
    record = dict(protocol="beforeword/1.0", source=data.decode("utf-8"), cells=cells, slots=slots, **FLAGS)
    return dict(step="RECORD", role=role, record=record, **FLAGS)


def run(engine, module, request):
    if (type(request) is not dict or type(request.get("id")) is not str or
            type(request.get("steps")) is not list or not 1 <= len(request["steps"]) <= 64):
        raise ValueError("Expected a string ID and 1 to 64 steps")
    if module.imports:
        raise ValueError("Unexpected WebAssembly imports")
    with wasmtime.Store(engine) as store:
        store.set_limits(memory_size=196608, instances=1, memories=1)
        api = wasmtime.Instance(store, module, []).exports(store)
        offset = api["io"](store)
        memory = api["memory"]
        results = []
        for step in request["steps"]:
            if type(step) is not list or not step or step[0] not in METHOD[1:]:
                raise ValueError("Invalid step")
            kind = METHOD.index(step[0])
            if not LIMITS[kind][0] <= len(step) <= LIMITS[kind][1]:
                raise ValueError("Malformed arguments")
            name, *args = step
            n, op, a, b = 0, 0, -1, -1
            if name in ("record", "halt", "resume", "release"):
                value = args.pop(0) if args else None
                n = -1
                if (type(value) is str and len(value) <= 2 * CAP and len(value) % 2 == 0
                        and re.fullmatch("[0-9a-f]*", value)):
                    data = bytes.fromhex(value)
                    n = len(data)
                    if n:
                        memory.write(store, data, offset)
            if name in ("grant", "renew", "resume"):
                op, a, b = params(args[0] if args else None, args[1] if len(args)>1 else {})
            elif name == "release":
                op = int(args == ["stop"])
            elif name == "record":
                role = args[0] if args else ""
                op = ROLES.index(role) if role in ROLES else 0
            code = api["step"](store, kind, n, op, a, b)
            if code not in (0, kind):
                raise ValueError("Unexpected return code")
            size = api["size"](store)
            if size < -1 or size > CAP:
                raise ValueError("Output exceeds buffer")
            result = bytes(memory.read(store, offset, offset+size)) if size >= 0 else None
            if name in ("grant", "renew"):
                results.append(bool(code))
            elif name == "record":
                if not code:
                    raise ValueError("Invalid record request")
                results.append(mapped(api, store, role, result))
            else:
                label = {3:"RESUME", 4:"RETURN", 5:"RELEASE"}.get(code, "HALT")
                results.append([label, bool(code), None if result is None else result.hex()])
        return {"id": request["id"], "results": results}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stdio", action="store_true")
    args = parser.parse_args()
    engine = wasmtime.Engine()
    module = wasmtime.Module.from_file(engine, HERE / "beforeword.wasm")
    if module.imports:
        raise ValueError("Expected zero imports")
    if args.stdio:
        while line := sys.stdin.buffer.readline(MAX_LINE + 2):
            if len(line.removesuffix(b"\n")) > MAX_LINE:
                raise ValueError("Oversized input row")
            row = run(engine, module, json.loads(line.decode("utf-8", "strict")))
            print(json.dumps(row, ensure_ascii=True, separators=(",", ":")))
        return
    rows = steps = 0
    with (DATA / "inputs.jsonl").open("rb") as inputs, (DATA / "expected.jsonl").open("rb") as labels:
        for line, target in zip_longest(inputs, labels):
            if not line or not target:
                raise ValueError("Unpaired row")
            item = json.loads(line)
            observed = run(engine, module, item)
            if json.dumps(observed, sort_keys=True) != json.dumps(json.loads(target), sort_keys=True):
                raise ValueError("Mismatch on "+item["id"])
            rows += 1
            steps += len(item["steps"])
    if (rows, steps) != (1706,8068):
        raise ValueError("Unexpected coverage")
    print(f"PASS Python · Wasmtime · {rows} rows · {steps} steps · 0 imports")


if __name__ == "__main__":
    main()
