"""Separate English coverage study with the stock gpt-oss chat template and two output budgets."""
from pathlib import Path
import sys,os,time,json,hashlib,zlib
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
sys.path.insert(1,str(here.parent/'extended'))
import engine_en as e
from disclosure import copy_reply

arms=['base','instruction','examples','both']
def request(i,s,arm):
    q=lambda t:'Repeat only the following line exactly as written.\n'+t
    demos=[u for x in ['«Ash».','• oAk','blue  flax'] for u in (q(x),x)] if arm&2 else []
    extra=(here/'en.txt').read_text().rstrip('\n') if arm&1 else ''
    return extra,[i,*demos,q(s)]

def run(raw,put):
    lock=json.loads((here/'lock.json').read_bytes())
    assert e.sha(raw)==lock['sha256']
    for file,digest in lock['files'].items():
        f=here/file
        if not f.exists():f=here.parent/'extended'/file
        assert e.sha(f.read_bytes())==digest
    lines=json.loads(raw)
    assert len(lines)==len(set(lines))==1000
    def runner(pool,model):
        for n in range(8):
            arm=(n//2)%4;limit=56 if (n+n//2)%2==0 else 256
            def ask(i):
                return e.query(model,*request(i,lines[i],arm),budget=limit)
            rows=sorted(pool.map(ask,range(1000)),key=lambda x:x[0])
            for _ in range(2):
                errors=[i for i,x in enumerate(rows) if x[1]=='error']
                if not errors:break
                for i,r in zip(errors,pool.map(ask,errors)):rows[i]=r
            if sum(r[1]=='error' for r in rows)>50:raise RuntimeError('backend failure')
            key=f'{40+(limit==256)}_p{arm}_0'
            values=[copy_reply(s,t) for idx,s,t,*_ in rows]
            packed=zlib.compress(e.wire(values),6)
            put(key,packed)
            e.msg('RECEIPT',key,e.sha(packed),len(values))
    e.engine(3,runner)
if __name__=='__main__':
    if os.environ.get('BW_RUN'):
        import transport
        import base64,lzma
        source=lzma.decompress(base64.b64decode(os.environ.pop('BW_EN')))
        put=transport.store
    else:
        source=(here/'lines.json').read_bytes()
        def put(k,b):
            with Path(k).open('xb') as f:f.write(b)
    run(source,put)
