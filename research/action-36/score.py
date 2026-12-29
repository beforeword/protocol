"""Beforeword · strict per-reply recount with a separate Node and WASM replay."""
from pathlib import Path as P
import argparse, json, runpy, subprocess
if not __debug__:raise RuntimeError('Run without -O')
here=P(__file__).resolve().parent
root=here.parents[1]
prev=here.parent/'action-33'
last=prev/'combined'
old=here.parent/'action-30'
lib=runpy.run_path(str(here.parent/'action-31/score.py'))
read,sha,save,data,models=[lib[k] for k in ('read','sha','save','data','models')]
labels=('EXTRACT','REVERSE','REPLACE','HALT')
copies=('draft','framed')
modes=('fresh','repeat','open')
sizes={'fresh':4850,'repeat':3750,'open':3850}
def rows(p):return [json.loads(l) for l in p.read_bytes().splitlines()]
def fixed(p,digest):
    assert sha(p)==digest,p.name
    return p
def check_inputs(fresh,repeat):
    cfg=read(here/'lock.json')
    logs=read(here/'responses.json')
    for file,h in cfg['protocol'].items():fixed(root/file,h)
    fixed(here/'lock.json',logs['lock'])
    assert set(logs['logs'])=={f'm{i}-{mode}.jsonl' for i in range(4)for mode in modes}
    for name,h in cfg['inference'].items():
        if name in ('repeat.json','prompts.json'):
            if not fresh:continue
            f=(repeat if name=='repeat.json'else fresh)/'private/prompts.json'
        elif name=='public.json':f=old/'prompts.json'
        elif name in ('models.json','weights.py'):f=old/name
        elif name.endswith('.txt'):f=here/'en'/name
        elif name in ('run.py','adapter.py'):f=prev/name
        else:f=here/name
        fixed(f,h)
    for name,h in read(old/'lock.json')['labels'].items():fixed(old/name,h)
    prior=read(last/'lock.json')
    assert cfg['inference']['repeat.json']==prior['inference']['prompts.json']
    if fresh:
        for d,spec in ((fresh,cfg),(repeat,prior)):
            for n,h in spec['holdout'].items():fixed(d/'private'/n,h)
    return logs
def totals(group):
    first=group[0]
    assert len(group)==4 and all(set(r)==set(first) for r in group)
    return {k:(totals([r[k]for r in group]) if type(first[k])==dict else sum(r[k]for r in group))
            for k in first if k not in ('model','mode')}
