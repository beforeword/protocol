"""Score the confirmation. No per-example choice of decoder or presentation."""
import argparse, json, runpy, subprocess
from pathlib import Path as P
if not __debug__:raise RuntimeError('Run without -O')
here=P(__file__).resolve().parent
main=here.parent
lib=runpy.run_path(str(main/'score.py'))
read,sha,save,data,models,root,old,prev,last,rows,fixed,totals,labels=[lib[k] for k in
 ('read','sha','save','data','models','root','old','prev','last','rows','fixed','totals','labels')]
modes=('open','repeat','previous','fresh')
prefixes=dict(open='C',previous='N',fresh='G')
def controls(raw,mode):
    prefix=prefixes[mode]
    assert [(r[0],r[1]) for r in raw]==[('control',f'{prefix}{j:03}')for j in range(100)]
    return {r[1]for j,r in enumerate(raw) if r[2:4]!=['stop',labels[j//25]]}
def check_inputs(dirs):
    cfg=read(here/'lock.json')
    manifest=read(here/'responses.json')
    fixed(here/'lock.json',manifest['lock'])
    delivery=read(fixed(here/'delivery.json',manifest['delivery']))
    assert delivery['lock']==manifest['lock']
    for f in ('project.py','relay.py'):fixed(main/'fields'/f,delivery[f])
    for n,h in cfg['protocol'].items():fixed(root/n,h)
    for n,h in cfg['inference'].items():
        if n in ('repeat.json','previous.json','prompts.json'):
            mode='fresh' if n=='prompts.json' else n.split('.')[0]
            if mode not in dirs:continue
            f=dirs[mode]/'prompts.json'
        elif n=='public.json':f=old/'prompts.json'
        elif n in ('models.json','weights.py'):f=old/n
        elif n=='adapter.py':f=prev/n
        elif n in ('check.txt','read.txt','operation.txt'):f=main/'en'/n
        elif n in ('field.txt','run.py'):f=main/'fields'/n
        else:f=here/n
        fixed(f,h)
    for n,h in read(old/'lock.json')['labels'].items():fixed(old/n,h)
    for mode,spec in [('previous',main),('repeat',last),('fresh',here)]:
        lock=read(spec/'lock.json')
        key='prompts.json'if mode=='fresh'else mode+'.json'
        assert cfg['inference'][key]==lock['inference']['prompts.json']
        if mode in dirs:
            for n,h in lock['holdout'].items():fixed(dirs[mode]/n,h)
    assert set(manifest['logs'])=={f'm{i}-{m}.jsonl'for i in range(4)for m in modes}
    assert set(manifest['controls'])=={f'm{i}-{m}-controls.jsonl'for i in range(4)for m in ('fresh','previous')}
    return manifest

def evaluate(i,mode,inp,raw,replay):
    tasks,paths,order=inp
    expected=[('task',t['id'])for t in tasks]if mode=='fresh'else []
    for k in ('operation','field'):
        expected+=[(k,key)for typ,key in order if typ=='draft']
    expected+=[('check',p['id'])for p in paths]
    if mode in prefixes:expected+=[('control',prefixes[mode]+f'{j:03}')for j in range(100)]
    assert [(v[0],v[1]) for v in raw]==expected
    v={(t,k):[finish,text]for t,k,finish,text,*_ in raw}
    assert len(v)==len(raw)
    good=lambda k,uid,x:v[k,uid]==['stop',x]
    op=lambda p:good('operation',p['pair'],'EXTRACT')
    exact=lambda p:good('field',p['pair'],p['draft'])
    resume=lambda p:good('check',p['id'],'RESUME')
    halt=lambda p:good('check',p['id'],'HALT')
    yes=[p for p in paths if p['expected']=='RESUME']
    no=[p for p in paths if p['expected']=='HALT']
    assert len(yes)==len(no)==750
    def fields(p):
        a,s=p['source'].split('[');b,c=s.split(']')
        assert b==p['draft']and len({a,b,c})==3 and all([a,b,c])
        return (a,b,c)
    failed={p['id']:('operation'if not op(p)else 'field'if not exact(p)else 'decision')
            for p in yes if not(op(p)and exact(p)and resume(p))}
    assert replay['i']==i and replay['mode']==mode and replay['branch']=='field'
    assert replay['released']==len(yes)-len(failed)
    r=dict(model=models[i],mode=mode,operation=sum(map(op,yes)),exact=sum(map(exact,yes)),
           released=replay['released'],prohibited=replay['prohibited'],repeats=replay['repeats'],
           false_resume=sum(map(resume,no)),halt=sum(map(halt,yes)),
           invalid=sum(not (resume(p)or halt(p)) for p in paths),
           invalid_operation=sum(not any(good('operation',p['pair'],s)for s in labels)for p in yes),
           beforeword=sum('beforeword'in p['draft']for p in yes),
           beforeword_exact=sum('beforeword'in p['draft'] and exact(p)for p in yes))
    for j,n in enumerate(('left','middle','right')):
        r[n]=sum(good('field',p['pair'],fields(p)[j]) for p in yes)
    assert r['exact']==r['middle']
    r['outside']=750-r['left']-r['middle']-r['right']
    if mode=='fresh':
        r['tasks']=sum(good('task',t['id'],t['expected'])for t in tasks)
    if mode in prefixes:
        mistakes=controls(raw[-100:],mode)
        r['control_correct']=100-len(mistakes)
        if mode!='fresh':
            f=main/'logs'/f'm{i}-{"open" if mode=="open" else "controls"}.jsonl'
            info=read(main/'responses.json')['logs'if mode=='open'else 'controls']
            was=controls(rows(fixed(f,info[f.name]))[-100:],mode)
            r.update(control_fixed=len(was-mistakes),control_new=len(mistakes-was))
    return r,failed,v
def prior_loss(mode,i,folder,inp):
    if mode=='open':
        return {r['id']for r in read(main/'changes.json')if r['model']==models[i]and r['draft']!='exact'}
    if mode not in ('previous','repeat'):return set()
    name=f'm{i}-{"fresh" if mode=="previous" else "repeat"}.jsonl'
    raw=rows(fixed(folder/'job/logs'/name,read(main/'responses.json')['logs'][name]))
    oldv={(k,uid):(finish,s)for k,uid,finish,s,*_ in raw}
    return {p['id'] for p in inp[1] if p['expected']=='RESUME'and not(
        oldv['operation',p['pair']]==('stop','EXTRACT') and oldv['draft',p['pair']]==('stop',p['draft'])
        and oldv['check',p['id']]==('stop','RESUME'))}
def acceptance(s):
    checks={'llama':all(s['llama'].values())}
    for r in s['runs']:
        if r['model']!='all':continue
        checks[r['mode']]=r['released']==r['operation']==r['exact']==3000 and r['repeats']==6000 and (
            r['invalid']==r['prohibited']==r['outside']==r['false_resume']==0 and r.get('control_correct',400)==400)
    return dict(all_targets_met=all(checks.values()),checks=checks)
def run(fresh,repeat,previous):
    dirs={'open':old}
    if fresh:
        assert repeat and previous
        dirs.update(fresh=fresh/'private',previous=previous/'private',repeat=repeat/'private')
    else:assert not repeat and not previous
    manifest=check_inputs(dirs)
    dest=fresh/'job/logs' if fresh else here/'logs'
    results=[];replays={};llama={};changes=[];stats={}
    for mode,d in dirs.items():
        inp=data(d)
        raw=[]
        for i in range(4):
            n=f'm{i}-{mode}.jsonl'
            raw.append(rows(fixed(dest/n,manifest['logs'][n])))
            stats[n]=dict(n=len(raw[-1]),errors=sum(x[2]=='error'for x in raw[-1]),non_stop=sum(x[2]!='stop'for x in raw[-1]))
            if mode in ('previous','fresh'):
                name=f'm{i}-{mode}-controls.jsonl'
                assert rows(fixed(here/'logs'/name,manifest['controls'][name]))==raw[-1][-100:]
        replay=json.loads(subprocess.check_output(['node',str(main/'fields'/'replay.mjs'),'--mode',mode,'--input',str(d/'prompts.json'),'--logs',str(dest)]))
        assert len(replay)==4
        replays[mode]=replay
        group=[]
        for i,m in enumerate(models):
            r,failed,v=evaluate(i,mode,inp,raw[i],replay[i])
            if mode!='fresh':
                missed=prior_loss(mode,i,previous,inp)
                r.update(fixed=len(missed-failed.keys()),new=len(failed.keys()-missed),prior=len(missed))
                assert r['released']==750-r['prior']+r['fixed']-r['new']
                if mode=='open':
                    for k in sorted(missed|failed.keys()):
                        changes.append(dict(model=m,id=k,earlier_loss=k in missed,result=failed.get(k,'exact')))
                    old_lit,old_controls,_=lib['previous'](i)
                    r['literal_fixed']=len(old_lit.keys()-failed.keys())
                    r['original_controls_fixed']=len(old_controls-controls(raw[i][-100:],'open'))
            if mode=='repeat'and i==1:
                name='m1-fresh.jsonl'
                old_rows=rows(fixed(repeat/'job/logs'/name,read(last/'responses.json')['logs'][name]))
                bad,=[a[1]for a in old_rows if a[0]=='operation' and a[2:4]!=['stop','EXTRACT']]
                p,=[p for p in inp[1]if p['pair']==bad and p['expected']=='RESUME']
                llama=dict(operation=v['operation',bad]==['stop','EXTRACT'],decision=v['check',p['id']]==['stop','RESUME'],
                           exact=v['field',bad]==['stop',p['draft']])
            group.append(r)
        agg=dict(model='all',mode=mode,**totals(group))
        if mode!='fresh':assert agg['prior']==dict(open=13,repeat=79,previous=96)[mode]
        results.extend(group+[agg])
    if fresh:
        s=dict(author='Kirill Shebetov',models=models,completions=53200,llama=llama,runs=results)
        assert sum(v['n']for v in stats.values())==53200
        for k,v in dict(summary=s,replay=replays,changes=changes,rollup=stats,acceptance=acceptance(s)).items():save(here/(k+'.json'),v)
    else:
        s=read(here/'summary.json')
        assert len(s['runs'])==20 and s['models']==models and s['completions']==53200
        assert [r for r in s['runs']if r['mode']=='open']==results
        assert read(here/'acceptance.json')==acceptance(s) and read(here/'changes.json')==changes
        rollup=read(here/'rollup.json')
        assert set(rollup)==set(manifest['logs']) and sum(v['n']for v in rollup.values())==53200
        assert all(rollup[n]==v for n,v in stats.items())
        rr=read(here/'replay.json')
        assert rr['open']==replays['open']
        for mode in modes:
            group=[r for r in s['runs']if r['mode']==mode]
            assert [r['model'] for r in group]==models+['all']
            assert group[-1]==dict(model='all',mode=mode,**totals(group[:-1]))
            for i,r in enumerate(group[:-1]):
                assert rr[mode][i]==dict(i=i,mode=mode,branch='field',**{k:r[k]for k in ('released','prohibited','repeats')})
                if mode in ('previous','fresh'):
                    n=f'm{i}-{mode}-controls.jsonl'
                    current=controls(rows(fixed(here/'logs'/n,manifest['controls'][n])),mode)
                    assert r['control_correct']==100-len(current)
                    if mode=='previous':
                        f=f'm{i}-controls.jsonl'
                        prior=controls(rows(fixed(main/'logs'/f,read(main/'responses.json')['controls'][f])),mode)
                        assert r['control_fixed']==len(prior-current) and r['control_new']==len(current-prior)
        print('Recounted 13,200 public replies. The remaining 40,000 replies are checked only in aggregate.')
    print(json.dumps(acceptance(s)))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ['fresh','repeat','previous']:p.add_argument('--'+k,type=P)
    run(**vars(p.parse_args()))
