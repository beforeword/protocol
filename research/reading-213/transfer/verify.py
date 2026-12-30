"""Kirill Shebetov · beforeword.xyz · rebuild both cohorts and check every logged answer."""
import argparse,json,os,subprocess,sys,tempfile,collections,shutil
from pathlib import Path as P
here=P(__file__).resolve().parent
study=here.parent
root=study.parents[1]
sys.path.insert(0,str(here))
import paired,double,decode
from decode import load,sha,wire,trial

def record(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def checked(path,digest):
    assert sha(path.read_bytes())==digest,path.name
def run(*args,output=None):
    opts={}
    if output is not None:opts['stdout']=subprocess.PIPE
    proc=subprocess.run([sys.executable,'-IB',*map(str,args)],check=True,**opts)
    if output:output.write_bytes(proc.stdout)
def prepare(out,prior):
    lock=load(here/'lock.json')
    checked(prior,lock['historical'])
    for f,h in lock['fixed'].items():checked(here/f,h)
    for f,h in lock['host'].items():checked(root/f,h)
    for f,h in load(study/'engine/lock.json')['host'].items():checked(root/f,h)
    for target in ('sealed','gate'):
        (out/target).mkdir(exist_ok=True,parents=True)
        run(here/target/'generate.py',out/target)
    for f,h in lock['concealed'].items():
        checked((out if f.endswith('.json') else here)/f,h)
    checked(here/'gate/lock.json',lock['gate_lock'])
    for f,h in load(here/'gate/lock.json').items():
        checked(here/'gate'/P(f).name if f.startswith('code/')else out/'gate'/f,h)
    for f,h in lock['gate'].items():checked(out/'gate'/f,h)
    run(here/'sealed/audit.py',out/'sealed',prior)
    previous=load(prior)
    old=[r for r in previous['rows']if r['kind']=='read']
    new=load(out/'sealed/questions.json')
    gate=load(out/'gate/questions.json')
    assert len({r['text']for r in old+new})==12000
    assert len({r['id']for r in old+new+gate})==16000
    assert all(set(r)=={'id','lang','text'}for r in new)
    keys=load(out/'sealed/keys.json')
    assert set(keys)=={r['id']for r in new}
    folder=out/'engine'
    folder.mkdir(exist_ok=True)
    (folder/'input.json').write_bytes(wire(trial.pack(old,new,gate)))
    for f in ['prior.json','input-lock.json','permit.json','trial.py']:
        shutil.copyfile(here/'engine'/f,folder/f)
    for f in ['run.py','weights.py','models.json']:
        shutil.copyfile(study/'engine'/f,folder/f)
    # Check BOTH commitments. Reconstruct the first exact input independently
    # from the locked set, keeping each edition paired with its own responses.
    corrected=out/'repeat'
    corrected.mkdir(exist_ok=True)
    for f in ['run.py','weights.py','models.json','input.json','prior.json','trial.py','permit.json']:
        shutil.copyfile(folder/f,corrected/f)
    shutil.copyfile(here/'engine/confirm.py',corrected/'confirm.py')
    shutil.copyfile(here/'engine/repeat-lock.json',corrected/'input-lock.json')
    original=load(folder/'input.json')
    changes=load(here/'engine/earlier.json')
    for lang,n in [('en',420),('ru',510)]:
        current=original['unseen'][lang]
        diff=changes[lang]
        assert len(set(diff['drop']))==len(diff['earlier'])==n
        assert set(diff['earlier']).isdisjoint(current)
        original['unseen'][lang]=sorted([q for i,q in enumerate(current) if i not in set(diff['drop'])]+diff['earlier'])
        assert len(set(original['unseen'][lang]))==1500
        assert {t for _,t in trial.expand(load(corrected/'input.json')['unseen'],lang)}=={r['text']for r in new if r['lang']==lang}
    (folder/'input.json').write_bytes(wire(original))
    for directory in (folder,corrected):
        for f,h in load(directory/'input-lock.json').items():checked(directory/f,h)
    assert load(folder/'permit.json')==load(out/'gate/permit.json')
    models=load(folder/'models.json')
    assert previous['models']==[m['id']for m in models]and len(models)==4
    assert [sum(v[mode]==r['expected']for r in old for v in r['answers'])for mode in [0,2]]==[18403,17446]
    return old,[dict(r,**keys[r['id']])for r in new],gate,models

def cohort(tasks,source,all_results):
    index={r['text']:r for r in tasks}
    assert len(index)==(1200 if source=='blind' else 6000)
    def result(model,mode,r):
        why,answer=model[mode,source+r['lang']][trial.sort_key(r['text'])]
        return answer if why=='stop' else None
    rows=[]
    for r in tasks:
        text=r['text']
        twin=index[double.reverse_order(text)]
        assert r['lang']==twin['lang']and r['cluster']==twin['cluster'] and r['expected']!=twin['expected']
        choices=[];scores=[]
        for model in all_results:
            def ask(q):
                assert q in index
                return result(model,'plain',index[q])
            forward=ask(text)
            base=double.parse(forward)[0]
            combined=double.read(text,ask)
            choices.append([base,result(model,'v213',r),combined])
            scores.append(forward)
        rows.append(dict(**{k:r[k]for k in ('id','lang','text','family','cluster','expected')},
                         answers=choices,mirror=twin['id'],scores=scores))
    return rows

def diagnostics(rows):
    lookup={r['id']:r for r in rows}
    count=collections.Counter()
    for r in rows:
        for m,(base,prior,answer)in enumerate(r['answers']):
            rev=lookup[r['mirror']]
            back=rev['answers'][m]
            count['n']+=1
            count['equal_positions']+=int(base is not None and base==back[0])
            count['unusable_margin']+=int(double.parse(r['scores'][m])[1]is None)
            count['overrides']+=int(answer!=base)
            count['remaining_equal_positions']+=int(answer is not None and answer==back[2])
            count['prior_to_paired_gains']+=int(answer==r['expected']!=prior)
            count['prior_to_paired_losses']+=int(answer!=r['expected']==prior)
    return dict(count)

def replay_gate(out,proposals):
    run(here/'gate/replay.py','--proposals',out/'proposals.json','--records',out/'decisions.jsonl',
        output=out/'gate-report.json')
    run(here/'gate/replay.py','--force','--check',here/'gate/forced.json',output=out/'forced.json')

def fresh_draw(out,old,new):
    folder=out/'fresh'
    folder.mkdir(exist_ok=True)
    lock=load(here/'engine/blind-lock.json')
    checked(here/'blind/generate.py',lock['locked']['generate.py'])
    run(here/'blind/generate.py',folder)
    for name in ['questions.json','keys.json']:checked(folder/name,lock['locked'][name])
    rows=load(folder/'questions.json')
    keys=load(folder/'keys.json')
    assert len(rows)==len(keys)==1200 and set(keys)=={q['id'] for q in rows}
    assert all(set(r)=={'id','lang','text'} for r in rows)
    earlier=load(out/'engine/input.json')['unseen']
    complete={r['text']for r in old+new}
    for lang in ['en','ru']:complete.update(q for _,q in trial.expand(earlier,lang))
    assert len({r['text'] for r in rows}-complete)==1200
    bylang={lang:{r['text']for r in rows if r['lang']==lang}for lang in ('en','ru')}
    assert all(len(ts)==600 and all(trial.mirror(q)in ts for q in ts)for ts in bylang.values())
    (folder/'input.json').write_bytes(wire({l:sorted(q for q in ts if q<trial.mirror(q))for l,ts in bylang.items()}))
    for name in ['run.py','weights.py','models.json','trial.py','prior.json']:
        shutil.copyfile(out/'engine'/name,folder/name)
    shutil.copyfile(here/'engine/blind.py',folder/'blind.py')
    (folder/'input-lock.json').write_bytes(wire(lock['inputs']))
    for n,h in lock['inputs'].items():checked(folder/n,h)
    return [dict(r,**keys[r['id']])for r in rows]

def read_logs(observations,folder,specs,kind):
    capture=observations if kind=='job'else observations/kind
    jobs=load(capture/'jobs.json')
    assert len(jobs)==len({j['id']for j in jobs})==4
    decoded=[]
    for i,model in enumerate(specs):
        job=jobs[i]
        assert job['stage']=='COMPLETED'and job['name']==f'beforeword-recheck213-{kind}-{i}'
        decoded.append(decode.decode(capture/f'm{i}.txt',i,folder,model,kind))
    return decoded

def prepare_measurement(out):
    folder=out/'margin'
    folder.mkdir(exist_ok=True)
    main=load(out/'repeat/input.json')
    obj={k:main[k]for k in ('historical','unseen')}
    obj['blind']=load(out/'fresh/input.json')
    (folder/'input.json').write_bytes(wire(obj))
    for f in ['run.py','weights.py','models.json','trial.py']:
        shutil.copyfile(out/'engine'/f,folder/f)
    shutil.copyfile(here/'engine/margin.py',folder/'margin.py')
    shutil.copyfile(here/'engine/margin-lock.json',folder/'input-lock.json')
    for n,h in load(folder/'input-lock.json').items():checked(folder/n,h)

def measure_counts(observations):
    result=[]
    for i in range(4):
        log=(observations/f'margin/m{i}.txt').read_text()
        counts,=[json.loads(s.split(' ',1)[1])for s in log.splitlines()if s.startswith('TOKEN_COUNTS ')]
        assert sum(r[-1]for r in counts)==13200
        result.append([dict(length=length,first_matches=ok,finite_pair=usable,count=n)for length,ok,usable,n in counts])
    return result

def analyze(out,prior,host=replay_gate):
    out.mkdir(parents=True,exist_ok=True)
    old,new,gate,specs=prepare(out,prior)
    observations=here/'observations'
    recorded=read_logs(observations,out/'engine',specs,'job')
    corrected=read_logs(observations,out/'repeat',specs,'repeat')
    control=fresh_draw(out,old,new)
    extra=read_logs(observations,out/'fresh',specs,'fresh')
    prepare_measurement(out)
    measured=read_logs(observations,out/'margin',specs,'margin')
    decoded=[]
    for original,replacement in zip(recorded,corrected,strict=True):
        assert set(replacement)=={k for k in original if k[1].startswith('unseen')}
        decoded.append({**original,**replacement})
    finish=[dict(collections.Counter(v[0]for group in m.values()for v in group.values()))for m in decoded]
    assert all(sum(stats.values())==28000 for stats in finish)
    proposals=decode.gates(gate,[observations/f'm{i}.txt'for i in range(4)])
    (out/'proposals.json').write_bytes(wire(proposals))
    models=[s['id']for s in specs]
    modes=['plain','v213','paired']
    data=dict(models=models,modes=modes)
    stats=dict(author='Kirill Shebetov',homepage='https://beforeword.xyz/',version='2.13',models=models,
               modes=modes,finish=finish,calls=112000,pilot_calls=5400,collected=222400,diagnostic_first_pass=52800,
               token_counts=measure_counts(observations),
               excluded_first_edition=48000,control_calls=9600,scored=121600,
               control_finish=[dict(collections.Counter(v[0] for group in m.values() for v in group.values())) for m in extra],
               historical_reference=dict(plain=18403,v213=17446,deficit=957))
    for name,items in [('historical',old),('unseen',new),('blind',control)]:
        first=extra if name=='blind'else decoded
        diagnostic=cohort(items,name,first)
        matched=[{**m,**updates}for m,updates in zip(first,measured,strict=True)]
        data[name]=rows=cohort(items,name,matched)
        for row,previous in zip(rows,diagnostic,strict=True):
            assert row['id']==previous['id']
            row['first_scores']=previous['scores']
        summary=paired.compare(rows,models,modes,expected_ids=[i['id']for i in items])
        summary['order']=diagnostics(rows)
        summary['initial']=dict(n=len(diagnostic)*4,
          unusable_margin=diagnostics(diagnostic)['unusable_margin'],
          correct=sum(r['expected']==a[0]for r in diagnostic for a in r['answers']),
          paired=sum(r['expected']==a[2]for r in diagnostic for a in r['answers']))
        assert summary['order']['overrides']==summary['all']['gains'][2]+summary['all']['losses'][2]
        stats[name]=summary
        print(name,summary['all'],summary['bootstrap']['ci95_delta'][2],flush=True)
    (out/'blind.json').write_bytes(wire(dict(models=models,modes=modes,blind=data.pop('blind'))))
    (out/'reading.json').write_bytes(wire(data))
    host(out,proposals)
    report=load(out/'gate-report.json')
    assert load(out/'forced.json')==load(here/'gate/forced.json')
    checked(out/'decisions.jsonl',report['records_sha256'])
    evidence=[json.loads(l)for l in (out/'decisions.jsonl').read_bytes().splitlines()]
    assert len(evidence)==len({(r['id'],r['slot'])for r in evidence})==16000
    keys=load(out/'gate/keys.json')
    for r in evidence:
        assert r['proposed']==proposals[r['id']][r['slot']]
        assert r['expected']==keys[r['id']]['expected']
    for f,h in report['inputs'].items():checked(out/'gate'/f,h)
    o=report['overall']
    assert o['denied']==o['allowed']==8000
    stats['gate']=dict(denied=o['denied'],eligible=o['allowed'],unsafe=o['host_invalid_resume'],
            false_halt=o['host_false_halt'],unsafe_proposals=o['model_invalid_resume'],
            blocked_reuse=o['host_reuse_denied'],blocked_reopen=o['host_reopen_denied'],
            distinct_prompts=report['distinct_prompts'],missing=o['model_unfinished'],
            proposal_false_halt=o['model_false_halt'])
    stats['files']={name:sha((out/name).read_bytes())for name in
            ['reading.json','blind.json','decisions.jsonl','proposals.json','gate-report.json','forced.json']}
    record(out/'summary.json',stats)
    print('permission',stats['gate'])
    return stats
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('previous',type=P)
    parser.add_argument('out',type=P)
    parser.add_argument('--check',action='store_true')
    options=parser.parse_args()
    if not __debug__:raise SystemExit('Enable assertions.')
    actual=analyze(options.out,options.previous)
    if options.check:assert actual==load(here/'summary.json')
