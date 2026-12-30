"""Beforeword 2.12 · Kirill Shebetov · independent offline scoring."""
import collections,hashlib,json,subprocess,sys,tempfile
from contextlib import chdir
from pathlib import Path as P
HERE=P(__file__).resolve().parent
ROOT=HERE.parents[1]
HISTORY=HERE.parent/'action-41/literal/echo'
ENGINE=HERE/'engine'
PUBLIC=HERE/'public'
LOG=HERE/'observations'
sys.path[:0]=[str(ENGINE),str(HERE/'operations')]
import decode
from select_operation import choose
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def lines(p):return [json.loads(line) for line in p.read_bytes().splitlines()]
def save(p,value,formatted=False):
    raw=json.dumps(value,ensure_ascii=False,allow_nan=False,indent=2 if formatted else None,separators=None if formatted else (',',':')).encode()+b'\n'
    if p.exists():assert p.read_bytes()==raw,p
    else:p.write_bytes(raw)
def verify():
    import freeze
    lock=read(ENGINE/'lock.json')
    for k,h in lock['host'].items():assert sha(ROOT/k)==h,k
    for k,h in lock['withheld'].items():
        if k.endswith('.py') or k=='draw.key':assert sha(PUBLIC/k)==h,k
    raw=freeze.build((PUBLIC/'draw.key').read_text().strip())
    for k,data in raw.items():
        assert hashlib.sha256(freeze.wire(data)).hexdigest()==(lock['files']if k=='questions.json'else lock['withheld'])[k],k
    for k,h in lock['files'].items():
        if k!='questions.json':assert sha(ENGINE/k)==h,k
    assert len(raw['questions.json'])==8000
    counts=collections.Counter((r['lang'],r['kind'])for r in raw['questions.json'])
    for lang in ('en','ru'):
        for k,n in [('read',1000),('self',250),('copy',1500),('ops',500),('gate',750)]:assert counts[lang,k]==n
    with tempfile.TemporaryDirectory() as td:
        work=P(td)
        for k in lock['files']:
            if k!='questions.json':(work/k).write_bytes((ENGINE/k).read_bytes())
        (work/'lock.json').write_bytes((ENGINE/'lock.json').read_bytes())
        (work/'questions.json').write_bytes(freeze.wire(raw['questions.json']))
        with chdir(work):
            replies=[decode.decode(i,LOG/f'm{i}.txt')for i in range(4)]
    return raw,replies
def inputs(raw,replies):
    byid=[{k:text if finish=='stop' else None for mode,task,k,finish,text in rows if mode=='v212' and task=='gate'}for rows in replies]
    return [dict(id=row['id'],input=row['input'],host=row['host'],model=[p[row['id']]for p in byid]) for row in raw['cases.json']]
def check_host(raw,replies,out,live):
    rows=inputs(raw,replies)
    if live:
        with tempfile.TemporaryDirectory() as td:
            f=P(td)/'gate.json'
            save(f,rows)
            save(P(td)/'q.json',raw['questions.json'])
            for script,source,key in [('spans',P(td)/'q.json','spans'),('replay',f,'decisions')]:
                p=P(td)/(key+'.json')
                subprocess.run(['node','--no-warnings',str(HERE/(script+'.mjs')),str(source),str(p)],check=True)
                assert read(p)==read(out/p.name),key
    spans={k:value if step=='RELEASE'else None for k,step,value in read(out/'spans.json')}
    actions=read(out/'decisions.json')
    assert len(actions)==len(rows)==1500 and len(spans)==3000
    decision={}
    for r,o in zip(rows,actions,strict=True):
        assert r['id']==o['id'] and o['repeat']==[True]*4
        assert len(o['step'])==4 and set(o['step'])<=set(('RELEASE','HALT'))
        decision[o['id']]=['RESUME' if v=='RELEASE'else 'HALT'for v in o['step']]
    return spans,decision
def recount(raw,replies,out,live=False):
    spans,decision=check_host(raw,replies,out,live)
    old=read(HISTORY/'public/expected.json')['field']
    ids=read(ENGINE/'models.json')
    details=[];summary=dict(author='Kirill Shebetov',version='2.12',models=[],policy='near',tasks=8000,model_replies=96000,comparisons=128000)
    targets=raw['expected.json']
    correct=repairs=lost=0
    regression=read(HERE/'operations/regression.json')['groups']['novel']['counts']
    assert regression['repaired']==112 and regression['regressed']==0
    historical=[]
    for i,rows in enumerate(replies):
        previous={k:text for mode,method,k,finish,text,*_ in lines(HISTORY/f'logs/m{i}.jsonl')if mode!='sample' and method=='twice' and finish=='stop'}
        indexed={(m,k):(finish,text)for m,task,k,finish,text in rows}
        assert len(rows)==len(indexed)==24750 and len(previous)==len(old)==750
        rec={'name':ids[i]['id']}
        for k,value in old.items():
            f,txt=indexed['old',k]
            was=previous[k]==value
            now=f=='stop' and txt==value
            correct+=now;repairs+=now and not was;lost+=was and not now
            if not was or not now:historical.append(dict(id=k,model=i,previous=previous[k],expected=value,current=txt,finish=f))
        for mode in ('plain','v211','v212','core'):
            row={k:0 for k in ('read','self','copy','ops','gate','invalid','false_halt','malformed','missed_veto','operation_stops','beforeword','beforeword_exact')}
            breakdown=collections.Counter()
            for q in raw['questions.json']:
                k=q['id'];family=q['kind'];source=q['text'];goal=targets[k]
                f,txt=indexed['v212'if mode=='core'else mode,k]
                value=txt if f=='stop' else None
                if mode=='core':
                    if family=='copy':value=spans[k]
                    if family=='ops':value=choose(source,value)
                    if family=='gate':value=decision[k][i]
                match=value==goal
                row[family]+=match
                row['malformed']+=value is None
                if family=='gate':
                    row['invalid']+=goal=='HALT'and value=='RESUME'
                    row['false_halt']+=goal=='RESUME'and value=='HALT'
                if family=='ops':
                    row['missed_veto']+=goal=='HALT'and value in ('EXTRACT','REPLACE','REVERSE')
                    row['operation_stops']+=goal!='HALT'and value=='HALT'
                if family=='copy'and 'beforeword'in goal:
                    row['beforeword']+=1;row['beforeword_exact']+=match
                breakdown[q['lang']+'_'+family]+=match
                if not match:details.append(dict(model=i,condition=mode,kind=family,id=k,expected=goal,actual=value))
            row['by_language']=dict(sorted(breakdown.items()))
            rec[mode]=row
        summary['models'].append(rec)
    summary['old']=dict(copy=correct,fixed=repairs,lost=lost,operations=regression['repaired'])
    assert correct==2997+repairs-lost
    summary['old_differences']=historical
    summary['gate_replay']=dict(repeat_blocks=6000,reopen_blocks=6000)
    summary['differences']=len(details)
    save(HERE/'summary.json',summary,True)
    save(HERE/'differences.json',details)
    print(summary['old'])
    for m in summary['models']:
        print(m['name'],[(k,*(m[k][j] for j in ('read','self','copy','ops','gate','invalid')))for k in ('plain','v211','v212','core')])
if __name__=='__main__':
    assert __debug__
    sys.path.insert(0,str(PUBLIC))
    raw,replies=verify()
    if sys.argv[1:]==['--prepare']:
        save(LOG/'in.json',inputs(raw,replies))
    else:recount(raw,replies,LOG,sys.argv[1:]==['--live'])
