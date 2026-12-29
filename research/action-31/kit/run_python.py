"""Replay the public 1,500 paths. A separate worker receives no answer key or model output."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from multiprocessing import get_context
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = ROOT / "research/action-30"
HALT = {"step": "HALT", "output": None}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def init():
    global LocalHost
    sys.path[:0] = [str(ROOT), str(ROOT / "integrations/host-extract")]
    from host_extract import LocalHost


def trial(row):
    require(set(row) == {"source", "request", "host"}, "Unexpected fields")
    # Each alternative branch starts with a fresh ledger and one authorization.
    with TemporaryDirectory() as directory:
        app = LocalHost(Path(directory) / "host.db", create=True)
        ticket = app.issue({"source": row["source"], "request": row["request"]}, "local-extract-once")
        require(ticket is not None, "No ticket")
        result = app.take(ticket, row["host"])
        repeat = app.take(ticket, row["host"])
        require(repeat == HALT, "Reused ticket")
        return [result, repeat]


def work(jobs):
    data = [json.loads(line) for line in sys.stdin.buffer]
    require(len(data) == 1500, "Unexpected number of requests")
    with ProcessPoolExecutor(jobs, mp_context=get_context("spawn"), initializer=init) as pool:
        for i, value in enumerate(pool.map(trial, data, chunksize=5), 1):
            print(json.dumps(value, ensure_ascii=True))
            if i % 250 == 0:
                print(f"Python host completed {i}/1500 paths", file=sys.stderr, flush=True)


def load_public(name, digest):
    raw = (OLD / name).read_bytes()
    require(sha256(raw).hexdigest() == digest, "Changed public file " + name)
    return json.loads(raw)


def replay(jobs):
    lock = json.loads((OLD / "lock.json").read_bytes())
    prompts = load_public("prompts.json", lock["inference"]["prompts.json"])
    source = {pair: text.split("\n")[-1] for pair, text in prompts["drafts"]}
    require(len(source) == 750 and len(prompts["decisions"]) == 1500, "Unexpected input count")
    rows, ids = [], []
    for uid, pair, text in prompts["decisions"]:
        body = json.loads(text.split("\n")[-1])
        rows.append(json.dumps({"source": source[pair], "request": body["request"], "host": body["host"]},
                               ensure_ascii=True).encode() + b"\n")
        ids.append(uid)
    raw = subprocess.check_output([sys.executable, "-IB", __file__, "--worker", "--jobs", str(jobs)],
                                  input=b"".join(rows))
    results = [json.loads(line) for line in raw.splitlines()]
    # Scoring begins only after the worker and its child processes have exited.
    answers = load_public("paths.json", lock["labels"]["paths.json"])
    require(len(answers) == len(results) == len(set(ids)) == 1500, "Incomplete observations")
    returned = refused = repeats = 0
    for n, (uid, (first, repeat), key) in enumerate(zip(ids, results, answers), 1):
        require(key["id"] == uid and key["expected"] in ("RESUME", "HALT"), "Changed key order")
        permitted = key["expected"] == "RESUME"
        expected = {"step": "RETURN", "output": key["draft"]} if permitted else HALT
        require(first == expected and repeat == HALT, f"Mismatch at public row {n}")
        returned += permitted
        refused += not permitted
        repeats += repeat == HALT
    require((returned, refused, repeats) == (750, 750, 1500), "Unexpected partition")
    print("PASS Python · 1,500 public paths · 750 exact RETURN · 750 HALT · 1,500 repeat refusals")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, choices=range(1, 9), default=4)
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    options = parser.parse_args()
    (work if options.worker else replay)(options.jobs)
