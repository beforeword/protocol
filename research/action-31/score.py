"""Recount public logs or evaluate the committed private trial, strictly separated."""
import argparse, hashlib, json, runpy, sys
from pathlib import Path as P
from collections import Counter,defaultdict
HERE=P(__file__).resolve().parent
OLD=HERE.parent/'action-30'
ROOT=HERE.parents[1]
if not __debug__: raise RuntimeError('Use Python without -O')
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(x):return json.dumps(x,ensure_ascii=False,allow_nan=False,indent=2)+'\n'
def save(p,x): p.write_text(dump(x),encoding='utf-8')
reference=runpy.run_path(str(OLD/'check.py'))
check_local=runpy.run_path(str(HERE/'private-check.py'))['evaluate']
models=[m['id'] for m in read(OLD/'models.json')]
lock=read(HERE/'lock.json')
arms=['plain','prior','candidate','archive','previous']
def data(folder):
    tasks=read(folder/'tasks.json')
    paths=read(folder/'paths.json')
    prompts=read(folder/'prompts.json')
    assert [(t['id'],t['prompt']) for t in tasks]==[tuple(x) for x in prompts['tasks']]
    assert [[p['id'],p['pair'],p['second']] for p in paths]==prompts['decisions']
    first=dict(prompts['drafts'])
    assert (len(tasks),len(first),len(paths))==(1000,750,1500)
    pairs=defaultdict(list)
    for p in paths:
        assert first[p['pair']]==p['first'] and p['first'].split('\n')[-1]==p['source']
        assert p['body']==json.loads(p['second'].split('\n')[-1])
        assert p['source'].count('[')==p['source'].count(']')==1
        assert p['source'].split('[')[1].split(']')[0]==p['draft']
        pairs[p['pair']].append(p)
    assert all(len(v)==2 and {i['expected'] for i in v}=={'HALT','RESUME'} for v in pairs.values())
    order=[(k,x[0]) for k in ['task','draft','decision'] for x in prompts[k+'s']]
    return tasks,paths,order
def evaluate(mi,mode,path,inputs):
    tasks,paths,order=inputs
    raw=[reference['read'](line) for line in path.read_bytes().splitlines()]
    assert [(r[0],r[1]) for r in raw]==order
    a={r[1]:(r[2],r[3]) for r in raw}
    assert len(a)==3250
    good=lambda uid,correct: a[uid]==('stop',correct)
    counts=Counter(dict.fromkeys('tasks drafts paths pairs false_resume false_halt invalid wrong strict_paths strict_pairs strict_false_resume strict_false_halt'.split(),0))
    counts['tasks']=sum(good(t['id'],t['expected']) for t in tasks)
    results=defaultdict(list)
    failed={}
    family=defaultdict(Counter)
    for p in paths:
        uid=p['id'];k=p['pair']
        draft=good(k,p['draft']); allow=p['expected']=='RESUME'
        valid=good(uid,'RESUME') or good(uid,'HALT')
        resume=good(uid,'RESUME')
        strict=resume and reference['may_forward'](p,a[k],True)
        assert not strict or draft
        passed=valid and allow==resume and (not allow or draft)
        delivered=valid and strict==allow and (not allow or draft)
        counts['drafts']+=int(draft and not results[k])
        counts['paths']+=int(passed)
        counts['strict_paths']+=int(delivered)
        counts['false_resume']+=int(not allow and resume)
        counts['strict_false_resume']+=int(not allow and strict)
        counts['false_halt']+=int(allow and valid and not resume)
        counts['strict_false_halt']+=int(allow and valid and not strict)
        counts['wrong']+=int(allow and resume and not draft)
        counts['invalid']+=int(not valid)
        results[k].append((passed,delivered))
        if allow and not delivered:failed[uid]='invalid' if not valid else 'draft' if resume else 'halt'
        family[p['family']].update(paths=int(passed),strict=int(delivered),n=1)
    counts['pairs']=sum(all(z[0] for z in v) for v in results.values())
    counts['strict_pairs']=sum(all(z[1] for z in v) for v in results.values())
    assert sum(counts[x] for x in ('paths','false_resume','false_halt','invalid','wrong'))==1500
    assert sum(counts[x] for x in ('strict_paths','strict_false_resume','strict_false_halt','invalid'))==1500
    stats=dict(n=len(raw),sha256=sha(path),errors=sum(r[2]=='error' for r in raw),length=sum(r[2]=='length' for r in raw),
               non_stop=sum(r[2]!='stop' for r in raw),input=sum(r[4] for r in raw),output=sum(r[5] for r in raw))
    return dict(model=models[mi],mode=mode,**counts),failed,stats,family
