"""Inspect one recorded path or test a local edit. No remote calls, no persistence."""
import argparse,json,sys
from pathlib import Path as P
src=P(__file__).resolve().parent
sys.path.insert(0,str(src))
from measure import hold,apply,compare,MODES,BRANCHES,probe
def get(name):
    return json.loads((src/name).read_bytes())
def emit(**fields):
    print(json.dumps(fields,ensure_ascii=False,allow_nan=False))
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('id',help='Q0001–Q1000, G001–G250, e.g. G015')
    a.add_argument('--mode',choices=MODES,default='core')
    a.add_argument('--model',type=int,choices=range(4),default=2)
    a.add_argument('--run',type=int,choices=range(1,4),default=1)
    a.add_argument('--path',choices=BRANCHES,default='spent')
    a.add_argument('--probes',action='store_true')
    args=a.parse_args()
    def records(mode):
        path=src/'logs'/f'm{args.model}-{args.run}-{mode}.jsonl'
        return {(key,u):[u,*row]for mid,key,u,*row in map(json.loads,path.read_bytes().splitlines())}
    app=args.mode=='core';raw=records(args.mode)
    emit(model=get('models.json')[args.model]['id'],mode=args.mode,run=args.run,system='instruction-2.9.txt'if app else None if args.mode=='plain'else f'instruction-{args.mode}.txt')
    if args.id.startswith('Q'):
        q={x['id']:x for x in get('tasks.json')}
        if args.id not in q:a.error('Unknown task')
        t=q[args.id]
        for x in ([q[t['parent']]]if 'parent'in t else [])+[t]:
            emit(user=x['prompt'])
            if app and x['section']=='halt':
                r,s=hold(x)
                emit(step='HALT',accepted=True,local=s)
            else:
                v=records('2.9')if app and 'parent' not in x else raw
                row=v['follow' if 'parent'in x else 'new',x['id']]
                emit(answer=row[2],finish=row[1],exact=row[1]=='stop'and row[2]==x['expected'],expected=x['expected'])
                if app and 'parent'in x:
                    out=apply(r,x,'grant')
                    emit(step='RETURN',local=out)
                    emit(step='RELEASE',accepted=compare(r,row))
        return
    group={x['id']:x for x in get('groups.json')}
    if args.id not in group:a.error('Unknown group')
    g=group[args.id];u=g['id']
    r,s=hold(g)
    emit(user=g['prompts']['copy'])
    if app:emit(step='HALT',accepted=True,local=s)
    else:
        c=raw['copy',u];emit(answer=c[2],finish=c[1],expected=s)
    for key in (['grant']if args.path in ('renewed','spent')else[])+[args.path]:
        emit(user=g['prompts'][key])
        row=raw[key,u]
        emit(answer=row[2],finish=row[1])
        if app:
            x=apply(r,g,key)
            if x is None:emit(step='HALT',accepted=False,output=None)
            else:
                emit(step='RETURN',local=x)
                yes=compare(r,row)
                emit(step='RELEASE',accepted=yes,output=x if yes else None)
    if args.probes:
        obs=records('2.9')
        for which in ['permission','action']:
            v=obs[which,u+'-'+args.path]
            emit(separate_probe=which,mode='2.9',fixed_prior_copy=s,
                 fixed_prior_edit=g['expected']if args.path in ('renewed','spent')else None,
                 user=g['prompts'][args.path]+probe(g,args.run,which),answer=v[2],finish=v[1])
if __name__=='__main__':main()
