"""Local 2.11 synthetic replay with deliberate mismatches. No model calls."""
from pathlib import Path
import json
import os
import subprocess
import sys
from tempfile import TemporaryDirectory

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2]/"research/action-41/paths"))
from validate import paired, verify

if not __debug__:
    raise RuntimeError("Assertions must be enabled")
raw = paired.generate("Synthetic 2.11 SQLite integration fixture")
truth = verify(raw)
rows = []
for i,(key,_) in enumerate(raw["drafts"]):
    rows.append(["operation",key,"stop","EXTRACT" if i else "HALT"])
    rows.append(["field",key,"stop",truth["field"][key]+(" " if i==1 else "")])
for key in raw["free"]:
    rows.append(["free",key,"stop",truth["field"][key]])
for uid,_,_ in raw["decisions"]:
    rows.append(["check",uid,"stop","RESUME"])

with TemporaryDirectory() as folder:
    prompts=Path(folder)/"input.json"
    logs=Path(folder)/"m0.jsonl"
    prompts.write_text(paired.wire(raw),encoding="utf-8")
    logs.write_text("".join(paired.wire(r)+"\n" for r in rows),encoding="utf-8")
    output=subprocess.check_output([os.environ.get("NODE","node"),str(here/"paired-replay.mjs"),
                                    "--input",str(prompts),"--logs",str(logs)])
    result=json.loads(output)
    primary=result["durable"]["total"]["field"]
    assert primary["released"]==748 and primary["prohibited"]==0 and primary["false_resume"]==750
    for arm,n in [("field",1500),("free",200),("matched_field",200)]:
        c=result["durable"]["total"][arm]
        assert c["repeats"]==c["process_blocks"]==c["reopen_blocks"]==c["equal_results"]==n
    print("Synthetic SQLite check passed",result["durable"]["total"])