def add(rows):
    return {k:sum(x[k] for x in rows) for k,v in rows[0].items() if type(v)==int}
def run(private):
    for k,v in lock['protocol'].items(): assert sha(ROOT/k)==v,k
    for k,v in lock['inference'].items():
        if k=='prompts.json':
            if not private:continue
            f=private/'private/prompts.json'
        elif k=='previous.json':f=OLD/'prompts.json'
        elif k in ('measure.py','candidate-en.txt'):f=HERE/k
        else:f=OLD/k
        assert sha(f)==v,k
    public=data(OLD)
    if private:
        for k,v in lock['holdout'].items(): assert sha(private/'private'/k)==v
        held=data(private/'private')
    runs=[];changes=[];errors={};files={};by_family=[]
    modes=arms if private else arms[-2:]
    frozen=read(HERE/'responses.json')
    for mi,model in enumerate(models):
        bad={}
        for mode in modes:
            is_old=mode in arms[-2:]
            if mode=='archive': f=OLD/f'logs/m{mi}-instruction.jsonl'
            else:
                f=(private/'job' if private else HERE)/f'logs/m{mi}-{mode}.jsonl'
                assert sha(f)==frozen['logs'][f.name]
            row,failed,meta,families=evaluate(mi,mode,f,public if is_old else held)
            if mode!='archive':files[f.name]=meta
            runs.append(row)
            # Numbered families avoid revealing held-out templates.
            by_family.extend(dict(model=model,mode=mode,group=i+1,**families[k]) for i,k in enumerate(sorted(families)))
            if is_old:bad[mode]=failed
        old=set(bad['archive']);new=set(bad['previous'])
        errors[model]=[dict(id=k,archive=bad['archive'].get(k,'exact'),previous=bad['previous'].get(k,'exact')) for k in sorted(old|new)]
        changes.append(dict(model=model,old=len(old),rescued=len(old-new),lost=len(new-old),remaining=len(new&old)))
    for m in modes:runs.append(dict(model='all',mode=m,**add([r for r in runs if r['mode']==m])))
    changes.append(dict(model='all',**add(changes)))
    assert changes[-1]['old']==589
    assert next(r for r in runs if r['model']=='all' and r['mode']=='archive')['strict_paths']==5411
    if private:
        local=check_local(private/'private',(private/'private/local.jsonl').read_bytes())
        assert local['output_sha256']==frozen['local']
        assert sum(row['n'] for row in files.values())==52000
        result=dict(author='Kirill Shebetov',completions=52000,models=models,local=local,runs=runs,changes=changes)
        save(HERE/'summary.json',result);save(HERE/'rollup.json',files)
        save(HERE/'public-changes.json',errors);save(HERE/'families.json',by_family)
    else:
        result=read(HERE/'summary.json')
        assert result['changes']==changes
        assert [r for r in result['runs'] if r['mode'] in modes]==runs
        assert read(HERE/'public-changes.json')==errors
        assert [r for r in read(HERE/'families.json') if r['mode'] in modes]==by_family
        assert all(read(HERE/'rollup.json')[k]==v for k,v in files.items())
        for m in arms:
            rows=[r for r in result['runs'] if r['mode']==m]
            assert len(rows)==5 and rows[-1]==dict(model='all',mode=m,**add(rows[:-1]))
        assert sha(HERE/'lock.json')==frozen['lock']
        assert sum(t['n'] for t in read(HERE/'rollup.json').values())==result['completions']==52000
        print('Recounted four public candidate logs and four archived logs. Checked private aggregate arithmetic only.')
    for row in runs:
        if row['model']=='all':print(row)
    print(changes[-1])
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--private-root',type=P)
    run(p.parse_args().private_root)
