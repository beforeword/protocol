"""Run three single-turn treatments on identical closed rows with no grading key on the worker."""
from collections import Counter
import json, zlib, sys, time
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from engine import engine, query, wire, msg, sha
from disclosure import disclosure

def parse(raw):
    rows=[json.loads(line) for line in raw.splitlines()]
    assert len(rows)==10000 and {row['id']for row in rows}==set(range(10000))
    assert all(set(row)=={'id','lang','question'} and row['lang']in ('en','ru') and row['question'] for row in rows)
    return sorted(rows,key=lambda r:r['id'])

def blocks(rows,step=1000):
    # Same schedule and sorting in every model. Sharding splits this schedule by block.
    out=[]
    for mode in [2,1,0]:
        for start in range(0,len(rows),step):
            batch=rows[start:start+step]
            out.append((mode,start//step,sorted(batch,key=lambda r:r['lang'])))
    return out

def encode(results):
    return zlib.compress(b''.join(wire(r)+b'\n'for r in results),6)

def run(index,raw,put,block_ids):
    lock=json.loads((D/'lock.json').read_bytes())
    assert sha(raw)==lock['inputs'] and index in lock['models']
    for name,digest in lock['files'].items():assert sha((D/name).read_bytes())==digest
    rules=json.loads((D/'instructions.json').read_bytes())
    assert all(len(rules[k])==3 and rules[k][0]==''for k in ['en','ru'])
    work=blocks(parse(raw))
    assert len(block_ids)==len(set(block_ids)) and set(block_ids)<=set(range(len(work)))
    msg('LOCK',sha((D/'lock.json').read_bytes()),sha(raw),'TASKS',index,block_ids)
    if index==4:
        import preflight
        preflight.configure(1)
    def worker(pool,model):
        for bid in block_ids:
            mode,j,batch=work[bid]
            def ask(row):
                uid=row['id']
                for attempt in range(3):
                    r=query(model,rules[row['lang']][mode],[uid,row['question']])
                    if r[1]!='error':break
                state,text=disclosure(r[1],r[2])
                return dict(id=uid,mode=mode,text=text,status=state),r[3],r[4],attempt
            start=time.monotonic()
            results=list(pool.map(ask,batch))
            rows=[r[0]for r in results]
            key=f'{index}_p{mode}_{j}'
            b=encode(rows)
            put(key,b)
            msg('RECEIPT',key,sha(b),len(rows))
            msg('TOKENS',key,sum(r[1]for r in results),sum(r[2]for r in results),'RETRIES',sum(r[3]for r in results),'SECONDS',round(time.monotonic()-start,2),'STATES',dict(Counter(r['status']for r in rows)))
            if all(r['status']=='error' for r in rows):raise RuntimeError('all requests failed')
    engine(index,worker)
