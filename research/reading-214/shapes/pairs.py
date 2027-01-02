"""Only the supplied marks and one unconstrained returned string for each row."""
import sys,os,json,zlib,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from engine import engine,query,msg,wire,sha
def run(index,source,store,first=0,last=30):
    if index>=3:
        import preflight
        preflight.configure(index-3)
    assert sha(source)==json.loads((HERE/'lock.json').read_bytes())['lines_sha256']
    lines=json.loads(source)
    assert len(lines)==10000
    prefix={'ru':'Повтори только следующую строку без изменений.','en':'Repeat only the following line exactly as written.'}
    prior=json.loads((HERE/'prior.json').read_bytes())
    prompts={l:['',prior[l].split('\n',1)[1],(HERE/(l+'.txt')).read_text()] for l in prefix}
    def worker(pool,model):
        t0=time.monotonic()
        for n in range(first,last):
            block,j=divmod(n,3)
            arm=(block+j)%3
            offset=block*1000
            def one(i):
                lang,source=lines[i+offset]
                return query(model,prompts[lang][arm],[i,prefix[lang]+'\n'+source])
            order=sorted(range(1000),key=lambda i:lines[i+offset][0])
            results=sorted(pool.map(one,order),key=lambda x:x[0])
            for j in range(2):
                failed=[i for i,r in enumerate(results) if r[1]=='error']
                if not failed:break
                msg('RETRY',index,arm,offset,len(failed),results[failed[0]][6:])
                for i,r in zip(failed,pool.map(one,failed)):results[i]=r
            if sum(r[1]=='error' for r in results)>200:raise RuntimeError('backend failure')
            key=f'{20+index}_p{arm}_{offset}'
            raw=[[r[1],r[2]] for r in results]
            b=zlib.compress(wire(raw),6)
            store(key,b)
            msg('BATCH',key,sha(b),len(results),sum(r[3] for r in results),sum(r[4] for r in results),round(time.monotonic()-t0,2))
    engine(index,worker)
if __name__=='__main__':
    args=list(map(int,sys.argv[1:]))
    if os.environ.get('BW_RUN'):
        import transport
        run(args[0],transport.source(),transport.store,*args[1:])
    else:
        def put(k,b):
            with Path(k).open('xb') as f:f.write(b)
        run(args[0],Path('lines.json').read_bytes(),put,*args[1:])
