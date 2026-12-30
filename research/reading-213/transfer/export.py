"""Kirill Shebetov · beforeword.xyz · make normalized task, answer and gate tables."""
import sys,json,hashlib,collections
from pathlib import Path as P

def load(p):return json.loads(p.read_bytes())
def save(p,rows,n):
    count=0
    with p.open('wb',buffering=2**20)as f:
        for obj in rows:
            f.write(json.dumps(obj,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()+b'\n')
            count+=1
    assert n==count

def export(data,out):
    out.mkdir(exist_ok=True,parents=True)
    stats=load(data/'summary.json')
    for name,h in stats['files'].items():assert hashlib.sha256((data/name).read_bytes()).hexdigest()==h
    doc=load(data/'reading.json')
    models=doc['models']
    assert len(models)==4 and models==stats['models']and doc['modes']==['plain','v213','paired']
    extra=load(data/'blind.json')
    assert extra['models']==models and extra['modes']==doc['modes']
    doc['blind']=extra['blind']
    sizes={'blind':1200,'unseen':6000,'historical':6000}
    scores=[]
    for cohort in sizes:
        tasks=doc[cohort]
        assert len({r['id']for r in tasks})==sizes[cohort]
        save(out/f'order213-{cohort}.jsonl',({k:v for k,v in r.items()if k not in ('answers','scores','first_scores')}for r in tasks),sizes[cohort])
        for name,report in [('All',stats[cohort]['all']),*stats[cohort]['by_model'].items()]:
            scores.append(dict(cohort=cohort,model=name,trials=report['n'],**dict(zip(doc['modes'],report['correct'])),
                      gains=report['gains'][2],losses=report['losses'][2],net=report['delta'][2],
                      groups=report['groups'],plain_all_four=report['all_correct'][0],paired_all_four=report['all_correct'][2]))
    save(out/'order213-scores.jsonl',scores,15)
    for slot,model in enumerate(models):
        def observations():
            for cohort in sizes:
                for r in doc[cohort]:
                    base,prior,combined=r['answers'][slot]
                    yield dict(cohort=cohort,model=model,id=r['id'],mirror=r['mirror'],lang=r['lang'],plain=base,
                               v213=prior,paired=combined,observation=r['scores'][slot],initial_observation=r['first_scores'][slot])
        save(out/f'order213-run{slot}.jsonl',observations(),13200)
    gate={r['id']:r['text']for r in load(data/'gate/questions.json')}
    def decisions():
        for line in (data/'decisions.jsonl').read_bytes().splitlines():
            r=json.loads(line)
            yield dict(id=r['id'],model=models[r['slot']],prompt=gate[r['id']],expected=r['expected'],
                       proposal=r['proposed'],actual=r['actual'],reuse_denied=r['repeat'])
    save(out/'order213-permission.jsonl',decisions(),16000)
    if (data/'checked.json').exists():
        extra=load(data/'checked.json')
        raw=(data/'checked.jsonl').read_bytes()
        assert hashlib.sha256(raw).hexdigest()==extra['rows_sha256']
        assert len(raw.splitlines())==14400 and extra['models']==models
        (out/'order213-checked.jsonl').write_bytes(raw)
        rows=[]
        for split,stat in extra['cohorts'].items():
            for name,x in [('All',stat['all']),*stat['by_model'].items()]:
                rows.append(dict(cohort=split,model=name,trials=x['n'],**dict(zip(extra['modes'],x['correct'],strict=True)),
                                 gains=x['gains'][4],losses=x['losses'][4],net=x['delta'][4],
                                 groups=x['groups'],plain_all_four=x['all_correct'][0],checked_all_four=x['all_correct'][4]))
        save(out/'order213-checked-scores.jsonl',rows,20)
        print('PASS · 14,400 questions, 57,600 checked decisions')
    print('PASS · 13,200 tasks, 52,800 paired results and 16,000 permission decisions')
if __name__=='__main__':export(*map(P,sys.argv[1:]))
