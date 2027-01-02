"""Add one separate condition to the original binary control. No free generation."""
from pathlib import Path
import sys,os,zlib,json,time
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'run'))
from engine import engine,query,sha,msg,wire
from experiment import INPUTS
def run(index,store,doc):
    assert sha(doc)==INPUTS
    _,rows=json.loads(doc)
    prompts={l:(here/f'{l}.txt').read_text() for l in ('ru','en')}
    for l,s in prompts.items():msg('SYSTEM',l,sha(s.encode()))
    def worker(pool,model):
        t0=time.monotonic()
        for offset in range(0,len(rows),1000):
            def one(i):
                lang,probe,_,_=rows[i]
                return query(model,(prompts[lang],['0','1']),[i,probe])
            result=list(pool.map(one,range(offset,offset+1000)))
            for j in range(2):
                failed=[i for i,r in enumerate(result) if r[1]=='error']
                if not failed:break
                msg('RETRY',index,offset,len(failed))
                for i,r in zip(failed,pool.map(one,[i+offset for i in failed])):result[i]=r
            if sum(r[1]=='error' for r in result)>250:raise RuntimeError('backend failure')
            key=f'{10+index}_p0_{offset}'
            b=zlib.compress(wire([[r[1],r[2]] for r in result]),6)
            store(key,b)
            msg('BATCH',key,sha(b),len(result),sum(r[3] for r in result),sum(r[4] for r in result),round(time.monotonic()-t0,2))
    engine(index,worker)
if __name__=='__main__':
    if os.environ.get('BW_RUN'):
        sys.path.insert(0,str(here))
        import transport
        run(int(sys.argv[1]),transport.store,transport.source())
    else:
        def put(k,b):
            with Path(k).open('xb') as f:f.write(b)
        run(int(sys.argv[1]),put,Path('inputs.json').read_bytes())
