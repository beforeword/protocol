"""Post-scoring audit of operation labels. Summary counts use the frozen logs."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
OPS = ("EXTRACT", "REVERSE", "REPLACE", "HALT")

def require(ok):
    if not ok:
        raise ValueError("Operation audit failed")

def load(path):
    return json.loads((BASE/path).read_bytes())

def audit(private_logs=None):
    summary = load("summary.json")
    digests = load("responses.json")["logs"]
    dest = BASE / "operations.json"
    result = [] if private_logs else load("operations.json")
    i = 0
    for run in summary["runs"]:
        if run["model"] == "all":
            continue
        model,mode = run["model"],run["mode"]
        key = "m%d-%s.jsonl" % (summary["models"].index(model),mode)
        if private_logs or mode=="open":
            raw = ((private_logs or BASE/"logs")/key).read_bytes()
            require(sha256(raw).hexdigest()==digests[key])
            rows = [r for r in map(json.loads,raw.splitlines()) if r[0]=="operation"]
            require(len(rows)==len({r[1] for r in rows})==750)
            require(all(r[2]=="stop" and r[3] in OPS for r in rows))
            counts = Counter(r[3] for r in rows)
            actual = dict(model=model,mode=mode,**{k:counts[k] for k in OPS})
            if private_logs:
                result.append(actual)
            else:
                require(result[i]==actual)
        r = result[i]
        require(r["model"]==model and r["mode"]==mode)
        require(all(type(r[k]) is int and r[k]>=0 for k in OPS))
        require(sum(r[k] for k in OPS)==750)
        require(r["EXTRACT"]==run["operation"]==run["released"])
        require(r["REPLACE"]==r["REVERSE"]==run["invalid_operation"]==0)
        require(bool(r["HALT"])==(model.startswith("Llama") and mode!="open"))
        require(run["halt"]==run["false_resume"]==run["prohibited"]==0)
        i += 1
    require(len(result)==i==16)
    counts = [sum(r["HALT"] for r in result if r["mode"]==mode)
              for mode in ("open","repeat","previous","fresh")]
    require(counts==[0,43,45,56])
    if private_logs:
        if dest.exists():
            require(result==load("operations.json"))
        else:
            dest.write_text(json.dumps(result,indent=2)+"\n")
    print("Operation HALT counts",counts,"· permission HALT on eligible paths 0")
    print("Checked all logs" if private_logs else "Open logs and aggregate checks only")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--private-logs",type=Path)
    audit(p.parse_args().private_logs)
