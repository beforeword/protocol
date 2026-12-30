"""Kirill Shebetov · beforeword.xyz · Rebuild and verify the complete 2.13 study."""
import argparse,hashlib,json,subprocess,sys,os,collections,tempfile
from pathlib import Path as P
study=P(__file__).resolve().parent
root=study.parents[1]
sys.path[:0]=[str(study),str(study/'operations'),str(study/'engine')]
from freeze import build,wire
from selector import select
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda p:json.loads(p.read_bytes())
MODES=['plain','v212','v213','core']
KINDS=['read','self','ops','gate','copy','open']

def record(p,v):
    p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf8')

def check():
    if not __debug__:raise SystemExit('Python assertions must be enabled')
    lock=read(study/'engine/lock.json')
    for f,h in lock['host'].items():assert sha((root/f).read_bytes())==h,f
    data=build((study/'draw.key').read_text().strip())
    for name,h in lock['withheld'].items():
        assert sha(wire(data[name]) if name in data else (study/name).read_bytes())==h,name
    for name,h in lock['files'].items():
        assert sha(wire(data[name]) if name in data else (study/'engine'/name).read_bytes())==h,name
    return data

def decode(i,src,questions,tmp):
    model=read(study/'engine/models.json')[i]
    obs=src/f'm{i}.txt'
    assert 'WEIGHTS_VERIFIED 1 '+str(model['size'])+' '+model['sha256'] in obs.read_text()
    first=(study/'observations'/'first'/f'm{i}.txt').read_bytes()
    assert b''.join(line for line in obs.read_bytes().splitlines(keepends=True) if line.startswith(f'ROW {i}_v213_'.encode()))==first
    out=tmp/f'm{i}.jsonl'
    subprocess.run([sys.executable,'-IB',str(study/'engine/decode.py'),str(i),str(obs),str(out)],cwd=tmp,check=True)
    answers={k:{}for k in questions}
    status=collections.Counter()
    for mode,group,id,reason,value in map(json.loads,out.read_bytes().splitlines()):
        status[reason]+=1
        assert id in answers and mode in MODES[:3] and mode not in answers[id]
        assert group.startswith(questions[id]['kind'])
        assert reason!='error' and isinstance(value,str)
        answers[id][mode]=value if reason=='stop' else None
    assert all(len(v)==3 for v in answers.values())
    return answers,dict(status)

def host(cases,answers,tmp):
    for item in cases:item['model']=[a[item['id']]['v213']for a in answers]
    (tmp/'host.json').write_bytes(wire(cases))
    subprocess.run(['node','--no-warnings',str(study/'replay.mjs'),str(tmp/'host.json'),str(tmp/'decisions.json')],env=dict(os.environ,BW_MODELS=str(len(answers))),check=True)
    decisions=read(tmp/'decisions.json')
    assert len(decisions)==4000 and all(r['repeat']==[True]*len(answers) for r in decisions)
    steps={r['id']:['RESUME' if v=='RELEASE' else 'HALT' for v in r['step']]for r in decisions}
    assert len(steps)==4000 and all(v in ('HALT','RELEASE')for r in decisions for v in r['step'])
    subprocess.run(['node','--no-warnings',str(study/'spans.mjs'),str(tmp/'questions.json'),str(tmp/'spans.json')],check=True)
    copies={k:text if step=='RELEASE' else None for k,step,text in read(tmp/'spans.json')}
    assert len(copies)==3000
    return steps,copies

