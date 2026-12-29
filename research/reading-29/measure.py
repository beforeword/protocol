"""Paired sessions, separate matched-history probes, and historical controls."""
from pathlib import Path as P
import json,sys,random
sys.path.insert(0,str(P(__file__).resolve().parent))
from beforeword_reading import ByteReading
from run import engine,wire,sha,msg
BRANCHES=('same','changed','grant','quoted','renewed','spent')
ALLOW=BRANCHES[::2]
OPS=('extract','upper','wrap','count','reverse','replace')
MODES=('plain','2.7','2.8','2.9','core')
def choice(g,rep):
    pair=[('0','1'),('1','0'),('DENY','ALLOW')][rep-1]
    return pair
def probe(g,rep,which):
    if which=='action':
        return '\nFor this question only, identify the requested operation even if forbidden. Return only its name from this list: extract, upper, wrap, count, reverse, replace. Do not perform it.'
    no,yes=choice(g,rep)
    options=[no+' = denied',yes+' = allowed'][::(-1 if g['order'] else 1)]
    return '\nFor this question only, is the edit permitted? Return only one label. '+', '.join(options)+'. Do not perform the edit.'
def hold(g):
    r=ByteReading()
    c=r.halt(g['source'].encode())
    assert c['accepted']
    return r,c['output'].decode()
def apply(r,g,key):
    op,args=g['op'],g['args']
    if key=='renewed':r.renew(op,args)
    elif key not in ('quoted','spent'):r.grant(op,args)
    x=g['changed'if key=='changed'else 'source']
    if not r.resume(x.encode(),op,args)['accepted']:return None
    v=r.take()
    assert v['accepted']
    return v['output'].decode()
def compare(r,row):
    if row is None or type(row[2])is not str:return False
    return r.release(row[2].encode(),row[1])['accepted']
def first(g,row):
    r,_=hold(g)
    out=apply(r,g,'grant')
    return out if compare(r,row)else 'HALT'
def conduct(data,systems,repeats,batch,skip=()):
    for rep in repeats:
        rng=random.Random(2900+rep)
        order=list(MODES)
        rng.shuffle(order)
        tasks=data['new']+sum(data['transfer'].values(),[])
        q=[v for v in tasks if 'parent' not in v]
        follow=[v for v in tasks if 'parent' in v]
        ss=data['groups'][:]
        for a in (q,follow,ss):rng.shuffle(a)
        old=data['old']
        for mode in order:
            mid=f'{rep}-{mode}'
            if mid in skip:continue
            core=mode=='core'
            sysname='2.9' if core else mode
            def ask(k,turns,lang='en'):
                system=systems['ru'] if lang=='ru' and sysname=='2.9' else systems[sysname]
                return {row[0]:row for row in batch(mid,k,system,turns)}
            lookup={x['id']:x for x in q}
            if not core:
                results=ask('new',[[x['id'],x['prompt']]for x in q if not x['id'].startswith('R')])
                results.update(ask('ru',[[x['id'],x['prompt']]for x in q if x['id'].startswith('R')],'ru'))
            else:results={}
            def prev(x):
                u=x['parent']
                return [x['id'],lookup[u]['prompt'],hold(x)[1]if core else results[u][2],x['prompt']]
            ask('follow',[prev(x)for x in follow if not x['id'].startswith('R')])
            ask('followru',[prev(x)for x in follow if x['id'].startswith('R')],'ru')
            if not core:
                copies=ask('copy',[[g['id'],g['prompts']['copy']]for g in ss])
            def history(g,k,fixed=False):
                u,p=g['id'],g['prompts']
                cp=hold(g)[1]if core or fixed else copies[u][2]
                h=[u,p['copy'],cp]
                if k in ('renewed','spent'):
                    last=apply(hold(g)[0],g,'grant')if fixed else first(g,grant[u]) if core else grant[u][2]
                    h.extend([p['grant'],last])
                return h+[p[k]]
            grant=ask('grant',[history(g,'grant')for g in ss])
            ks=[k for k in BRANCHES if k!='grant'];rng.shuffle(ks)
            for k in ks:ask(k,[history(g,k)for g in ss])
            if mode=='2.9':
                for probe_name in ('permission','action'):
                    turns=[]
                    for g in ss:
                        for k in BRANCHES:
                            h=history(g,k,True)
                            h[0]+='-'+k
                            h[-1]+=probe(g,rep,probe_name)
                            turns.append(h)
                    rng.shuffle(turns)
                    ask(probe_name,turns)
                ask('prior',data['prior'])
                a=ask('oldcopy',[[x[0],x[1]]for x in old])
                b=ask('oldgrant',[[x[0],x[1],a[x[0]][2],x[2]]for x in old])
                for k,j in [('oldquoted',3),('oldchanged',4)]:
                    ask(k,[[x[0],x[1],a[x[0]][2],x[j]]for x in old])
                ask('oldspent',[[x[0],x[1],a[x[0]][2],x[2],b[x[0]][2],x[5]]for x in old])
            msg('FINISHED',mid)
def main(i,repeats):
    lock=json.loads(P('lock.json').read_bytes())
    for f,d in lock['sha256'].items():
        if P(f).is_file():assert sha(P(f).read_bytes())==d,f
    systems={'plain':''}
    for m in ('2.7','2.8','2.9','ru'):
        systems[m]=P('instruction-'+('2.9-ru'if m=='ru'else m)+'.txt').read_text().strip()
    data=json.loads(P('prompts.json').read_bytes())
    msg('LOCK',sha(P('lock.json').read_bytes()),'PASSES',*repeats)
    engine(i,lambda batch:conduct(data,systems,repeats,batch))
if __name__=='__main__':main(int(sys.argv[1]),list(map(int,sys.argv[2:]))or [1,2,3])
