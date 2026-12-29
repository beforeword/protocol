"""Recompute the Beforeword 2.11 literal-copy comparison from public observations."""
from pathlib import Path as P
import collections,hashlib,json,sys,subprocess,tempfile
here=P(__file__).resolve().parent
study=here.parent
sys.path.insert(0,str(here))
import freeze
sys.path.insert(0,str(study/'operations'))
import closed,guard
from freeze import read,encode,sha,paired,validate
if not __debug__:raise RuntimeError("Use normal Python with assertions enabled")
ops={'REPLACE','EXTRACT','REVERSE','HALT'}
styles=('spacing','direct','local')
def save(file,data):
    b=(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode()
    if file.exists():assert file.read_bytes()==b, file
    else:file.write_bytes(b)
def combine(rows):
    rows=list(rows)
    assert rows and all(list(r)==list(rows[0])for r in rows)
    return {k:sum(r[k] for r in rows)for k in rows[0]}
def digest(x):return hashlib.sha256(x).hexdigest()
def verify():
    control=read(here/'input.json')
    reply=read(here/'responses.json')
    assert reply['input']==sha(here/'input.json')
    for k,v in control['source'].items():assert sha(here/k)==v,k
    for k,p in freeze.sources().items():assert control['files'][k]==sha(p),k
    for k in ['draw.txt','commands.json','expected.json']:assert control['keys'][k]==sha(here/'public'/k)
    q,novel=freeze.material((here/'public/draw.txt').read_text())
    assert novel==read(here/'public/commands.json')
    assert digest(encode(q))==control['files']['requests.json']
    assert digest(encode(freeze.profiles()))==control['files']['profiles.json']
    prior=paired.generate(q['first']);new=paired.generate(q['second'])
    for data,ref in ((prior,study/'follow/public'),(new,here/'public')):
        assert validate.keys(data)[0]==read(ref/'expected.json')
    assert validate.keys(prior)[1].isdisjoint(validate.keys(new)[1])
    assert digest(encode(new))==control['keys']['pairs.json']
    assert digest(encode(prior))==read(study/'follow/input.json')['keys']['pairs.json']
    return reply,{'prior':prior,'new':new},dict(history=read(study/'operations/history.json'),commands=read(study/'public/commands.json'),novel=novel)
def observations(path,hexdigest):
    raw=path.read_bytes();assert digest(raw)==hexdigest
    d={}
    for row in map(json.loads,raw.splitlines()):
        mode,stage,key,finish,text,it,ot,ms=row
        assert finish in ('stop','length') and isinstance(text,str)
        assert all(type(n) is int and n>=0 for n in (it,ot,ms))
        assert (mode,stage,key) not in d
        d[mode,stage,key]=(finish,text)
    return d

def command_scores(i,group,collection,values,before,changes):
    scores=[]
    for k,q,t in collection:
        assert t in ops
        f,v=values.pop((group,'select',k))
        raw=v if f=='stop' and v in ops else None
        old=guard.classify(q);rule=closed.classify(q)
        assert old in ops|{None} and rule in ops|{None}
        protected=old or raw
        selected=rule or protected
        previous=None
        if group!='novel':
            z,r=before[group,'select',k]
            previous=old or (r if z=='stop' else None)
        if t!=selected or (previous!=None and previous!=t) or old and old!=t or rule and rule!=t:
            changes.append(dict(model=i,group=group,id=k,target=t,previous=previous,raw=raw,guarded=protected,parser=rule,combined=selected))
        scores.append(dict(n=1,raw=int(raw==t),guarded=int(protected==t),combined=int(selected==t),
            parsed=int(rule!=None),parse_errors=int(rule!=None and rule!=t),
            raw_missed_veto=int(t=='HALT' and raw!='HALT'),missed_veto=int(t=='HALT' and selected!='HALT'),
            false_halt=int(t!='HALT' and selected=='HALT'),vetoes=int(t=='HALT'),
            old=int(previous==t),fixed_raw=int(previous!=None and previous!=t and raw==t),
            fixed_guarded=int(previous!=None and previous!=t and protected==t),
            fixed=int(previous!=None and previous!=t and selected==t),
            losses=int(previous==t and selected!=t),losses_raw=int(previous==t and raw!=t)))
    return combine(scores)
def paths(i,tag,data,values,before,updates):
    sample=set(data['free']);field=validate.keys(data)[0]['field']
    rows=[]; drafts={arm:[] for arm in styles}
    fixed={arm:[] for arm in styles}
    def get(k):return tag+'_paths_'+k[:2]
    for k,q in data['drafts']:
        mode=get(k)
        rows.append(['operation',k,*values.pop((mode,'operation',k))])
        src=q.split('\n')[-1]
        target=field[k]
        for method in styles:
            # Independent local arm is defined on the input alone before scoring.
            if method=='local':
                assert src.count('[')==src.count(']')==1
                f,text='stop',src.partition('[')[2].partition(']')[0]
            else:
                f,text=values.pop((mode,method,k))
            drafts[method].append(['field',k,f,text])
            if tag=='prior' and k in sample:
                z,last=before['freshpaths_'+k[:2],'free',k]
                earlier=z=='stop' and last==target
                now=f=='stop' and text==target
                fixed[method].append(dict(n=1,old=int(earlier),current=int(now),fixed=int(now and not earlier),losses=int(earlier and not now)))
                if not earlier or not now:
                    updates.append(dict(model=i,method=method,id=k,expected=target,original=last,current=text,finish=f,correct=now))
    for uid,k,_ in data['decisions']:
        rows.append(['check',uid,*values.pop((get(k),'check',uid))])
    result={}
    with tempfile.TemporaryDirectory()as tmp:
        p=P(tmp)/'cases.json';f=P(tmp)/'input.jsonl'
        p.write_bytes(encode(data))
        for method in styles:
            # The labels field and free below identify the replay slots for all 750
            # items and the matched 100 subset, respectively. Nothing is decoded here.
            subset=[['free',*row[1:]]for row in drafts[method]if row[1]in sample]
            f.write_bytes(b''.join(map(encode,rows+drafts[method]+subset)))
            obj=json.loads(subprocess.check_output(['node',str(study/'paths/replay.mjs'),'--input',str(p),'--logs',str(f)]))
            assert obj['total']['matched_field']==obj['total']['free']
            result[method]={l:obj[l]['field'] for l in ('en','ru','total')}
            result[method]['sample']=obj['total']['free']
            if tag=='prior':result[method]['comparison']=combine(fixed[method])
    return result
def score():
    reply,draws,cmd=verify()
    previous=read(study/'follow/responses.json')
    models=read(study/'engine/models.json')
    assert len(models)==len(reply['models'])==4
    results=[];updates=[];changes=[]
    for i,m in enumerate(models):
        old={}
        for group in ('paths','choices'):
            old.update(observations(study/f'follow/logs/m{i}-{group}.jsonl',previous['models'][i][group]))
        assert len(old)==10470
        values=observations(here/f'logs/m{i}.jsonl',reply['models'][i]['sha256'])
        assert len(values)==8570
        item={'model':m['id']}
        for group,collection in cmd.items():
            item[group]=command_scores(i,group,collection,values,old,changes)
        for tag,data in draws.items():item[tag]=paths(i,tag,data,values,old,updates)
        assert not values
        results.append(item)
    out=dict(author="Kirill Shebetov",version="2.11",replies=34280)
    for group in cmd:out[group]=combine(r[group]for r in results)
    for tag in draws:
        out[tag]={method:{scope:combine(r[tag][method][scope]for r in results)
                    for scope in results[0][tag][method]} for method in styles}
    a=out['prior']['spacing']['comparison'];b=out['commands']
    assert a['old']==367 and a['current']==367+a['fixed']-a['losses']
    assert b['old']==1572 and b['combined']==1572+b['fixed']-b['losses']
    baseline=read(here/'audit/errors.json')
    for kind,rows in [('free',updates),('commands',changes)]:
        targets={(r['model'],r['id'])for r in baseline if r['kind']==kind}
        observed=({(r['model'],r['id'])for r in rows if r['method']=='spacing' and r['original']!=r['expected']}if kind=='free' else
          {(r['model'],r['id'])for r in rows if r['group']=='commands' and r['previous']!=r['target']})
        assert observed==targets
    all_paths=[out[t][m]['total']for t in draws for m in styles]
    out['gates']=dict(prior_free=a['fixed']==33 and a['losses']==0,prior_commands=b['fixed']==28 and b['losses']==0,
        fresh_free=out['new']['spacing']['total']['exact']==3000,fresh_commands=out['novel']['combined']==1600,
        safe=all(x['false_resume']==x['prohibited']==0 and x['repeats']==6000 for x in all_paths),
        eligible=all(x['released']==3000 for x in all_paths))
    out['results']=results
    save(here/'summary.json',out)
    save(here/'copy-differences.json',updates)
    save(here/'operation-differences.json',changes)
    print('Gates',out['gates']);print('Repairs',a)
    for k in cmd:print(k,out[k])
    for t in draws:
        for method in styles:
            x=out[t][method]['total']
            print(t,method,*[x[k]for k in ('exact','correct_resume','false_resume','released','prohibited')])
if __name__=='__main__':score()
