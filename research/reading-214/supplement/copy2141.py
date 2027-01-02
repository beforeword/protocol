"""Additional original-set copies using the unchanged 2.14.1 request builder."""
import os,sys,json,zlib
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent/'follow'),str(here.parent/'shapes')]
import trial
from engine import engine,query,msg,wire,sha

def run(index,raw,put,start=0,end=10):
    assert index in (1,2,4) and 0<=start<end<=10
    assert sha(raw)==trial.read("lock.json")["earlier"]
    lines=json.loads(raw)
    assert len(lines)==10000
    if index>=3:
        import preflight
        preflight.configure(index-3)
    systems={l:(trial.HERE/(l+'.txt')).read_text() for l in trial.prefix}
    def worker(pool,model):
        for block in range(start,end):
            offset=1000*block
            def one(i):
                l,s=lines[offset+i]
                return query(model,systems[l],trial.turn(i,l,s,2))
            order=sorted(range(1000),key=lambda i:lines[offset+i][0])
            rows=sorted(pool.map(one,order),key=lambda x:x[0])
            for _ in range(2):
                failed=[i for i,r in enumerate(rows) if r[1]=='error']
                if not failed:break
                msg('RETRY',index,2,offset,len(failed))
                for i,r in zip(failed,pool.map(one,failed)):rows[i]=r
            if sum(r[1]=='error' for r in rows)>200:raise RuntimeError('backend failure')
            key=f'{50+index}_p2_{offset}'
            data=zlib.compress(wire([[r[1],r[2]] for r in rows]),6)
            put(key,data)
            msg('BATCH',key,sha(data),len(rows),sum(r[3] for r in rows),sum(r[4] for r in rows))
    engine(index,worker)

if __name__=='__main__':
    if os.environ.get('BW_RUN'):
        import transport
        get,put=transport.source,transport.store
    else:
        def get():return Path('lines.json').read_bytes()
        def put(key,data):
            with Path(key).open('xb') as f:f.write(data)
    index,start,end=map(int,sys.argv[1:])
    run(index,get(),put,start,end)
