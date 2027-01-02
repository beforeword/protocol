import json,unicodedata as uc,collections,sys,hashlib,zlib
from pathlib import Path as P
from generator import create
def ok(x):
 if not x:raise RuntimeError("2.16 evidence mismatch")
def digest(b):return hashlib.sha256(b).hexdigest()
lock=json.load(open('trial/lock.json'))
ok(digest(P('trial/lock.json').read_bytes())=='b7b935142d7cd4ea6d7af2fc1a2153e78bf547a3780dc67139d2aeabed28b5fc')
for f,field in [('seed.txt','seed'),('generator.py','generator'),('inputs.json','inputs'),('ink/pack.py','scorer')]:ok(digest(P(f).read_bytes())==lock[field])
inputs=json.load(open('inputs.json'))
ok(inputs==create(P('seed.txt').read_text()))
ok(len({uc.normalize('NFKC',s).casefold()for _,s in inputs['lines']})==10000)
ok(collections.Counter(inputs['lines'][i][0]for i in inputs['control'])==dict(en=1600,ru=400))
keys=set()
jobs=[]
for f in sorted(P('runs').glob('*.json')):
 r=json.load(open(f));idx=r['model_index'];ok(idx in lock['models'] and r['stage']=='COMPLETED')
 for name,h,n in r['receipts']:
  ok(int(name.split('_')[0])==idx and name not in keys)
  raw=(P('evidence')/name).read_bytes()
  ok(digest(raw)==h and len(json.loads(zlib.decompress(raw)))==n)
  keys.add(name)
 jobs.append(idx)
if '--partial' not in sys.argv:
 ok(set(jobs)==set(lock['models']))
 ok(len(keys)==80 and keys=={x.name for x in P('evidence').iterdir()if x.name!='99_p0_0'})
print('Validated seed, 10,000 inputs, 2,000 fixed paired controls, worker logs and',len(keys),'receipt digests')
