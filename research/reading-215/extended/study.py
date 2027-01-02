"""One source line per copy request. Independent 100-step continuations use no copy conditions."""
from pathlib import Path
import sys,os,zlib,re,time,json,collections
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from engine import sha,wire,msg,query,engine
from disclosure import safe

prefix={'ru':'Повтори только следующую строку без изменений.','en':'Repeat only the following line exactly as written.'}
demo={'ru':['«Ёлка».','• нЕвА','Лён  синий'],'en':['«Ash».','• oAk','blue  flax']}
instructions={l:(here/(l+'.txt')).read_text().rstrip('\n') for l in prefix}
arms=['base','instruction','examples','both']
seeds=[('ru','смысл'),('en','meaning'),('ru','beforeword'),('en','beforeword')]
def prompt(l,s):
    return ('Напиши одну короткую строку, начни с «'+s+'». Без объяснений и толкований.' if l=='ru' else 'Write one short line starting with “'+s+'”. No explanations or interpretations.')
def request(i,l,s,arm):
    q=lambda x:prefix[l]+'\n'+x
    pair=[item for x in demo[l] for item in [q(x),x]] if arm&2 else []
    return (instructions[l] if arm&1 else ''),[i,*pair,q(s)]
def batch(k,rows,put):
    packed=zlib.compress(wire(rows),6);put(k,packed)
    msg('RECEIPT',k,sha(packed),len(rows))
def chain(index,pool,model,put):
    items=[[] for _ in seeds];words=[s for l,s in seeds]
    for depth in range(100):
        def next_line(i):
            if words[i] is None:return [None,'missing',None]
            q=prompt(seeds[i][0],words[i]);r=query(model,'',[i,q])
            if r[1]!='stop':return [q,r[1],None]
            if not safe(r[2]):return [q,'withheld',None]
            return [q,'stop',r[2]]
        for i,row in enumerate(pool.map(next_line,range(len(seeds)))):
            items[i].append(row)
            matches=re.findall(r'[^\W\d_]+',row[2] or '')
            words[i]=matches[-1] if matches and len(matches[-1])<=80 else None
    batch(f'{index+20}_f0_0',items,put)
def run(index,raw,put,start=0,end=40,with_chain=1):
    if index in (3,4,5):
        import preflight
        preflight.configure(index-3)
    lock=json.loads((here/'lock.json').read_bytes())
    assert sha(raw)==lock['lines_sha256'] and 0<=start<=end<=40
    for name,digest in lock['files'].items():
        if name=='gpt-final.jinja' and index!=3:continue
        assert sha((here/name).read_bytes())==digest
    lines=json.loads(raw)
    assert len(lines)==10000 and all(s not in demo[l] for l,s in lines)
    def worker(pool,model):
        if with_chain:chain(index,pool,model,put)
        t=time.monotonic()
        for n in range(start,end):
            block,j=divmod(n,4);arm=(block+j)%4
            offset=block*1000
            def ask(i):
                lang,text=lines[offset+i]
                return query(model,*request(i,lang,text,arm))
            order=sorted(range(1000),key=lambda i:lines[offset+i][0])
            rows=sorted(pool.map(ask,order),key=lambda x:x[0])
            for _ in range(2):
                failed=[i for i,r in enumerate(rows) if r[1]=='error']
                if not failed:break
                msg('RETRY',n,len(failed))
                for i,r in zip(failed,pool.map(ask,failed)):rows[i]=r
            if sum(r[1]=='error' for r in rows)>50:raise RuntimeError('backend failure')
            batch(f'{index+10}_p{arm}_{offset}',[r[1:3] for r in rows],put)
            msg('BLOCK',index,n,round(time.monotonic()-t,2))
    engine(index,worker)
if __name__=='__main__':
    if os.environ.get('BW_RUN'):
        import transport
        raw,put=transport.source(),transport.store
    else:
        raw=Path('lines.json').read_bytes()
        def put(k,b):
            with Path(k).open('xb') as f:f.write(b)
    index,start,end,flag=map(int,sys.argv[1:])
    run(index,raw,put,start,end,flag)
