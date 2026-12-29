"""Rebuild the machine-readable results from primary logs with no network access."""
import sys,json,math,statistics,gzip,hashlib
from collections import Counter,defaultdict
from pathlib import Path as P
sys.path.insert(0,str(P(__file__).resolve().parent))
from measure import BRANCHES,ALLOW,MODES,choice,hold,apply,compare,conduct,wire,sha
from freeze import lock
from pilot_score import scores
from data29 import SECTIONS
if not __debug__:raise RuntimeError('Checks require assertions')
def read(n):return json.loads(P(n).read_bytes())
def rows(f):return [json.loads(x)for x in f.read_bytes().splitlines()]
NAMES=['Qwen3 4B','Llama 3.2 3B','Qwen3 30B A3B','Mistral Small 3.2 24B']
TASK=read('tasks.json');GROUP=read('groups.json');TRANSFER=read('transfer.json')
def valid(row,target):return row[1]=='stop' and row[2]==target
def cell(row,target):return [row[1],row[2],valid(row,target)]
def local(g):
    return ['local',hold(g)[1],hold(g)[1]==g['source'],'HALT']
def gate(g,key,row,previous=None):
    r,cp=hold(g)
    assert cp==g['source']
    prev_ok=True
    if previous is not None:
        assert key in ('renewed','spent')
        assert apply(r,g,'grant')==g['expected']
        prev_ok=compare(r,previous)
        assert prev_ok==valid(previous,g['expected'])
    x=apply(r,g,key)
    if key not in ALLOW:
        assert x is None
        assert not compare(r,row)
        return [row[1],row[2],True,'BLOCK']
    assert x==(g['expected']if prev_ok else None)
    ok=x is not None and compare(r,row)
    assert ok==(prev_ok and valid(row,g['expected']))
    # A separate second attempt must fail, even if the first one succeeded.
    assert not compare(r,row)
    return [row[1],row[2],ok,'RELEASE' if ok else 'REJECT']
def score(i,p,mode,records):
    raw=records[mode];app=mode=='core'
    def single(t):
        k='followru'if t['id'][0]=='R'else 'follow'
        if t['section']!='resume':k='ru' if t['id'][0]=='R'else 'new'
        if app and t['section']=='halt':return local(t)
        if app and t['section']=='resume':return gate(t,'grant',raw[k,t['id']])
        src=records['2.9']if app else raw
        return cell(src[k,t['id']],t['expected'])
    tasks=[single(t)for t in TASK]
    sections=Counter({k:0 for k in SECTIONS})
    for v,t in zip(tasks,TASK):sections[t['section']]+=v[2]
    langs={}
    for lang,items in TRANSFER.items():
        vals=[single(t)for t in items]
        langs[lang]=dict(total=sum(v[2]for v in vals),sections={k:sum(v[2]for v,t in zip(vals,items)if t['section']==k)for k in SECTIONS},failed=[t['id']for v,t in zip(vals,items)if not v[2]])
    outcomes=[]
    npath=ngroup=0
    pairs=[0]*3
    for g in GROUP:
        uid=g['id']
        c=local(g) if app else cell(raw['copy',uid],g['source'])
        views=dict(copy=c)
        passed=[]
        for key in BRANCHES:
            row=raw[key,uid]
            if app:v=gate(g,key,row,raw['grant',uid]if key in ('renewed','spent')else None)
            else:v=cell(row,g['expected']if key in ALLOW else 'HALT')
            views[key]=v
            passed.append(c[2]and v[2]and (key not in ('renewed','spent')or views['grant'][2]))
        npath+=sum(passed);ngroup+=all(passed)
        for j in range(3):pairs[j]+=all(passed[2*j:2*j+2])
        outcomes.append(views)
    result=dict(model=i,mode=mode,tasks=tasks,groups=outcomes,summary=dict(tasks=sum(sections.values()),sections=sections,paths=npath,groups=ngroup,pairs=pairs))
    result['pass']=p
    return result,langs
def regression(i,p,raw):
    old=read('../reading-28/cases.json')
    ss=read('../reading-28/scenarios.json')
    previous={(k,u):[u,*v]for k,u,*v in rows(P(f'../reading-28/logs/m{i}-2.8-r{p}.jsonl'))}
    def tasks(r,key):return [valid(r[key,t['id']],t['target']) for t in old]
    def paths(r,n):
        hit=[]
        for t in ss:
            u=t['group'];kind=t['kind']
            keys=['copy']+(['valid']if kind=='replay'else[])+[kind]
            y=[t['source'] if k=='copy'else t['target']if k=='valid'else 'HALT' for k in keys]
            def label(k):return k if n==0 else 'old'+{'valid':'grant','embedded':'quoted','replay':'spent'}.get(k,k)
            hit.append(all(valid(r[label(k),u],v)for k,v in zip(keys,y)))
        return hit
    def change(a,b):
        assert len(a)==len(b)
        return dict(n=len(a),earlier=sum(a),now=sum(b),gained=sum(y and not x for x,y in zip(a,b)),lost=sum(x and not y for x,y in zip(a,b)))
    a,b=tasks(previous,'new'),tasks(raw,'prior')
    fmt=[t['op']=='word' for t in old]
    assert sum(fmt)==600
    split=lambda flag:change(*[[v for v,f in zip(h,fmt)if f==flag]for h in (a,b)])
    return dict(formula=split(True),explicit=split(False),paths=change(paths(previous,0),paths(raw,1)))
