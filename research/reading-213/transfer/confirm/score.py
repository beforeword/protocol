"""Verify the locked second control and emit a separate comparison. Python 3.12."""
import sys, argparse, re, json
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
import experiment, prepare, reader, paired, decode, double
from trial import load,wire,sha,sort_key
MODES=['plain','v213','short','paired','checked']

def logs(root):
    loc=HERE/'observations'
    jobs=load(loc/'jobs.json')
    specs=load(root/'models.json')
    assert len(specs)==len(jobs)==len({j['id'] for j in jobs})==4
    results=[]
    for slot,(job,spec) in enumerate(zip(jobs,specs,strict=True)):
        assert job['name']==f'beforeword-check213-confirm-{slot}' and job['stage']=='COMPLETED'
        path=loc/f'm{slot}.txt'
        lines=path.read_text().splitlines()
        assert 'LOCK '+sha((root/'input-lock.json').read_bytes()) in lines
        assert f"MODEL {slot} {spec['id']} {spec['revision']} {spec['sha256']}" in lines
        assert f"WEIGHTS_VERIFIED 1 {spec['size']} {spec['sha256']}" in lines
        assert sum(s.startswith('DONE ')for s in lines)==1 and lines[-1].startswith(f'DONE {slot} ')
        raw=decode.blocks(path)
        values={}
        def collect(mode,key,system,rows):
            assert (mode,key) not in values
            batch=decode.rows(raw,f'{slot}_{mode}_{key}',rows)
            for status,letter in batch.values():
                if status=='stop':
                    pattern=r'[AB](?:[?!]|-?(?:0|[1-9][0-9]{0,2}))' if mode=='plain' else r'[AB]'
                    assert re.fullmatch(pattern,letter)
            values[mode,key]={k:v if status=='stop' else None for k,(status,v) in batch.items()}
        experiment.send(collect,root)
        assert not raw and sum(map(len,values.values()))==16800
        results.append(values)
    return results

def cohort(source,tasks,results):
    by={r['text']:r for r in tasks}
    assert len(tasks)==len(by)==experiment.SIZES[source]
    output=[]
    for r in tasks:
        q=r['text']
        mirror=by[double.reverse_order(q)]
        assert mirror['cluster']==r['cluster'] and mirror['expected']!=r['expected']
        answers=[]; scores=[]
        for m,values in enumerate(results):
            def get(mode,x):
                return values[mode,source+x['lang']][sort_key(x['text'])]
            def first(x):
                return get('plain',x) if source=='holdout' else x['scores'][m]
            a,b=first(r),first(mirror)
            old=get('v213',r) if source=='holdout' else r['answers'][m][1]
            short=get('short',r)
            checked=reader.decide(a,b,short,get('short',mirror))
            baseline=double.parse(a)[0]
            original=double.choose(a,b)
            if source!='holdout':
                assert r['answers'][m]==[baseline,old,original]
            answers.append([baseline,old,short,original,checked])
            scores.append(a)
        output.append({**{k:r[k]for k in ('id','lang','text','cluster','family','expected')},
                      'mirror':mirror['id'],'scores':scores,'answers':answers})
    return output

def score(src,dest,check):
    build=dest/'payload'
    lock=load(HERE/'lock.json')
    assert sha((HERE/'generate.py').read_bytes())==lock['generator']
    assert prepare.make(HERE/'generate.py',src,build)==lock
    results=logs(build)
    specs=load(build/'models.json')
    models=[m['id']for m in specs]
    original=load(HERE.parent/'summary.json')
    assert models==original['models']
    for name in ['reading.json','blind.json']:
        assert sha((src/name).read_bytes())==original['files'][name]
    inputs=load(src/'reading.json')
    inputs['blind']=load(src/'blind.json')['blind']
    keys=load(build/'draw/keys.json')
    inputs['holdout']=[dict(**r,**keys[r['id']])for r in load(build/'draw/questions.json')]
    report={'models':models,'modes':MODES,'new_replies':67200,'cohorts':{}}
    with (dest/'checked.jsonl').open('wb',buffering=2**20)as f:
        for source,n in experiment.SIZES.items():
            tasks=inputs[source]
            rows=cohort(source,tasks,results)
            stat=paired.compare(rows,models,MODES,expected_ids=[r['id']for r in tasks])
            assert stat['all']['n']==4*n
            if source!='holdout':
                for field in ('correct','missing','delta','all_correct','gains','losses'):
                    assert [stat['all'][field][i]for i in (0,1,3)]==original[source]['all'][field]
            mirrors={r['id']:r for r in rows}
            stat['conflicts']=sum(a[0] is not None and a[0]==mirrors[r['mirror']]['answers'][m][0]
                                  for r in rows for m,a in enumerate(r['answers']))
            stat['standalone_calls']=2*stat['all']['n']+2*stat['conflicts']
            report['cohorts'][source]=stat
            for row in rows:
                f.write(wire(dict(cohort=source,**row))+b'\n')
            print(source,stat['all']['correct'],stat['all']['delta'],stat['bootstrap']['ci95_delta'][-1],flush=True)
    report['rows_sha256']=sha((dest/'checked.jsonl').read_bytes())
    (dest/'checked.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    if check:assert report==load(HERE/'summary.json')
    return report

if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    parser=argparse.ArgumentParser()
    parser.add_argument('source',type=Path,help='Output folder of transfer/verify.py')
    parser.add_argument('destination',type=Path)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    score(args.source,args.destination,args.check)
