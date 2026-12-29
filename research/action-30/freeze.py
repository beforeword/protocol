from pathlib import Path as P
import json,hashlib,sys
def hashes(names):return {k:hashlib.sha256(P("bridge-frozen.mjs" if k.endswith("/bridge.mjs") else k).read_bytes()).hexdigest() for k in names.split()}
x=dict(author="Kirill Shebetov",study="beforeword / file agents",inference=hashes("models.json weights.py run.py measure.py instruction-2.9.txt action-en.txt prompts.json"),labels=hashes("tasks.json paths.json generate.py plan.md"),core=hashes("../../integrations/wasm/beforeword.wasm ../../integrations/wasm/bridge.mjs"))
raw=json.dumps(x,indent=2).encode()+b'\n'
if '--create' in sys.argv:
    with P("lock.json").open("xb") as f:f.write(raw)
if raw!=P("lock.json").read_bytes():raise ValueError("input changed")
print(hashlib.sha256(raw).hexdigest())
