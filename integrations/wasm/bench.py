"""Measure a fixed extraction with fresh sessions. Standard library + Node, optionally Wasmtime."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import platform
import sqlite3
import statistics
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "core" / "reading")]
from durable import Ledger

SOURCE = b"Archive [beforeword]  copy."
ANSWER = b"beforeword"
ARGS = {"left": "[", "right": "]"}
NODE = """
import {readFileSync} from 'node:fs';
import {run} from './bridge.mjs';
const {source, answer, args, warm, count} = JSON.parse(readFileSync(0, 'utf8'));
const row = {id:'local',steps:[['halt',source],['grant','extract',args],
     ['resume',source,'extract',args],['take'],['release',answer,'stop']]};
const bytes = readFileSync('beforeword.wasm');
const start = process.hrtime.bigint();
const wasm = new WebAssembly.Module(bytes);
const compile = Number(process.hrtime.bigint() - start);
if (WebAssembly.Module.imports(wasm).length) throw Error('Expected no imports');
const times = [];
for (let i = 0; i < 1+warm+count; i++) {
  const before = process.hrtime.bigint();
  const {results} = run(wasm,row);
  const ns = Number(process.hrtime.bigint()-before);
  if (!results[1] || !results[2][1] || results[3][2] !== answer ||
      results[4][0] !== 'RELEASE' || results[4][2] !== answer) throw Error('Incorrect output');
  if (!i || i>warm) times.push(ns);
}
console.log(JSON.stringify({node:process.version,compile,times}));
"""


def summarize(samples):
    first, *rest = samples
    ordered = sorted(rest)
    n = len(rest)
    return {"samples": n, "first_ns": first, "p50_ns": statistics.median(ordered),
            "p95_ns": ordered[math.ceil(.95*n)-1], "p99_ns": ordered[math.ceil(.99*n)-1],
            "serial_sessions_per_second": round(1e9 * n / sum(rest), 1)}


def persistent(count, checker):
    times = []
    warm = min(5, count)
    with TemporaryDirectory() as tmp:
        store = Ledger.create(Path(tmp) / "host.db", checker=checker)
        for i in range(1 + warm + count):
            start = time.perf_counter_ns()
            host = store.session(str(i), "local")
            held = host.halt(SOURCE)
            t = host.grant("extract", ARGS)
            resumed = host.resume(t, SOURCE, "extract", ARGS)
            returned = host.take(t)
            result = host.release(t, ANSWER, "stop")
            ns = time.perf_counter_ns() - start
            if (held["output"] != SOURCE or not resumed["accepted"] or returned["output"] != ANSWER
                    or result["step"] != "RELEASE" or result["output"] != ANSWER):
                raise ValueError("Unexpected receipt")
            if not i or i > warm:
                times.append(ns)
    return {"warmup": warm, **summarize(times)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, default=1000)
    parser.add_argument("--disk", type=int, default=0, help="durable sessions per variant after warmup")
    parser.add_argument("--wasmtime", action="store_true", help="include a Wasmtime cross-check at RETURN")
    args = parser.parse_args()
    if not 1 <= args.count <= 50000 or not 0 <= args.disk <= 1000 or (args.wasmtime and not args.disk):
        parser.error("count 1..50000, disk 0..1000, --wasmtime requires --disk")
    request = dict(source=SOURCE.hex(), answer=ANSWER.hex(), args=ARGS, warm=100, count=args.count)
    node = json.loads(subprocess.check_output(["node", "--input-type=module", "-e", NODE],
                                             input=json.dumps(request).encode(), cwd=HERE))
    data = dict(machine=platform.machine(), os=platform.system(), python=platform.python_version(),
                sqlite=sqlite3.sqlite_version, node=node["node"], source_bytes=len(SOURCE), answer_bytes=len(ANSWER),
                module_sha256=hashlib.sha256((HERE / "beforeword.wasm").read_bytes()).hexdigest(),
                wasm_node=dict(warmup=request["warm"], compile_ns=node["compile"], **summarize(node["times"])))
    if args.disk:
        data["durable_python"] = persistent(args.disk, None)
    if args.wasmtime:
        from importlib.metadata import version
        from durable_wasm import WasmCheck
        data["wasmtime"] = version("wasmtime")
        data["durable_python_with_wasm_check"] = persistent(args.disk, WasmCheck())
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
