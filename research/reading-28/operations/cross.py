"""Optional direct comparison with Node on generated Unicode strings. No network."""

import json
import random
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from operations.operations import Reading

ALPHABET = 'aAbBéßΩ東[]{}!\u0000\u00a0\r\n\t\u0301. \u200b“”😀$\\/"'
NODE = """
import { Reading } from "./operations.mjs";
import { readFileSync } from "node:fs";
const inputs = JSON.parse(readFileSync(0, "utf8"));
const rows = inputs.map(([source, host, proposal, candidate]) => {
  const r = new Reading();
  const held = r.halt(source);
  const t = r.grant(host);
  return [held, r.resume(t, proposal), r.take(), r.release(t, candidate), r.release(t, candidate)];
});
process.stdout.write(JSON.stringify(rows));
"""


def inputs():
    rng = random.Random(245)
    for _ in range(1000):
        source = "".join(rng.choices(ALPHABET, k=rng.randrange(68)))
        c, d = rng.choice(ALPHABET), rng.choice(ALPHABET)
        op, args, target = rng.choice([
            ("reverse", {}, source[::-1]),
            ("replace", dict(old=c, new=d), source.replace(c, d)),
            ("count", dict(char=c), str(source.count(c))),
            ("wrap", dict(left=c, right=d), c + source + d),
        ])
        grant = json.dumps(dict(source=source, op=op, args=args))
        proposal = json.dumps(dict(op=op, source=source, args=args), ensure_ascii=False)
        answer = json.dumps(dict(content=target, finish_reason="stop"), ensure_ascii=False)
        yield [source, grant, proposal, answer]


def trial(source, host, proposal, candidate):
    r = Reading()
    held = r.halt(source)
    ticket = r.grant(host)
    return [held, r.resume(ticket, proposal), r.take(),
            r.release(ticket, candidate), r.release(ticket, candidate)]


def main():
    batch = list(inputs())
    result = json.loads(subprocess.check_output(
        ["node", "--input-type=module", "-e", NODE], cwd=HERE, input=json.dumps(batch).encode()
    ))
    if result != [trial(*row) for row in batch]:
        raise ValueError("cross-runtime receipt mismatch")
    for i, receipts in enumerate(result):
        flags = [json.loads(row)["accepted"] for row in receipts]
        if flags != [True, True, True, True, False]:
            raise ValueError(f"unexpected decision on input {i}")
    print("1,000 generated Unicode inputs, 5,000 identical JSON receipts")

    source, host, proposal, candidate = batch[0]
    r = Reading()
    r.halt(source)
    ticket = r.grant(host)
    r.resume(ticket, proposal)
    r.take()
    with ThreadPoolExecutor(8) as workers:
        replies = list(workers.map(lambda _: r.release(ticket, candidate), range(64)))
    if sum(json.loads(row)["accepted"] for row in replies) != 1:
        raise ValueError("single-use release failed")
    print("Python accepted exactly one of 64 release attempts submitted to eight threads")


if __name__ == "__main__":
    main()
