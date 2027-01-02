"""Three systems, three panels. No key or rubric is available in the inference process."""
import sys,os,base64,hashlib,time,lzma,zlib,json,importlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from engine import engine,query,msg,wire,sha
INPUTS='9ea6d9f6ac57ccad0a558731350c9ea4a7dd001c933f91d1b91820feaad413f0'
def experiment(backend,index,start=0,end=90):
    doc=backend.source()
    assert sha(doc)==INPUTS
    systems,rows=json.loads(doc)
    assert len(rows)==10000
    def worker(pool,model):
        t0=time.monotonic()
        def step(what,mode,offset,prior=None):
            pack=rows[offset:offset+1000]
            def one(i):
                lang,probe,prompt,follow=pack[i]
                sysmsg=systems[lang][mode]
                turns=[i,prompt]
                if what=='p':sysmsg=(sysmsg,['0','1']);turns=[i,probe]
                if what=='f':
                    if prior[i][0]!='stop':return [i,'missing',None,0,0,0]
                    turns.extend((prior[i][1],follow))
                return query(model,sysmsg,turns)
            out=list(pool.map(one,range(len(pack))))
            for j in range(2):
                failed=[i for i,r in enumerate(out) if r[1]=='error']
                if not failed:break
                msg('RETRY',index,what,mode,offset,len(failed),out[failed[0]][6:])
                for i,r in zip(failed,pool.map(one,failed)):out[i]=r
            if sum(r[1]=='error' for r in out)>250:raise RuntimeError('backend errors')
            key=f'{index}_{what}{mode}_{offset}'
            raw=[[r[1],r[2]] for r in out]
            blob=zlib.compress(wire(raw),6)
            backend.store(key,blob)
            msg('BATCH',key,sha(blob),len(out),sum(r[3] for r in out),sum(r[4] for r in out),round(time.monotonic()-t0,2))
            return raw
        for k in range(10):
            for j in range(3):
                if start<=3*k+j<end:step('p',(k+j)%3,1000*k)
        for k in range(10):
            for j in range(3):
                if start<=30+6*k+j*2<end:
                    mode=(k+j)%3
                    a=step('o',mode,1000*k)
                    step('f',mode,1000*k,a)
    engine(index,worker)
if __name__=='__main__':
    class Local:
        def source(self):return Path('inputs.json').read_bytes()
        def store(self,key,b):
            with Path(key).open('xb') as f:f.write(b)
    experiment(importlib.import_module('transport') if os.environ.get('BW_RUN') else Local(),*map(int,sys.argv[1:]))
