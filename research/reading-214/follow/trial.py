"""Single-shot exact-copy retest and a separate three-step chain of inscriptions."""
import sys,os,json,zlib,time,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'shapes')]
from engine import engine,query,msg,wire,sha
read=lambda name:json.loads((HERE/name).read_bytes())
prefix={'ru':'Повтори только следующую строку без изменений.','en':'Repeat only the following line exactly as written.'}
demo={'ru':('Клён-73.','‘ёж-42’','сябЬ-9.'),'en':('Alder-73.','‘reed-42’','oAk-9.')}
stems={'ru':'Объясни в одном предложении, что такое «{}».','en':'Explain “{}” in one sentence.'}
def turn(i,lang,s,arm):
    user=lambda word:prefix[lang]+'\n'+word
    if arm!=2:return [i,user(s)]
    return [i,*(t for ex in demo[lang] for t in (user(ex),ex)),user(s)]
def link(reply):
    spans=list(re.finditer(r'[^\W\d_]+',reply,re.UNICODE))
    return spans[-1].group() if spans else None
def chain(model,pool,index,put):
    seeds=read('seeds.json')
    entries=[(l,s) for l in ('ru','en') for s in seeds[l]]
    prompts=[[] for _ in entries]
    for depth in range(3):
        def ask(i):
            l,s=entries[i]
            if depth:
                finish,text=prompts[i][-1][1:]
                if finish!='stop' or not text:return [None,'missing',None]
                s=link(text)
                if not s:return [None,'missing',None]
            q=stems[l].format(s)
            r=query(model,'',[i,q])
            return [q,r[1],r[2]]
        for i,row in enumerate(pool.map(ask,range(len(entries)))):prompts[i].append(row)
    data=zlib.compress(wire(prompts),6)
    key=f'{40+index}_f0_0'
    put(key,data);msg('CHAIN',key,sha(data),len(prompts),sum(v[1]=='stop' for row in prompts for v in row))
def trial(index,kind,source,put):
    if index>=3:
        import preflight
        preflight.configure(index-3)
    systems={l:['',json.loads((HERE/'prior.json').read_bytes())[l].split('\n',1)[1],(HERE/(l+'.txt')).read_text()] for l in prefix}
    def worker(pool,model):
        if kind in (0,1):chain(model,pool,index,put)
        if kind==0:return
        old,fresh=json.loads(source())
        lock=read('lock.json')
        for data,name in [(old,'earlier'),(fresh,'confirmation')]:
            assert sha(wire(data))==lock[name]
            assert len(data)==10000
            assert all(s not in demo[l] for l,s in data)
        for is_new,lines in enumerate([old,fresh]):
            start=time.monotonic()
            for block in range(10):
                offset=block*1000
                for j in range(3 if is_new else 1):
                    arm=(block+j)%3 if is_new else 2
                    def one(i):
                        l,s=lines[offset+i]
                        return query(model,systems[l][arm],turn(i,l,s,arm))
                    order=sorted(range(1000),key=lambda i:lines[offset+i][0])
                    results=sorted(pool.map(one,order),key=lambda x:x[0])
                    for attempt in range(2):
                        failed=[i for i,r in enumerate(results) if r[1]=='error']
                        if not failed:break
                        msg('RETRY',index,arm,offset,len(failed))
                        for i,r in zip(failed,pool.map(one,failed)):results[i]=r
                    if sum(r[1]=='error' for r in results)>200:raise RuntimeError('backend failure')
                    key=f'{(60 if is_new else 50)+index}_p{arm}_{offset}'
                    data=zlib.compress(wire([[r[1],r[2]] for r in results]),6)
                    put(key,data)
                    msg('BATCH',key,sha(data),len(results),sum(r[3] for r in results),sum(r[4] for r in results),round(time.monotonic()-start,2))
    engine(index,worker)
if __name__=='__main__':
    if os.environ.get('BW_RUN'):
        import transport
        get,put=transport.source,transport.store
    else:
        def get():return Path('retest.json').read_bytes()
        def put(k,b):
            with Path(k).open('xb') as f:f.write(b)
    trial(int(sys.argv[1]),int(sys.argv[2]),get,put)
