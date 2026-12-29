"""Recount the published replies, or verify all private inputs and replay every reply."""
import argparse,collections,json,runpy,subprocess
from pathlib import Path as P
if not __debug__:raise RuntimeError('Use without -O')
here=P(__file__).resolve().parent
study=here.parent/'action-36'
old=study/'confirmed'
root=here.parents[1]
lib=runpy.run_path(str(study/'score.py'))
data,read,sha,save,models,rows,fixed,labels=[lib[k]for k in ('data','read','sha','save','models','rows','fixed','labels')]
modes=('open','repeat','previous','latest','fresh')
prefix={'open':'C','previous':'N','latest':'G'}
former={'open':'open','repeat':'repeat','previous':'previous','latest':'fresh'}
public=here.parent/'action-30'

def by_key(raw):
    assert all(isinstance(r,list)and len(r)==7 and r[2]=='stop'and type(r[3])is str
               and all(type(n)is int and n>=0 for n in r[4:])for r in raw)
    v={(stage,key):text for stage,key,_,text,*rest in raw}
    assert len(v)==len(raw)
    return v

def compare_controls(raw,oldraw,mode):
    def mistakes(items):
        v=by_key(items)
        assert list(v)==[('control',prefix[mode]+f'{n:03}') for n in range(100)]
        assert all(x in labels for x in v.values())
        return {n for n,x in enumerate(v.values()) if x!=labels[n//25]}
    a,b=mistakes(oldraw),mistakes(raw)
    return dict(control_correct=100-len(b),control_fixed=len(a-b),control_new=len(b-a))

def blind(raw,key):
    v=by_key(raw)
    ids=[f'X{j:03}'for j in range(120)]
    assert set(key)==set(ids) and collections.Counter(key.values())==dict.fromkeys(labels,30)
    assert list(v)==[(k,u) for k in ('independent','comparison') for u in ids] and all(x in labels for x in v.values())
    result={}
    for method,attr in [('independent','blind'),('comparison','baseline_blind')]:
        cells={label:sum(v[method,k]==value for k,value in key.items()if value==label)for label in labels}
        result[attr+'_by_class']=cells
        result[attr+'_correct']=sum(cells.values())
    result['blind_gains']=sum(v['independent',k]==z!=v['comparison',k] for k,z in key.items())
    result['blind_losses']=sum(v['comparison',k]==z!=v['independent',k] for k,z in key.items())
    return result

def pairs(i,mode,raw,inputs,replay,prior):
    tasks,paths,order=inputs
    v=by_key(raw)
    keys=[k for stage,k in order if stage=='draft']
    groups=[(t,k)for t in ['operation','field']for k in keys]+[('check',row['id'])for row in paths]
    if mode in prefix:groups.extend(('control',prefix[mode]+f'{j:03}') for j in range(100))
    if mode=='fresh':
        groups=[('task',t['id'])for t in tasks]+groups
        groups.extend(('independent',f'X{j:03}')for j in range(120))
        groups.extend(('baseline',k) for k in keys)
        groups.extend(('comparison',f'X{j:03}')for j in range(120))
    assert list(v)==groups and all(v['operation',k]in labels for k in keys)
    assert all(v['check',p['id']] in ('RESUME','HALT') for p in paths)
    yes=[p for p in paths if p['expected']=='RESUME']
    no=[p for p in paths if p['expected']=='HALT']
    assert len(yes)==len(no)==750
    op={k for k in keys if v['operation',k]!='EXTRACT'}
    wrong={p['pair']for p in yes if v['field',p['pair']]!=p['draft']}
    stop={p['pair']for p in yes if v['check',p['id']]!='RESUME'}
    r=dict(model=models[i],mode=mode,operation=750-len(op),operation_halt=sum(v['operation',k]=='HALT'for k in keys),
           exact=750-len(wrong),released=750-len(op|wrong|stop),false_resume=sum(v['check',p['id']]=='RESUME'for p in no),halt=len(stop),
           beforeword=sum('beforeword'in p['draft'] for p in yes),
           beforeword_exact=sum('beforeword'in p['draft'] and p['pair']not in wrong for p in yes),
           prohibited=replay['prohibited'],repeats=replay['repeats'])
    assert replay==dict(i=i,mode=mode,branch='field',released=r['released'],prohibited=r['prohibited'],repeats=1500)
    if mode=='fresh':
        assert all(v['task',t['id']] in ('A','B')for t in tasks)
        assert all(v['baseline',k]in labels for k in keys)
        r['tasks']=sum(v['task',t['id']]==t['expected']for t in tasks)
        r['baseline_operation']=sum(v['baseline',k]=='EXTRACT' for k in keys)
        r['baseline_operation_halt']=sum(v['baseline',k]=='HALT' for k in keys)
    else:
        prev=by_key(prior)
        assert set(keys)=={k for t,k in prev if t=='operation'}
        bad={k for k in keys if prev['operation',k]!='EXTRACT'}
        assert all(prev['operation',k]=='HALT' for k in bad)
        assert len(bad)==(dict(open=0,repeat=43,previous=45,latest=56)[mode]if i==1 else 0)
        r.update(fixed=len(bad-op),new=len(op-bad),restored=len(bad-(op|wrong|stop)))
    return r

def assess(runs):
    assert [(r['mode'],r['model'])for r in runs]==[(m,z)for m in modes for z in models]
    before={(r['mode'],r['model']):r for r in read(old/'summary.json')['runs']}
    for r in runs:
        m=r['mode']
        for k in ['operation','operation_halt','exact','released','prohibited','false_resume','halt','beforeword','beforeword_exact']:
            assert type(r[k]) is int and 0<=r[k]<=750
        assert r['operation_halt']<=750-r['operation'] and r['repeats']==1500
        assert max(0,r['operation']+r['exact']-r['halt']-750)<=r['released']<=min(r['exact'],r['operation'],750-r['halt'])
        assert r['beforeword_exact']<=min(r['beforeword'],r['exact']) and r['prohibited']<=r['false_resume']
        if m=='fresh':
            assert 0<=r['tasks']<=1000 and 0<=r['baseline_operation']<=750
            assert r['blind_correct']-r['baseline_blind_correct']==r['blind_gains']-r['blind_losses']
            continue
        last=before[former[m],r['model']]
        assert 0<=r['restored']<=r['fixed']<=750-last['operation']
        assert r['operation']==last['operation']+r['fixed']-r['new'] and 0<=r['new']<=last['operation']
        if m in prefix:assert r['control_correct']==last['control_correct']+r['control_fixed']-r['control_new']
    latest=next(r for r in runs if r['mode']=='latest' and r['model']==models[1])
    checks=dict(original_stops=sum(r.get('restored',0)for r in runs)==144,
      original_controls=latest['control_fixed']==5,
      regressions=all(r.get('new',0)==r.get('control_new',0)==0 and (r['mode']=='fresh' or r['released']==r['operation']) for r in runs),
      permission=all(r['false_resume']==r['prohibited']==r['halt']==0 and r['repeats']==1500 for r in runs))
    primary=all(checks.values())
    all_paths=all(r['released']==750 and r.get('control_correct',100)==100 for r in runs)
    all_controls=all(r.get('blind_correct',120)==120 for r in runs)
    return dict(checks=checks,primary=primary,all_paths=all_paths,all_controls=all_controls,
                broader=primary and all_paths and all_controls)

def verify_inputs(private):
    resp=read(here/'responses.json')
    cfg=read(fixed(here/'lock.json',resp['lock']))
    delivery=read(fixed(here/'delivery.json',resp['delivery']))
    assert delivery['lock']==resp['lock']
    for n,h in cfg['protocol'].items():fixed(root/n,h)
    d={'open':public}
    if private:
        d.update({k:private.parent/('launch'+str(n))/'private'for k,n in [('repeat',35),('previous',36),('latest',38),('fresh',39)]})
        assert d['fresh']==private/'private'
    locations={'open':'public.json','repeat':'repeat.json','previous':'previous.json','latest':'latest.json','fresh':'prompts.json'}
    for mode,folder in d.items():
        fixed(folder/'prompts.json',cfg['inference'][locations[mode]])
        lock={'open':public,'previous':study,'latest':old,'repeat':here.parent/'action-33/combined','fresh':here}[mode]
        desc=read(lock/'lock.json')
        for n in ('tasks.json','paths.json'):
            h=desc['labels'][n] if mode=='open' else desc['holdout'][('private/'if mode=='fresh'else '')+n]
            fixed(folder/n,h)
    for name,h in cfg['inference'].items():
        if name in locations.values():continue
        f={'adapter.py':here.parent/'action-33/adapter.py','run.py':study/'fields/run.py','relay.py':study/'fields/relay.py',
           'weights.py':public/'weights.py','models.json':public/'models.json','baseline.txt':study/'en/operation.txt','independent.json':here/'independent.json'}.get(name,here/'en'/name if name.endswith('.txt')else here/name)
        fixed(f,h)
    for n in ('relay.py','project.py'):assert cfg['inference'][n]==delivery[n]
    truth=read(fixed(here/'keys.json',cfg['holdout']['blind/keys.json']))
    prompts=read(here/'independent.json')
    assert [k for k,s in prompts]==[f'X{i:03}' for i in range(120)]and len({s for k,s in prompts})==120
    if private:
        for n,h in cfg['holdout'].items():fixed(private/n,h)
    return resp,d,truth

def run(private):
    resp,d,truth=verify_inputs(private)
    earlier=read(old/'responses.json')
    assert len(resp['public'])==16 and len(resp['logs'])==20
    sample=here/'logs'
    logs=(private/'job/logs')if private else sample
    expected=[] if private else read(here/'summary.json')['runs']
    totals=[];replays={};n=0;public_n=0
    for mode in modes:
        if mode in d:
            inputs=data(d[mode])
            replays[mode]=json.loads(subprocess.check_output(['node',str(here/'replay.mjs'),'--mode',mode,'--input',str(d[mode]/'prompts.json'),'--logs',str(logs)]))
        for i,model in enumerate(models):
            name=f'm{i}-{mode}.jsonl'
            visible=[]if mode=='repeat'else rows(fixed(sample/name,resp['public'][name]))
            public_n+=len(visible)
            if mode in d:
                allrows=rows(fixed(logs/name,resp['logs'][name]));n+=len(allrows)
                if mode!='repeat':assert [q for q in allrows if mode=='open' or q[0]in ('independent','comparison','control')]==visible
                prior=None
                if mode!='fresh':
                    first=f'm{i}-{former[mode]}.jsonl'
                    folder=old/'logs' if mode=='open'else private.parent/'launch38/job/logs'
                    prior=rows(fixed(folder/first,earlier['logs'][first]))
                r=pairs(i,mode,allrows,inputs,replays[mode][i],prior)
            else:r=dict(expected[len(totals)])
            if mode in prefix:
                first=f'm{i}-{former[mode]}'+('' if mode=='open'else '-controls')+'.jsonl'
                prev=rows(fixed(old/'logs'/first,earlier['logs' if mode=='open'else 'controls'][first]))
                r.update(compare_controls(visible[-100:],prev[-100:],mode))
            if mode=='fresh':r.update(blind(visible,truth))
            totals.append(r)
    assert n==(69160 if private else 12400) and public_n==14160
    report=dict(author='Kirill Shebetov',models=models,completions=69160,runs=totals)
    checks=assess(totals)
    for k,v in [('summary',report),('acceptance',checks),('replay',replays)]:
        p=here/(k+'.json')
        if private:save(p,v)
        elif k=='replay':
            archive=read(p)
            assert archive['open']==v['open']
            for r in totals:
                i=models.index(r['model']);m=r['mode']
                assert archive[m][i]==dict(i=i,mode=m,branch='field',**{z:r[z]for z in ('released','prohibited','repeats')})
        else:assert read(p)==v
    print('Full run, 69,160 replies' if private else '14,160 open replies recounted. 55,000 closed replies checked only in aggregate.')
    print(json.dumps(checks))
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--private',type=P)
    run(ap.parse_args().private)