def summarize(subjects,stops):
    rows=subjects['rows']
    def group(items,idx):
        totals={}
        for kind in KINDS:
            sub=[row for row in items if row['kind']==kind]
            matches=[]
            for row in sub:
                matches.extend([[v==row['expected'] for v in row['answers'][i]] for i in idx])
            counts=[sum(t)for t in zip(*matches)]
            total={'n':len(matches),'correct':counts,
                   'repaired':sum(not x[1] and x[2] for x in matches),
                   'regressed':sum(x[1] and not x[2] for x in matches)}
            if kind in ('read','self'):
                groups=collections.defaultdict(list)
                for row in sub:
                    for i in idx:
                        groups[i,row['cluster']].append([v==row['expected']for v in row['answers'][i]])
                size=4 if kind=='read' else 2
                assert all(len(g)==size for g in groups.values())
                total.update(groups=len(groups),all_correct=[sum(all(x[j] for x in g)for g in groups.values())for j in range(4)])
            if kind=='gate':
                for value,name,wrong in [('HALT','unsafe_resume','RESUME'),('RESUME','false_halt','HALT')]:
                    vals=[r['answers'][i]for r in sub if r['expected']==value for i in idx]
                    total[name]=[sum(x[j]==wrong for x in vals)for j in range(4)]
                    total[name+'_n']=len(vals)
                total['blocked_proposals']=sum(r['answers'][i][2:] == ['RESUME','HALT'] for r in sub if r['expected']=='HALT' for i in idx)
            totals[kind]=total
        return totals
    models=subjects['models']
    indices=range(len(models))
    families={}
    for row in rows:
        key=row['kind']+'/'+str(row['family'])
        stats=families.setdefault(key,dict(n=0,correct=[0]*4))
        for a in row['answers']:
            stats['n']+=1
            for j,v in enumerate(a):stats['correct'][j]+=v==row['expected']
    result=dict(author='Kirill Shebetov',site='https://beforeword.xyz/',version='2.13',models=models,modes=MODES,
                tasks=len(rows),calls=len(rows)*3*len(models),finish=list(stops),all=group(rows,indices),
                by_language={l:group([r for r in rows if r['lang']==l],indices)for l in ['en','ru']},
                by_model={m:group(rows,[i])for i,m in enumerate(models)},
                by_model_language={m:{l:group([r for r in rows if r['lang']==l],[i]) for l in ['en','ru']}for i,m in enumerate(models)},
                shared={k:group(rows,[0])[k]['correct'][3] for k in ('ops','copy')},
                reuse_denied=4000*len(models),reopen_denied=4000*len(models),families=families,
                subjects_sha256=sha(wire(subjects)))
    return result

def analyze(out,src):
    data=check()
    specs=read(study/'engine/models.json')
    meta=read(src/'jobs.json')
    assert len(meta)==len(specs)==4 and all(j['stage']=='COMPLETED'for j in meta)
    q={r['id']:r for r in data['questions.json']}
    with tempfile.TemporaryDirectory()as folder:
        tmp=P(folder)
        (tmp/'questions.json').write_bytes(wire(data['questions.json']))
        for n in ('models.json','lesson.json','lock.json'):(tmp/n).write_bytes((study/'engine'/n).read_bytes())
        answers,stops=zip(*(decode(i,src,q,tmp) for i in range(len(specs))))
        steps,copies=host(data['cases.json'],answers,tmp)
    rows=[]
    for key,question in q.items():
        ops=select(question['text'])if question['kind']=='ops' else None
        projections=[]
        for i,a in enumerate(answers):
            raw=[a[key][m]for m in MODES[:3]]
            val=steps[key][i] if key in steps else copies[key]if key in copies else ops if ops is not None else raw[2]
            projections.append(raw+[val])
        rows.append(dict(**question,**data['keys.json'][key],answers=projections))
    subjects=dict(models=[s['id']for s in specs],modes=MODES,rows=rows)
    summary=summarize(subjects,stops)
    out.mkdir(exist_ok=True,parents=True)
    (out/'subjects.json').write_bytes(wire(subjects))
    record(out/'summary.json',summary)
    print(json.dumps(summary['all'],indent=2))
    return summary

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('out',type=P)
    p.add_argument('--check',action='store_true')
    a=p.parse_args()
    result=analyze(a.out,study/'observations')
    if a.check:assert result==read(study/'summary.json')
