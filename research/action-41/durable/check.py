"""Kirill Shebetov · beforeword.xyz · compare saved host results or recreate the SQLite run."""
import argparse
import concurrent.futures
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "paths"))
import paired

def load(path):
    return json.loads(path.read_bytes())

def exercise(which, sqlite):
    first = which == "first"
    folder = root if first else root / "follow"
    suffix = "actions" if first else "paths"
    prefix = "paths_" if first else "freshpaths_"
    ref = load(folder / "durable/replay.json")
    summary = load(folder / ("summary.json" if first else "summary-extra.json"))
    models = summary["results"]
    record = load(folder / "responses.json")
    seed = (folder / ("public/seed" if first else "public/draw.txt")).read_text()
    generator = paired.generate(seed + ("pairs" if first else "newpairs"))
    pairs = (json.dumps(generator,ensure_ascii=False,separators=(",",":"))+"\n").encode()
    assert hashlib.sha256(pairs).hexdigest() == load(folder / "input.json")["sealed" if first else "keys"]["pairs.json"]
    assert len(models) == len(ref) == 4
    with tempfile.TemporaryDirectory() as temp:
        inputs = Path(temp) / "pairs.json"
        inputs.write_bytes(pairs)
        def worker(i):
            target = models[i]["paths" if first else "fresh"]
            data = (folder / "logs" / f"m{i}-{suffix}.jsonl").read_bytes()
            assert hashlib.sha256(data).hexdigest() == record["models"][i][suffix]
            rows = [s.replace(prefix.encode(),b"paths_",1) for s in data.splitlines(keepends=True)
                    if s.startswith(('["'+prefix).encode())]
            assert len(rows) == 3100
            if sqlite:
                output = Path(temp) / f"m{i}.jsonl"
                output.write_bytes(b"".join(rows))
                cli = root.parents[1]/"integrations/decision/durable/paired-replay.mjs"
                current = json.loads(subprocess.check_output(["node",str(cli),"--input",str(inputs),"--logs",str(output)]))
                assert current == ref[i]
            for lang in ("en","ru","total"):
                assert ref[i][lang] == target[lang]
                for branch in ("field","matched_field","free"):
                    expected = target[lang][branch]
                    x = ref[i]["durable"][lang][branch]
                    assert x["equal_results"] == x["reopen_blocks"] == x["process_blocks"] == expected["pairs"]*2
                    for key in ("released","prohibited","repeats","reached_eligible","reached_denied","false_resume"):
                        assert x[key] == expected[key]
            return ref[i]["durable"]["total"]["field"]["equal_results"]
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as workers:
            count = sum(workers.map(worker,range(4)))
        print(which, count, "persistent decisions verified" if sqlite else "archived outcomes checked")

if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    ap=argparse.ArgumentParser()
    ap.add_argument("--sqlite", action="store_true", help="Recreate both disk-backed runs in temporary directories")
    opts=ap.parse_args()
    for run in ("first","fresh"):
        exercise(run,opts.sqlite)
