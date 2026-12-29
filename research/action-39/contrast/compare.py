"""Compare operation selectors, then replay the candidate with frozen drafts and decisions."""
import json,runpy,sys,argparse,subprocess,tempfile,hashlib
from pathlib import Path as P
sys.path.insert(0,str(P(__file__).resolve().parent))
import choose
here=choose.here;study=here.parent
lib=runpy.run_path(str(study/'score.py'))
read,sha,rows,fixed,models=[lib[k]for k in ('read','sha','rows','fixed','models')]
if not __debug__:raise RuntimeError()
def collect(private):
    lock=read(here/'final-lock.json')
    resp=read(here/'final-responses.json')
    fixed(here/'final-lock.json',resp['lock'])
    selected=choose.evaluate()
    assert selected==read(fixed(here/'selection.json',lock['files']['selection.json']))
    test=read(fixed(here/'challenge.json',lock['files']['challenge.json']))
    truth=read(fixed(here/'answers.json',lock['keys']))
    assert [k for k,q in test]==[f'Y{i:03}'for i in range(100)] and set(truth)=={k for k,q in test}
    assert len({q for k,q in test})==100 and all(list(truth.values()).count(k)==25 for k in lib['labels'])
    known=choose.targets()
    order=[(group,arm,k)for arm in ['candidate','primary']for group,keys in [('challenge',[k for k,q in test]),('seen',choose.order())] for k in keys]
    baseline=read(study/'summary.json')
    out=[];paired=[];details=[]
    for i,m in enumerate(models):
        name=f'm{i}.jsonl'
        raw=rows(fixed(here/'logs'/name,resp['public'][name]))
        assert [tuple(row[:3])for row in raw]==order
        assert all(len(row)==8 and row[3]=='stop'and row[4]in lib['labels']for row in raw)
        values={(g,a,k):v for g,a,k,finish,v,*extra in raw}
        mistakes=lib['by_key'](rows(fixed(study/'logs'/f'm{i}-fresh.jsonl',read(study/'responses.json')['public'][f'm{i}-fresh.jsonl'])))
        prior=[k for k in known if k.startswith('X') and mistakes['independent',k]!=known[k]]
        r=dict(model=m,prior=len(prior),recovered=sum(values['seen','candidate',k]==known[k] for k in prior))
        for group,targets in [('challenge',truth),('seen',known)]:
            for arm in ['primary','candidate']:
                v={k:values[group,arm,k]for k in targets}
                for label in lib['labels']:
                    r[arm+'_'+group+'_'+label]=sum(x==label and v[k]==x for k,x in targets.items())
                r[arm+'_'+group]=sum(v[k]==x for k,x in targets.items())
                if group=='seen':r[arm+'_forms']=sum(k.startswith('D')and x==v[k]for k,x in targets.items())
        for k,query in test:
            details.append(dict(model=m,id=k,request=query,target=truth[k],primary=values['challenge','primary',k],candidate=values['challenge','candidate',k]))
        out.append(r)
    assert sum(r['prior']for r in out)==7
    if private:
        earlier=private.parent/'launch39'
        paired_inputs=read(fixed(private/'final/paired.json',lock['files']['paired.json']))
        record=read(study/'responses.json')
        dirs=dict(open=lib['public'],repeat=private.parent/'launch35/private',previous=private.parent/'launch36/private',latest=private.parent/'launch38/private',fresh=earlier/'private')
        with tempfile.TemporaryDirectory()as tmp:
            per=[]
            for i in range(4):
                name=f'm{i}.jsonl'
                raw=rows(fixed(private/'final/logs'/name,resp['logs'][name]))
                assert raw[:270]+raw[-270:]==rows(here/'logs'/name)
                more=raw[270:-270]
                assert len(more)==3750 and all(len(q)==8 and q[1]=='candidate'and q[3]=='stop'and q[4]in lib['labels']for q in more)
                per.append({(mode,k):response for mode,arm,k,finish,response,*extra in more})
                assert len(per[-1])==3750
            for mode,d in dirs.items():
                prompts=read(d/'prompts.json')
                assert paired_inputs[mode]==[[k,q.rsplit('\n',1)[0]]for k,q in prompts['drafts']]
                for i in range(4):
                    name=f'm{i}-{mode}.jsonl'
                    original=rows(fixed(earlier/'job/logs'/name,record['logs'][name]))
                    changed=0
                    for row in original:
                        if row[0]=='operation':
                            assert row[2:4]==['stop','EXTRACT']
                            row[3]=per[i][mode,row[1]]
                            changed+=1
                    assert changed==750
                    (P(tmp)/name).write_text(''.join(json.dumps(q,ensure_ascii=False)+'\n'for q in original))
                replays=json.loads(subprocess.check_output(['node',str(study/'replay.mjs'),'--input',str(d/'prompts.json'),'--mode',mode,'--logs',tmp]))
                for i,v in enumerate(replays):
                    assert v['i']==i and v['mode']==mode
                    ops=[s for (k,u),s in per[i].items() if k==mode]
                    assert len(ops)==750 and v['released']==ops.count('EXTRACT')
                    paired.append(dict(model=models[i],mode=mode,correct=ops.count('EXTRACT'),operation_halt=ops.count('HALT'),denied_releases=v['prohibited'],repeat_blocks=v['repeats']))
    else:paired=read(here/'summary.json')['paired']
    assert len(paired)==20 and {(x['model'],x['mode'])for x in paired}=={(m,n)for m in models for n in lib['modes']}
    assert all(0<=x['correct']<=750 and 0<=x['operation_halt']<=750-x['correct'] and x['denied_releases']==0 and x['repeat_blocks']==1500 for x in paired)
    result=dict(author='Kirill Shebetov',selected=selected['pick'],comparisons=out,paired=paired)
    for name,v in [('summary',result),('mixed',details)]:
        if private:lib['save'](here/(name+'.json'),v)
        else:assert read(here/(name+'.json'))==v
    print('Correct paired choices',sum(x['correct'] for x in paired),'of 15000. Reused fields and permission responses.')
    for v in out:print(v['model'],v['prior'],v['recovered'],v['primary_seen'],v['candidate_seen'],v['primary_challenge'],v['candidate_challenge'],v['candidate_challenge_HALT'])
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--private',type=P)
    collect(p.parse_args().private)