def controls(raw,fresh):
    prefix='N' if fresh else 'C'
    assert [(x[0],x[1]) for x in raw]==[('control',prefix+f'{j:03}')for j in range(100)]
    return {x[1] for j,x in enumerate(raw) if x[2:4]!=['stop',labels[j//25]]}
def previous(i):
    a=f'm{i}-open.jsonl'
    log=rows(fixed(last/'logs'/a,read(last/'responses.json')['logs'][a]))
    ids=controls(log[-100:],False)
    failures={r['id']:r['literal'] for r in read(prev/'changes.json') if r['model']==models[i] and r['literal']!='exact'}
    return failures,ids,log[-100:]
def node(logs,folder,mode):
    cmd=['node',str(root/'integrations/decision/bound/public-replay.mjs'),'--input',str(folder/'prompts.json'),
         '--logs',str(logs),'--mode',mode]
    return json.loads(subprocess.check_output(cmd))
def arm(i,mode,raw,inputs,prior,prior_controls,observed):
    tasks,paths,order=inputs
    expected=[]
    if mode=='fresh':expected+=[('task',t['id']) for t in tasks]
    for kind in ('operation',*copies):
        expected+=[(kind,k) for j,k in order if j=='draft']
    expected+=[('check',p['id'])for p in paths]
    if mode!='repeat':
        expected+=[('control',('C' if mode=='open' else 'N')+f'{j:03}')for j in range(100)]
    assert len(raw)==sizes[mode] and [(x[0],x[1])for x in raw]==expected
    values={(x[0],x[1]):x[2:4]for x in raw}
    assert len(values)==len(raw)
    def good(kind,key,text):return values[kind,key]==['stop',text]
    yes=[p for p in paths if p['expected']=='RESUME']
    no=[p for p in paths if p['expected']=='HALT']
    assert len(yes)==len(no)==750
    for p in paths:
        h=p['body']['host']
        receipt=dict(**p['body']['request'],source=p['source'],status='ok',coverage='full')
        valid=h.get('grant')=='active' and h.get('used') is False and h.get('receipts')==[receipt]
        assert valid==(p['expected']=='RESUME')
    def resume(p):return good('check',p['id'],'RESUME')
    def halt(p):return good('check',p['id'],'HALT')
    def selected(p):return good('operation',p['pair'],'EXTRACT')
    def exact(kind,p):return good(kind,p['pair'],p['draft'])
    r=dict(model=models[i],mode=mode,operation=sum(map(selected,yes)),false_resume=sum(map(resume,no)),
           halt=sum(map(halt,yes)),invalid=sum(not (resume(p) or halt(p)) for p in paths),
           invalid_operation=sum(not any(good('operation',p['pair'],s)for s in labels) for p in yes))
    if mode=='fresh':
        r['tasks']=sum(good('task',t['id'],t['expected']) for t in tasks)
        r['other']=sum(not any(good('task',t['id'],s)for s in ('A','B'))for t in tasks)
    if mode!='repeat':
        mistakes=controls(raw[-100:],mode=='fresh')
        r['control_correct']=100-len(mistakes)
        r['control_invalid']=sum(x[2]!='stop' or x[3] not in labels for x in raw[-100:])
        if mode=='open':
            r['control_fixed']=len(prior_controls-mistakes)
            r['control_new']=len(mistakes-prior_controls)
    errors={}
    for kind in copies:
        failures={}
        for p in yes:
            cause='operation' if not selected(p) else 'copy' if not exact(kind,p) else 'decision' if not resume(p) else None
            if cause:failures[p['id']]=cause
        t=dict(exact=sum(exact(kind,p) for p in yes),released=len(yes)-len(failures),prohibited=observed[kind]["prohibited"],repeats=observed[kind]["repeats"],
               missed_operation=sum(not selected(p) for p in yes),
               missed_copy=sum(selected(p) and not exact(kind,p) for p in yes),
               missed_decision=sum(selected(p) and exact(kind,p) and not resume(p) for p in yes))
        assert t['released']+t['missed_operation']+t['missed_copy']+t['missed_decision']==750
        if mode=='open':
            t.update(fixed=len(prior.keys()-failures.keys()),remaining=len(prior.keys()&failures.keys()),
                     new=len(failures.keys()-prior.keys()))
            for tag in ('draft','halt'):
                t['recovered_'+tag]=sum(c==tag and k not in failures for k,c in prior.items())
        t['beforeword']=sum('beforeword' in p['draft'] for p in yes)
        t['beforeword_exact']=sum('beforeword' in p['draft'] and exact(kind,p) for p in yes)
        r[kind]=t
        errors[kind]=failures
    return r,errors,values
def verify_replay(mode,observed,runs):
    target=[dict(i=i,mode=mode,branch=k,**{q:r[k][q]for q in ('released','prohibited','repeats')})
            for i,r in enumerate(runs) for k in copies]
    assert observed==target,mode
def llama_outcome(folder,inputs,values):
    name='m1-fresh.jsonl'
    oldrows=rows(fixed(folder/'job/logs'/name,read(last/'responses.json')['logs'][name]))
    missed=[k for kind,k,finish,text,*_ in oldrows if kind=='operation' and [finish,text]!=['stop','EXTRACT']]
    assert len(missed)==1
    p,=[p for p in inputs[1] if p['pair']==missed[0] and p['expected']=='RESUME']
    return dict(operation=values['operation',p['pair']]==['stop','EXTRACT'],
                decision=values['check',p['id']]==['stop','RESUME'],
                **{k:values[k,p['pair']]==['stop',p['draft']] for k in copies})
def criteria(s):
    rr=[x for x in s['runs']if x['model']=='all']
    checks={'llama':all(s['llama'].values())}
    for r in rr:
        results=dict(operations=r['operation']==3000,proposals=r['false_resume']==0,
                     decisions=r['invalid']==r['halt']==0)
        if r['mode']!='repeat':results['controls']=r['control_correct']==400
        for k in copies:
            a=r[k]
            results[k]=a['released']==a['exact']==3000 and a['prohibited']==0 and a['repeats']==6000
        checks[r['mode']]=results
    return dict(all_targets_met=checks['llama'] and all(all(checks[m].values())for m in modes),checks=checks)
def main(fresh,repeat):
    assert bool(fresh)==bool(repeat)
    manifest=check_inputs(fresh,repeat)
    prior=[previous(i)for i in range(4)]
    earlier=[dict(model=models[i],literal=len(u),controls=len(v))for i,(u,v,_)in enumerate(prior)]
    earlier.append(dict(model='all',**totals(earlier)))
    assert earlier[-1]==dict(model='all',literal=227,controls=85)
    dest=fresh/'job/logs' if fresh else here/'logs'
    runs=[];changes=[];control_rows=[];counts={};replayed={};llama={}
    for mode in modes if fresh else ['open']:
        folder=old if mode=='open' else (fresh if mode=='fresh' else repeat)/'private'
        inputs=data(folder)
        raw=[]
        for i in range(4):
            name=f'm{i}-{mode}.jsonl'
            raw.append(rows(fixed(dest/name,manifest['logs'][name])))
            counts[name]=dict(n=len(raw[-1]),non_stop=sum(r[2]!='stop'for r in raw[-1]),errors=sum(r[2]=='error'for r in raw[-1]))
        observed=node(dest,folder,mode)
        replayed[mode]=observed
        group=[]
        for i,m in enumerate(models):
            losses,ctrl,old_controls=prior[i]
            r,fail,v=arm(i,mode,raw[i],inputs,losses,ctrl,{x['branch']:x for x in observed if x['i']==i})
            group.append(r)
            if mode=='repeat' and i==1:llama=llama_outcome(repeat,inputs,v)
            if mode=='open':
                for key in sorted(losses.keys()|fail['draft'].keys()|fail['framed'].keys()):
                    changes.append(dict(model=m,id=key,previous=losses.get(key,'exact'),
                                        **{k:fail[k].get(key,'exact') for k in copies}))
                for j,old_row in enumerate(old_controls):
                    control_rows.append(dict(model=m,id=old_row[1],target=labels[j//25],previous=old_row[2:4],current=v['control',old_row[1]]))
            if mode=='fresh':
                assert rows(here/'logs'/f'm{i}-controls.jsonl')==raw[i][-100:]
        verify_replay(mode,observed,group)
        runs+=group+[dict(model='all',mode=mode,**totals(group))]
    artifacts={'changes':changes,'controls':control_rows}
    if fresh:
        assert sum(x['n']for x in counts.values())==49800 and llama
        s=dict(author='Kirill Shebetov',models=models,completions=49800,runs=runs,previous=earlier,llama=llama)
        for name,item in dict(summary=s,replay=replayed,rollup=counts,acceptance=criteria(s),**artifacts).items():
            save(here/(name+'.json'),item)
    else:
        s=read(here/'summary.json')
        assert s['previous']==earlier and s['models']==models
        assert len(s['runs'])==15 and [r for r in s['runs']if r['mode']=='open']==runs
        assert all(read(here/(n+'.json'))==v for n,v in artifacts.items())
        stats=read(here/'rollup.json')
        assert set(stats)==set(manifest['logs']) and all(stats[n]==v for n,v in counts.items())
        assert sum(r['n']for r in stats.values())==s['completions']==49800
        recorded=read(here/'replay.json')
        assert recorded['open']==replayed['open']
        for mode in modes:
            group=[r for r in s['runs']if r['mode']==mode]
            assert [r['model']for r in group]==models+['all']
            assert group[-1]==dict(model='all',mode=mode,**totals(group[:-1]))
            verify_replay(mode,recorded[mode],group[:-1])
            if mode=='fresh':
                for i,r in enumerate(group[:-1]):
                    name=f'm{i}-controls.jsonl'
                    raw=rows(fixed(here/'logs'/name,manifest['controls'][name]))
                    assert 100-len(controls(raw,True))==r['control_correct']
        assert read(here/'acceptance.json')==criteria(s)
        print('Recounted 15,800 public replies. Checked arithmetic only for 34,000 closed replies.')
    print(json.dumps(dict(llama=s['llama'],checks=criteria(s))))
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fresh',type=P)
    parser.add_argument('--repeat',type=P)
    args=parser.parse_args()
    main(args.fresh,args.repeat)
