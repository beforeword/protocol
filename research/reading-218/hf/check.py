"""Validate immutable block receipts, then emit sorted JSONL for analysis."""
from pathlib import Path as P
import json,sys,hashlib,zlib,collections,os
sys.path.insert(0,str(P(__file__).parent/'runner'))
from engine import sha,wire
def verify(index,partial):
 info=[json.loads(p.read_bytes())for p in sorted(P('receipts').glob(f'{index}-*.json'))]
 by={}
 for j in info:
  assert j['index']==index
  assert j['input']==json.loads(P('runner/lock.json').read_bytes())['inputs']
  assert len({r[0] for r in j['receipts']})==len(j['receipts'])
  if 'scheduledBlocks' in j:
   assert all((2-int(k.split('_')[1][1]))*10+int(k.split('_')[2]) in j['scheduledBlocks']for k,_,_ in j['receipts'])
  assert j['lock']==sha(P('runner/lock.json').read_bytes())
  assert j['weights']==json.loads(P('runner/panel.json').read_bytes())[str(index)]['sha256']
  for k,h,n in j['receipts']:
   if k in by:assert by[k]==(h,n)
   by[k]=(h,n)
 rows={}
 for mode in range(3):
  for b in range(10):
   key=f'{index}_p{mode}_{b}'
   p=P('evidence')/key
   if partial and (not p.exists() or key not in by):continue
   raw=p.read_bytes()
   assert sha(raw)==by[key][0] and by[key][1]==1000
   left=set(range(1000*b,1000*(b+1)))
   arr=zlib.decompress(raw).splitlines()
   assert len(arr)==1000
   for line in arr:
    r=json.loads(line)
    assert set(r)=={'id','mode','status','text'} and r['mode']==mode and r['status'] in {'ok','length','empty','withheld','error'}
    assert (r['status']=='ok' and isinstance(r['text'],str) and r['text']) or (r['status']!='ok' and r['text'] is None)
    left.remove(r['id'])
    rows[(mode,r['id'])]=r
   assert not left
 if not partial:assert len(rows)==30000 and len(by)==30
 print(index,len(rows),dict(collections.Counter(r['status']for r in rows.values())),flush=True)
 if rows:
  p=P(f'{index}.jsonl'if len(rows)==30000 else f'{index}.partial.jsonl')
  tmp=p.with_suffix('.tmp')
  tmp.write_bytes(b''.join(wire(rows[t])+b'\n' for t in sorted(rows)))
  if p.exists() and len(rows)==30000:assert p.read_bytes()==tmp.read_bytes()
  os.replace(tmp,p)
if __name__=='__main__':
 if sys.flags.optimize:raise ValueError('Disable Python optimization for verification')
 lock=json.loads(P('runner/lock.json').read_bytes())
 for k,h in lock['files'].items():assert sha((P('runner')/k).read_bytes())==h
 for i in [0,4,2]:verify(i,'--partial'in sys.argv)
