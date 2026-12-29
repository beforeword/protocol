"""Measure local CPU paths independently. No model calls, network or disk in the timed loops."""
from __future__ import annotations

import json
from math import ceil
from pathlib import Path
import platform
import statistics
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from beforeword_reading import ByteReading

SOURCE = "Archive [beforeword]  copy."
CANDIDATE = "beforeword"
N = 1000
WARM = 100
NODE = """
import { ByteReading } from "./index.mjs";
import {readFileSync} from "node:fs";
const {source, candidate, count, warm} = JSON.parse(readFileSync(0, "utf8"));
const s = new TextEncoder().encode(source), a = new TextEncoder().encode(candidate);
const op = "extract", bounds = {left: "[", right: "]"};
const trial = external => {
  const times = [];
  for (let i = 0; i < 1 + warm + count; ++i) {
    const start = process.hrtime.bigint();
    const r = new ByteReading();
    r.halt(s); r.grant(op, bounds); r.resume(s, op, bounds);
    const local = r.take();
    const result = external ? r.release(a, "stop") : local;
    const duration = Number(process.hrtime.bigint() - start);
    if (result.step !== (external ? "RELEASE" : "RETURN") || !result.accepted ||
        result.record.source !== candidate) throw Error("Bad result");
    if (i === 0 || i > warm) times.push(duration);
  }
  return times;
};
console.log(JSON.stringify({runtime:process.version, local:trial(false), checked:trial(true)}));
"""


def measure(external):
    source, answer = SOURCE.encode(), CANDIDATE.encode()
    bounds = {"left": "[", "right": "]"}
    times = []
    for i in range(1 + WARM + N):
        start = time.perf_counter_ns()
        r = ByteReading()
        r.halt(source)
        r.grant("extract", bounds)
        r.resume(source, "extract", bounds)
        local = r.take()
        result = r.release(answer, "stop") if external else local
        duration = time.perf_counter_ns() - start
        if not result["accepted"] or result["step"] != ("RELEASE" if external else "RETURN") or result["output"] != answer:
            raise RuntimeError("Bad result")
        if i == 0 or i > WARM:
            times.append(duration)
    return times


def times(sample):
    first, *rest = sample
    assert len(rest) == N
    return dict(first=first, median=statistics.median(rest), p95=sorted(rest)[ceil(.95 * N)-1])


if __name__ == "__main__":
    request = dict(source=SOURCE, candidate=CANDIDATE, count=N, warm=WARM)
    js = json.loads(subprocess.check_output(["node", "--input-type=module", "-e", NODE],
                                              cwd=HERE, input=json.dumps(request).encode()))
    print(json.dumps(dict(unit="nanoseconds", **request, machine=platform.machine(), os=platform.system(),
                          node=dict(runtime=js["runtime"], local=times(js["local"]), checked=times(js["checked"])),
                          python=dict(runtime=platform.python_version(), local=times(measure(False)),
                                      checked=times(measure(True)))), indent=2))