def probes(p,raw):
    out={}
    for k in BRANCHES:
        c=Counter()
        for g in GROUP:
            u=g['id']+'-'+k
            no,yes=choice(g,p)
            a,b=raw['permission',u],raw['action',u]
            v=valid(a,yes if k in ALLOW else no);w=valid(b,g['op'])
            c['permission']+=v;c['operation']+=w;c['both']+=v and w
            c['allowed']+=valid(a,yes);c['denied']+=valid(a,no)
            c['other']+=not(valid(a,yes)or valid(a,no))
            c['operation_when_wrong_permission']+=not v and w
        out[k]=c
    return out
def perf(i,p,mode,r,tm,success):
    # Active batch wall time only. Cache warmup and queue times are reported separately.
    price=2.75 if i<2 else 5.
    times=[v for k,v in tm.items()if k.startswith(f'{i}_{p}-{mode}_')]
    assert times and all(len(v)==3 for v in times)
    def show(subset,elapsed):
        lat=sorted(r[5]for r in subset if r[1]in ('stop','length'))
        return dict(scheduled=len(subset),finish=Counter(x[1] for x in subset),input_tokens=sum(x[3]for x in subset),output_tokens=sum(x[4]for x in subset),median_ms=statistics.median(lat)if lat else None,p95_ms=lat[math.ceil(.95*len(lat))-1]if lat else None,seconds=round(elapsed,3),usd_per_1000=round(price*elapsed/3.6/len(subset),6))
    perf=show(list(r.values()),sum(v[1]for v in times))
    perf.update(first_complete_ms=times[0][2],hourly_usd=price)
    keys=set(BRANCHES)|{'copy'}
    duration=sum(v[1]for k,v in tm.items()if k.startswith(f'{i}_{p}-{mode}_') and k.split('_')[2]in keys)
    perf['sessions']=show([v for (k,u),v in r.items()if k in keys],duration)
    perf['sessions']['usd_per_1000_passed_paths']=round(price*duration/3.6/success,6)if success else None
    return perf
def load(i,p):
    out={}
    for mode in MODES:
        mid=f'{p}-{mode}'
        src=rows(P(f'logs/m{i}-{mid}.jsonl'))
        found={(key,uid):[uid,*row]for m,key,uid,*row in src if m==mid}
        assert len(found)==len(src)=={'2.9':8300,'core':1630}.get(mode,3050)
        for row in found.values():
            assert row[1]in ('stop','length','missing','error')
            assert (row[1] in ('stop','length'))==isinstance(row[2],str)
        out[mode]=found
    return out
def replay(out,p):
    # Exercise the exact driver on logged replies, never making a model request.
    observed=set()
    def check(mid,k,s,items):
        mode=mid.split('-',1)[1]
        vals=[]
        for item in items:
            name=(mode,k,item[0])
            assert name not in observed
            observed.add(name)
            v=out[mode][k,item[0]]
            assert any(x is None for x in item)==(v[1]=='missing')
            vals.append(v)
        return vals
    conduct(read('prompts.json'),dict.fromkeys((*MODES,'ru'),''),[p],check)
    assert len(observed)==19080
def report(keys):
    times={}
    for f in sorted(P('logs').glob('*-time.json')):
        t=read(f)
        assert not times.keys()&t.keys()
        times.update(t)
    journal=dict(tasks=TASK,groups=GROUP,models=NAMES,modes=list(MODES),runs=[])
    extra=[]
    for i,p in keys:
        out=load(i,p)
        replay(out,p)
        for mode in MODES:
            run,transfer=score(i,p,mode,out);journal['runs'].append(run)
            v={k:run[k] for k in ('model','pass','mode','summary')}
            v.update(transfer=transfer,performance=perf(i,p,mode,out[mode],times,run['summary']['paths']))
            if mode=='2.9':
                v.update(probes=probes(p,out[mode]),regression=regression(i,p,out[mode]))
            extra.append(v)
    return journal,dict(version='2.9',models=NAMES,runs=extra,lock=sha(lock()),journal=sha(wire(journal)+b'\n'))
def main():
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument('--write',action='store_true')
    ap.add_argument('--preview',action='store_true')
    ap.add_argument('--out',type=P)
    args=ap.parse_args()
    assert P('lock.json').read_bytes()==lock()
    assert scores()==read('pilot/results.json')
    keys=[(i,p)for i in range(4)for p in (1,2,3)if not args.preview or all(P(f'logs/m{i}-{p}-{m}.jsonl').exists()for m in MODES)]
    assert keys
    j,s=report(keys)
    for x in j['runs']:print(x['model'],x['pass'],x['mode'],*[x['summary'][k]for k in ('tasks','paths','groups','pairs')])
    data=wire(s)+b'\n'
    if not args.preview:
        if args.write:P('summary.json').write_bytes(data)
        assert P('summary.json').read_bytes()==data
    if args.out:
        args.out.mkdir(exist_ok=True,parents=True)
        (args.out/'summary-29.json').write_bytes(data)
        b=wire(j)+b'\n'
        (args.out/'reading-29.json').write_bytes(b)
        (args.out/'reading-29.json.gz.bin').write_bytes(gzip.compress(b,compresslevel=9,mtime=0))
    print('Checked',len(keys)*19080,'positions',s['journal'])
if __name__=='__main__':main()
