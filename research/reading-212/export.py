"""Kirill Shebetov · beforeword.xyz · reproduce the browser and dataset files."""
import json,sys,collections
from pathlib import Path as P
sys.path.insert(0,str(P(__file__).resolve().parent))
import score
from score import PUBLIC,LOG,HERE,read,save,verify,choose
sys.path.insert(0,str(PUBLIC))

def export(folder):
    folder.mkdir(exist_ok=True,parents=True)
    raw,observations=verify()
    totals=read(HERE/'summary.json')
    names=[m['name'] for m in totals['models']]
    local,decisions=score.check_host(raw,observations,LOG,False)
    def save_table(name,rows,n):
        data=list(rows)
        assert len(data)==n and all(list(x)==list(data[0]) for x in data)
        (folder/(name+'.jsonl')).write_bytes(b''.join(json.dumps(r,ensure_ascii=False,separators=(',',':')).encode()+b'\n'for r in data))
    modes=('plain','v211','v212','core')
    keyed=[{(mode,k):(finish,text)for mode,task,k,finish,text in block}for block in observations]
    rows=[];miss=collections.Counter()
    for q in raw['questions.json']:
        k=q['id'];family=q['kind'];goal=raw['expected.json'][k]
        ans=[]
        for i,answers in enumerate(keyed):
            v=[answers[mode,k][1]if answers[mode,k][0]=='stop'else None for mode in modes[:3]]
            result=v[2]
            if family=='ops':result=choose(q['text'],result)
            if family=='gate':result=decisions[k][i]
            if family=='copy':result=local[k]
            v.append(result)
            for mode,value in zip(modes,v,strict=True):
                if value!=goal:miss[i,mode,family]+=1
            ans.append(v)
        rows.append(dict(id=k,lang=q['lang'],kind=family,text=q['text'],expected=goal,answers=ans))
    assert sum(miss.values())==totals['differences']
    save(folder/'subjects.json',dict(models=names,rows=rows))
    save_table('reading212-items',({k:v for k,v in r.items() if k!='answers'}for r in rows),8000)
    for i,name in enumerate(names):
        def table():
            for r in rows:
                k=r['id']
                yield dict(model=name,id=k,lang=r['lang'],task=r['kind'],expected=r['expected'],
                           baseline=keyed[i]['plain',k][1],baseline_finish=keyed[i]['plain',k][0],
                           v211=keyed[i]['v211',k][1],v211_finish=keyed[i]['v211',k][0],
                           v212=keyed[i]['v212',k][1],v212_finish=keyed[i]['v212',k][0],core=r['answers'][i][3])
        save_table('reading212-run'+str(i),table(),8000)
    def scores():
        for i,m in enumerate(totals['models']):
            for mode in modes:
                h=m[mode]
                rec={k:v for k,v in h.items()if k!='by_language'}
                for family,n in [('read',2000),('self',500),('copy',3000),('ops',1000),('gate',1500)]:
                    assert n-miss[i,mode,family]==h[family]
                yield dict(model=names[i],condition=mode,**rec)
    save_table('reading212-scores',scores(),16)
    ref=read(score.HISTORY/'public/expected.json')['field']
    def retest():
        for i,name in enumerate(names):
            prior={k:text for mode,task,k,finish,text,*_ in score.lines(score.HISTORY/f'logs/m{i}.jsonl')if mode!='sample'and task=='twice'}
            for k in ref:
                finish,text=keyed[i]['old',k]
                yield dict(model=name,id=k,expected=ref[k],previous=prior[k],current=text,finish=finish)
    save_table('reading212-retest',retest(),3000)
    print('PASS',len(rows),'tasks',sum(miss.values()),'differences in',len(names)*4*len(rows),'comparisons')
if __name__=='__main__':export(P(sys.argv[1]))
