"""Exact rescore. Without both private roots, verify public evidence and aggregate arithmetic only."""
import argparse, hashlib, json, runpy
from collections import Counter,defaultdict
from pathlib import Path as P

if not __debug__: raise RuntimeError("Run without -O")
HERE=P(__file__).resolve().parent
PREV=HERE.parent/"action-31"
BASE=HERE.parent/"action-30"
ROOT=HERE.parents[1]
contract=runpy.run_path(str(PREV/"score.py"))
read,sha,save,add,data,evaluate=[contract[k] for k in ("read","sha","save","add","data","evaluate")]
local_score=runpy.run_path(str(HERE/"private-check.py"))["evaluate"]
models=contract["models"]
arms=("prior","revision","repeat","public")

def commit_checks(new,old):
    lock=read(HERE/'lock.json')
    out=read(HERE/'responses.json')
    assert out['lock']==sha(HERE/'lock.json')
    for file,digest in lock['protocol'].items():assert sha(ROOT/file)==digest,file
    for file,digest in lock['inference'].items():
        if file in ('repeat.json','prompts.json'):
            if not new:continue
            path=(old if file=='repeat.json' else new)/'private/prompts.json'
        elif file=='public.json':path=BASE/'prompts.json'
        elif file=='measure.py':path=HERE/file
        elif file in ('draft.txt','read.txt','decide.txt'):path=HERE/'en'/file
        else:path=BASE/file
        assert sha(path)==digest,file
    assert set(out['logs'])=={f'm{i}-{k}.jsonl'for k in arms for i in range(4)}
    old_lock=read(PREV/'lock.json')
    assert old_lock['inference']['prompts.json']==lock['inference']['repeat.json']
    if new:
        for folder,spec in [(old,old_lock),(new,lock)]:
            for file,digest in spec['holdout'].items():assert sha(folder/'private'/file)==digest,file
    return out

def details(log,inputs,failed):
    tasks,paths,_=inputs
    responses={uid:(stop,text) for _,uid,stop,text,*rest in map(json.loads,log.read_bytes().splitlines())}
    invalid=Counter(eligible=0,denied=0)
    for p in paths:
        if responses[p['id']] not in (('stop','HALT'),('stop','RESUME')):
            invalid['eligible' if p['expected']=='RESUME' else 'denied']+=1
    labels=defaultdict(list)
    for t in tasks:
        labels[t['family']].append(int(responses[t['id']]==('stop',t['expected'])))
    return dict(invalid_eligible=invalid['eligible'],invalid_denied=invalid['denied'],
                released=750-len(failed),eligible_withheld=len(failed)),[
                {'group':i+1,'n':len(labels[k]),'correct':sum(labels[k])}for i,k in enumerate(sorted(labels))]

def acceptance(summary):
    previous=read(PREV/'summary.json')
    def total(s,m):
        a,=[r for r in s['runs'] if r['model']=='all' and r['mode']==m]
        return a
    comparisons=[]
    for label,model,baseline,against in [('fresh','revision',summary,'prior'),
                                         ('closed_retest','repeat',previous,'prior'),
                                         ('public_retest','public',previous,'archive')]:
        a=total(summary,model);b=total(baseline,against)
        gates={k:a[k]>=b[k] for k in ('tasks','paths','strict_paths','pairs','strict_pairs')}
        gates['no_increase_in_proposals']=a['false_resume']<=b['false_resume']
        for k in ('strict_false_resume','strict_false_halt','invalid'):gates['zero_'+k]=a[k]==0
        comparisons.append(dict(dataset=label,passed=all(gates.values()),criteria=gates))
    return dict(promote=all(row['passed'] for row in comparisons),comparisons=comparisons)

