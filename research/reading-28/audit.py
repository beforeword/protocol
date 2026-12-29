"""Reproduce the published comparison from fixed prompts and unedited transcript rows."""
import argparse, sys,json,hashlib
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import evaluate as ev
import prepare,sessions,controls,recount
from evaluate import path,read,sha,MODES,wire,good,records

def verify_files():
    ev.verify()
    if prepare.build()!=ev.cases or sessions.build()!=ev.sessions:raise ValueError('regeneration')
    payload=read('prompts.json')
    if payload!={'new':[[c['id'],c['prompt']]for c in ev.cases],
            'sessions':sessions.payload(ev.sessions),
            'previous':[[c['id'],c['prompt']]for c in read('../reading-27/cases.json')]}:raise ValueError('payload')
    jobs=read('jobs.json')
    seen={}
    for j in jobs:
        for f,digest in j['files'].items():
            if f in seen or not f.startswith('logs/m'+str(j['model'])+'-') or sha(ROOT/f)!=digest:raise ValueError(f)
            seen[f]=digest
    expected={str(path(i,m,r).relative_to(ROOT))for m in MODES for i in range(4) for r in (1,2,3)}
    if set(seen)!=expected or set((ROOT/'logs').glob('*.jsonl'))!={ROOT/f for f in expected}:raise ValueError('coverage')

def compare(i,mode):
    results=[ev.check(i,mode,r) for r in (1,2,3)]
    old=ev.check(i,'2.7',1)
    base,after=set(old['failures']),set(results[0]['failures'])
    hits=[records(path(i,mode,r)) for r in (1,2,3)]
    stable=all_pass=0
    for c in ev.cases:
        values=[h['new',c['id']]for h in hits]
        stable+=all(v[2]=='stop' for v in values) and len(set(v[3]for v in values))==1
        all_pass+=all(good(v,c['target'])for v in values)
    group_flags=[[all(ev.branch_vars(t,h)[2]for t in ev.sessions[k:k+4])for k in range(0,1000,4)]for h in hits]
    for flags,r in zip(group_flags,results):assert sum(flags)==r['groups']
    return dict(model=i,mode=mode,passes=results,gains_vs_27=sorted(base-after),losses_vs_27=sorted(after-base),
                all_three=all_pass,identical=stable,groups_all_three=sum(all(x)for x in zip(*group_flags)))
def calculate():
    verify_files()
    runs=[compare(i,m)for i in range(4)for m in MODES]
    allrows=sum((Counter(p['finish'])for x in runs for p in x['passes']),Counter())
    if sum(allrows.values())!=137400:raise ValueError('scheduled positions')
    previous=read('../reading-27/summary.json')
    archived={x['model']: [p['matched'] for p in x['passes']] for x in previous['runs'] if x['mode']=='2.7'}
    for i in range(4):
        f=ROOT.parent/'reading-27/logs'/f'm{i}-2.7-r1.jsonl'
        log=[json.loads(l)for l in f.read_bytes().splitlines()]
        old=read('../reading-27/cases.json')
        if len(log)!=1000 or any(x[0]!=t['id']for x,t in zip(log,old)):raise ValueError('old inputs')
        if sum(x[1]=='stop'and x[2]==t['target']for x,t in zip(log,old))!=archived[i][0]:raise ValueError('old score')
    return dict(models=[m['id']for m in read('models.json')],modes=MODES,finish=dict(allrows),archived=archived,runs=runs)
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    controls.controls()
    report=calculate()
    file=ROOT/'summary.json'
    data=wire(report)+b'\n'
    if args.write:file.write_bytes(data)
    elif file.read_bytes()!=data:raise ValueError('summary mismatch')
    for x in report['runs']:
        p=x['passes'][0]
        print(x['model'],x['mode'],[q['matched']for q in x['passes']],p['groups'],p.get('route_groups'),p.get('guarded_groups'))
    print('Verified 137,400 scheduled outputs',report['finish'])
if __name__=='__main__':main()
