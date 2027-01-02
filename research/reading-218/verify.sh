set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
node=${NODE:-node}
py=${PYTHON:-python3}
export NODE="$node" PYTHON="$py"
"$py" -B - <<'PY'
import hashlib,pathlib
d=pathlib.Path("SHA256SUMS").read_text().splitlines()
for l in d:
 h,f=l.split("  ",1)
 if hashlib.sha256(pathlib.Path(f).read_bytes()).hexdigest()!=h:raise SystemExit('Changed '+f)
print(len(d),'verified files')
PY
(cd hf; "$py" -B verify218.py; "$py" -B check.py; "$node" audit.mjs)
"$py" -B - <<'PY'
import json,pathlib as p,hashlib,collections
P=p.Path
models=json.loads(P("panel.json").read_text())
for i,k in ((0,'qwen'),(2,'llama'),(4,'gemma')):
 assert P('hf/'+str(i)+'.jsonl').read_bytes()==P('answers/'+k+'.jsonl').read_bytes()
batches=json.loads(P("billing.json").read_text())
for k in ('astra','sol','luna'):
 lines=P('answers/'+k+'.jsonl').read_bytes().splitlines(True)
 offset=0
 for b in sorted((b for b in batches if b['name']==k),key=lambda j:j['start']):
  assert offset==b['start']*12
  stop=offset+b['count']*12
  part=lines[offset:stop];offset=stop
  assert hashlib.sha256(b''.join(part)).hexdigest()==b['sha_receipt']
  u=[json.loads(line)['usage']for line in part]
  for field in ['input','output']:assert sum(t[field]for t in u)==b[field]
  assert round(sum(t['batch_usd'] for t in u),7)==b['cost']
 assert offset==len(lines)
print('Local final-answer files match the recorded block digests and token subtotals')
PY
"$py" -B oa.py --audit
"$py" -B score.py
"$py" -B differences.py
"$py" -B copyending.py
"$node" audit.mjs
"$py" -B report/build.py
"$py" -B report/audit.py
(cd integrations/decision/literal218
"$node" demo.mjs | "$py" -B check_demo.py -
"$node" --test --test-concurrency=1 test.mjs ../literal217/test.mjs ../literal215/test.mjs
"$node" verify.mjs)
(cd integrations/standards/reading218; "$node" verify.mjs)
echo 'Verified 2.18' 