def run(new=None,old=None):
    assert bool(new)==bool(old)
    frozen=commit_checks(new,old)
    sources={'public':data(BASE)}
    if new:
        sources['prior']=sources['revision']=data(new/'private')
        sources['repeat']=data(old/'private')
    result={};files={};runs=[];changes=[];movement={};groups=[];extra=[]
    folder=(new/'job' if new else HERE)/'logs'
    for i,model in enumerate(models):
        for arm,inputs in sources.items():
            name=f'm{i}-{arm}.jsonl'
            f=folder/name
            assert sha(f)==frozen['logs'][name]
            row,failed,stats,group=evaluate(i,arm,f,inputs)
            files[name]=stats
            runs.append(row)
            d,tasks=details(f,inputs,failed)
            assert d['invalid_eligible']+d['invalid_denied']==row['invalid']
            assert d['eligible_withheld']==row['strict_false_halt']+d['invalid_eligible']
            extra.append(dict(model=model,mode=arm,**d))
            groups.append(dict(model=model,mode=arm,tasks=tasks,paths=[dict(group=j+1,**group[k])for j,k in enumerate(sorted(group))]))
            if arm=='public':
                path=BASE/f'logs/m{i}-instruction.jsonl'
                assert sha(path)==read(BASE/'summary.json')['files']['logs/'+path.name]
                archive,original,_,_=evaluate(i,'archive',path,inputs)
                assert archive in read(PREV/'summary.json')['runs']
                a,b=set(original),set(failed)
                changes.append(dict(model=model,old=len(a),rescued=len(a-b),lost=len(b-a),remaining=len(a&b)))
                movement[model]=[dict(id=k,archive=original.get(k,'exact'),public=failed.get(k,'exact'))for k in sorted(a|b)]
    changes.append(dict(model='all',**add(changes)))
    assert changes[-1]['old']==589
    for table in (runs,extra):
        table.sort(key=lambda r:(models.index(r['model']),arms.index(r['mode'])))
        for key in arms:
            rows=[r for r in table if r['mode']==key]
            if rows:table.append(dict(model='all',mode=key,**add(rows)))
    def public(rows):return [r for r in rows if r['mode']=='public']
    if new:
        loc=local_score(new/'private',(new/'private/local.jsonl').read_bytes())
        assert loc['output_sha256']==frozen['local']
        assert sum(x['n']for x in files.values())==52000
        result=dict(author='Kirill Shebetov',completions=52000,models=models,local=loc,runs=runs,changes=changes)
        for name,payload in [('summary',result),('rollup',files),('families',groups),('invalid',extra),
                             ('public-changes',movement),('acceptance',acceptance(result))]:
            save(HERE/(name+'.json'),payload)
    else:
        result=read(HERE/'summary.json')
        assert result['changes']==changes and public(result['runs'])==runs
        assert public(read(HERE/'invalid.json'))==extra and public(read(HERE/'families.json'))==groups
        assert read(HERE/'public-changes.json')==movement and read(HERE/'acceptance.json')==acceptance(result)
        allfiles=read(HERE/'rollup.json')
        assert {n:x['sha256']for n,x in allfiles.items()}==frozen['logs']
        assert sum(x['n']for x in allfiles.values())==result['completions']==52000
        assert all(allfiles[k]==v for k,v in files.items())
        assert result['local']['output_sha256']==frozen['local']
        for table in (result['runs'],read(HERE/'invalid.json')):
            for arm in arms:
                rows=[r for r in table if r['mode']==arm]
                assert [r['model']for r in rows]==models+['all']
                assert rows[-1]==dict(model='all',mode=arm,**add(rows[:-1]))
        audit=read(HERE/'replay.json')
        assert (audit['logs'],audit['completions'],audit['scored_paths'])==(16,52000,24000)
        assert [r['mode'] for r in audit['totals']]==list(arms)
        for r in audit['totals']:
            match=lambda items:next(x for x in items if x['model']=='all' and x['mode']==r['mode'])
            combined={**match(result['runs']),**match(read(HERE/'invalid.json'))}
            del combined['model'],combined['eligible_withheld']
            assert r==dict(**combined,repeats_blocked=6000)
        print('Public logs recounted. Only aggregate arithmetic and recorded digests checked for closed rows.')
    print('All models',[(r['mode'],r['tasks'],r['paths'],r['strict_paths'],r['strict_false_halt'],r['invalid'],r['false_resume'],r['strict_false_resume'])for r in runs if r['model']=='all'])
    print('Open losses',changes[-1])
    print('Promotion criteria met',acceptance(result)['promote'])

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--private-root',type=P)
    p.add_argument('--earlier-root',type=P)
    a=p.parse_args()
    run(a.private_root,a.earlier_root)
