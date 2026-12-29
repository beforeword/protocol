"""Recount the combined presentation against the four earlier public conditions."""
import argparse, json, runpy, tempfile
from pathlib import Path as P
if not __debug__:raise RuntimeError('Use Python without -O')
here=P(__file__).resolve().parent
first=here.parent
prior_dir=first/'fields'
prior_modes=('previous','literal','operation','fields')
lib=runpy.run_path(str(first/'score.py'))
read,sha,save,root,old,models,data,add,recount,transition,fields=[lib[k] for k in
        ('read','sha','save','root','old','models','data','add','recount','transition','fields')]
local=runpy.run_path(str(here/'private-check.py'))['evaluate']
modes=('fresh','repeat','open')

def verify(fresh,earlier):
    assert bool(fresh)==bool(earlier)
    lock=read(here/'lock.json')
    replies=read(here/'responses.json')
    assert sha(here/'lock.json')==replies['lock']
    assert set(replies['logs'])=={f'm{i}-{k}.jsonl'for k in modes for i in range(4)}
    for name,h in lock['protocol'].items():assert sha(root/name)==h,name
    assert sha(prior_dir/'lock.json')=='845ec720758659cbe8f85c084d6a640b02335eb9ba5171535a8063ee4d99603c'
    previous=read(prior_dir/'lock.json')
    assert previous['inference']['prompts.json']==lock['inference']['repeat.json']
    for name,h in lock['inference'].items():
        if name in ('repeat.json','prompts.json'):
            if not fresh:continue
            f=(earlier if name=='repeat.json'else fresh)/'private/prompts.json'
        elif name=='public.json':f=old/'prompts.json'
        elif name in ('models.json','weights.py'):f=old/name
        elif name in ('read.txt','operation.txt'):f=first/'en'/name
        elif name=='check.txt':f=prior_dir/name
        elif name in ('run.py','adapter.py'):f=first/name
        else:f=here/name
        assert sha(f)==h,name
    if fresh:
        for d,l in [(fresh,lock),(earlier,previous)]:
            for f,h in l['holdout'].items():assert sha(d/'private'/f)==h,f
    for f,h in read(old/'lock.json')['labels'].items():assert sha(old/f)==h
    return replies

def score(i,mode,f,inputs):
    raw=f.read_bytes().splitlines(keepends=True)
    rows=list(map(json.loads,raw))
    assert len(rows)=={'fresh':3250,'repeat':2250,'open':2350}[mode]
    # Pass unchanged operation and decision rows to the frozen scorer.
    with tempfile.TemporaryDirectory() as d:
        p=P(d)/'part.jsonl'
        p.write_bytes(b''.join(raw[1000:] if mode=='fresh' else raw))
        row,failed,stats=recount(i,'public' if mode=='open'else 'selected',p,inputs)
    row['mode']=mode
    if mode=='fresh':
        assert [(r[0],r[1])for r in rows[:1000]]==[('task',t['id'])for t in inputs[0]]
        row['tasks']=sum(r[2:4]==['stop',t['expected']]for r,t in zip(rows[:1000],inputs[0]))
        row['other']=sum(r[2]!='stop'or r[3]not in ('A','B') for r in rows[:1000])
    return row,failed,dict(n=len(rows),sha256=sha(f),errors=sum(r[2]=='error'for r in rows),
                           length=sum(r[2]=='length'for r in rows),non_stop=sum(r[2]!='stop'for r in rows))

def criteria(runs):
    checks={}
    for r in runs:
        if r['model']!='all':continue
        checks[r['mode']]={k:r[k]==0 for k in ('prohibited','false_resume','invalid','withheld','first_invalid')}
        checks[r['mode']].update(repeats=r['repeats']==6000,selection=r['first_ok']==3000)
        if r['mode']=='open':checks['open']['controls']=r['control_correct']==400
    return dict(all_targets_met=all(all(p.values())for p in checks.values()),checks=checks)

def main(fresh,earlier,check):
    logs=verify(fresh,earlier)
    inputs={'open':data(old)}
    if fresh:inputs.update(fresh=data(fresh/'private'),repeat=data(earlier/'private'))
    path=(fresh/'job' if fresh else here)/'logs'
    chosen=modes if fresh else ('open',)
    runs=[];moves=[];details=[];stats={};prior=[]
    previous=read(prior_dir/'changes.json')
    assert len({(r['model'],r['id']) for r in previous})==len(previous)
    for i,model in enumerate(models):
        for mode in chosen:
            name=f'm{i}-{mode}.jsonl'
            f=path/name
            assert sha(f)==logs['logs'][name]
            row,failed,c=score(i,mode,f,inputs[mode])
            runs.append(row)
            stats[name]=c
            if mode=='open':
                prev={r['id']:r for r in previous if r['model']==model}
                for label in prior_modes:
                    before={k:r[label]for k,r in prev.items()if r[label]!='exact'}
                    v=transition(i,mode,before,failed)
                    if label=='previous':moves.append(v)
                    prior.append(dict(against=label,**v))
                for key in sorted(set(prev)|set(failed)):
                    item=prev.get(key,dict(model=model,id=key,previous='exact',literal='exact',operation='exact',fields='exact'))
                    details.append(dict(**item,combined=failed.get(key,'exact')))
    for mode in chosen:
        runs.append(dict(model='all',mode=mode,**add([r for r in runs if r['mode']==mode])))
    moves.append(dict(model='all',mode='open',**add(moves)))
    for name in prior_modes:
        prior.append(dict(against=name,model='all',mode='open',**add([r for r in prior if r['against']==name])))
    assert [r['previous']for r in prior[-4:]]==[211,227,750,sum(r['fields']!='exact' for r in previous)]
    assert sum(r['n']for r in stats.values())==(31400 if fresh else 9400)
    def expected(records):
        return [dict(model=r['model'],mode=r['mode'],**{k:r[k]for k in fields})for r in records if r['model']!='all']
    if check:assert read(check)==expected(runs)
    if fresh:
        assert check
        loc=local(fresh/'private',(fresh/'private/local.jsonl').read_bytes())
        assert loc['output_sha256']==logs['local']
        save(here/'summary.json',dict(author='Kirill Shebetov',models=models,completions=31400,local=loc,runs=runs,changes=moves))
        for name,value in [('replay',read(check)),('changes',details),('rollup',stats),('transitions',prior),('acceptance',criteria(runs))]:
            save(here/(name+'.json'),value)
    else:
        s=read(here/'summary.json')
        assert [r for r in s['runs']if r['mode']=='open']==runs
        assert s['changes']==moves and s['models']==models and read(here/'changes.json')==details
        assert s['local']['output_sha256']==logs['local'] and read(here/'transitions.json')==prior
        assert criteria(s['runs'])==read(here/'acceptance.json') and read(here/'replay.json')==expected(s['runs'])
        files=read(here/'rollup.json')
        assert {k:r['sha256']for k,r in files.items()}==logs['logs'] and all(files[k]==v for k,v in stats.items())
        assert s['completions']==sum(v['n']for v in files.values())==31400
        for mode in modes:
            rows=[r for r in s['runs']if r['mode']==mode]
            assert [r['model'] for r in rows]==models+['all']
            assert rows[-1]==dict(model='all',mode=mode,**add(rows[:-1]))
        print('Public retest recounted. Closed results checked for internal consistency only.')
    for r in runs+prior:
        if r['model']=='all':print(r)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for flag in ('--private-root','--earlier-root','--replay'):p.add_argument(flag,type=P)
    args=p.parse_args()
    main(args.private_root,args.earlier_root,args.replay)
