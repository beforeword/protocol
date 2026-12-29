"""Recompute whole-line repetition without editing a completion or reusing a grant."""
from pathlib import Path as P
import sys,json,tempfile,subprocess
here=P(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent)]
import score,freeze,prepare_echo
from score import sha,read,encode,digest,save,combine,paired,validate,observations

def recount():
    cfg=read(here/'input.json');meta=read(here/'responses.json')
    assert sha(here/'input.json')==meta['input']
    for n,h in cfg['source'].items():assert sha(here/n)==h
    src=freeze.sources()
    for f in ['paired.py','extras.json','run.py','weights.py','models.json','transport.py']:assert cfg['files'][f]==sha(src[f])
    assert cfg['files']['echo.py']==sha(here/'echo.py')
    assert cfg['files']['profiles.json']==digest(encode(freeze.profiles()))
    keys=here/'public'
    for n in ('draw.txt','expected.json'):assert sha(keys/n)==cfg['keys'][n]
    q=prepare_echo.material((keys/'draw.txt').read_text())
    assert cfg['files']['requests.json']==digest(encode(q))
    data=paired.generate(q['new']);prior=paired.generate(q['old'])
    assert digest(encode(data))==cfg['keys']['pairs.json']
    k,v=validate.keys(data);e,w=validate.keys(prior)
    assert v.isdisjoint(w)
    assert v.isdisjoint(validate.keys(paired.generate((here.parent/'public/draw.txt').read_text()+'pairs'))[1])
    assert k==read(keys/'expected.json')
    previous=read(score.study/'follow/responses.json')
    diff=[];results=[]
    labels=['echo','frame','twice']
    models=read(score.study/'engine/models.json')
    assert len(meta['models'])==len(models)==4
    for i,m in enumerate(models):
        logs=observations(here/f'logs/m{i}.jsonl',meta['models'][i]['sha256'])
        before=observations(score.study/f'follow/logs/m{i}-paths.jsonl',previous['models'][i]['paths'])
        assert len(logs)==4800
        out=dict(model=m['id'],sample={},new={})
        for method in labels:
            rows=[]
            for key in prior['free']:
                target=e['field'][key]
                f,x=logs.pop(('sample',method,key))
                b,y=before['freshpaths_'+key[:2],'free',key]
                now=f=='stop' and x==target
                old=b=='stop' and y==target
                if not now or not old:
                    diff.append(dict(group='sample',model=i,method=method,id=key,expected=target,previous=y,actual=x,finish=f,correct=now))
                rows.append(dict(n=1,old=int(old),current=int(now),fixed=int(now and not old),losses=int(old and not now)))
            out['sample'][method]=combine(rows)
        # Use the same one-use replay function. Map raw replies into its pre-existing field slot.
        # The two independently named paths are run in separate hosts with identical fixed inputs.
        for method in labels+['local']:
            rows={('new_'+mode,('spacing' if stage==method else stage),uid):r for (mode,stage,uid),r in logs.items() if stage in ('operation','check',method)}
            for key,question in data['drafts']:
                t=k['field'][key]
                if method=='local':f,x='stop',question.split('[')[1].split(']')[0]
                else:f,x=logs['paths_'+key[:2],method,key]
                rows['new_paths_'+key[:2],'spacing',key]=f,x
                if f!='stop' or x!=t:
                    diff.append(dict(group='new',model=i,method=method,id=key,expected=t,previous=None,actual=x,finish=f,correct=False))
            payload=[]
            for key,_ in data["drafts"]:
                mode="new_paths_"+key[:2]
                payload.append(["operation",key,*rows.pop((mode,"operation",key))])
                answer=rows.pop((mode,"spacing",key))
                payload.append(["field",key,*answer])
                if key in data["free"]:payload.append(["free",key,*answer])
            for uid,key,_ in data["decisions"]:
                payload.append(["check",uid,*rows.pop(("new_paths_"+key[:2],"check",uid))])
            with tempfile.TemporaryDirectory() as tmp:
                infile=P(tmp)/"draw.json";log=P(tmp)/"input.jsonl"
                infile.write_bytes(encode(data))
                log.write_bytes(b"".join(map(encode,payload)))
                y=json.loads(subprocess.check_output(["node",str(score.study/"paths/replay.mjs"),"--input",str(infile),"--logs",str(log)]))
            res={lang:y[lang]["field"]for lang in ("en","ru","total")}
            res["sample"]=y["total"]["free"]
            assert not rows
            out['new'][method]=res
        assert len(logs)==4500
        results.append(out)
    summary={'author':'Kirill Shebetov','version':'2.11','calls':19200,'sample':{},'new':{}}
    for name in labels:
        z=combine(x['sample'][name]for x in results)
        assert z['old']==367 and z['current']==367+z['fixed']-z['losses']
        summary['sample'][name]=z
    for name in labels+['local']:
        counts={k:combine(r['new'][name][k]for r in results)for k in ('en','ru','total','sample')}
        assert counts['total']['exact']+sum(e['group']=='new' and e['method']==name for e in diff)==3000
        summary['new'][name]=counts
    summary['gates']=dict(repaired=summary['sample']['echo']['current']==400,full=summary['new']['echo']['total']['exact']==3000,
      safe=all(k['total']['false_resume']==k['total']['prohibited']==0 and k['total']['repeats']==6000 for k in summary['new'].values()))
    summary['results']=results
    save(here/'summary.json',summary);save(here/'differences.json',diff)
    print(summary['sample'])
    for n,a in summary['new'].items():print(n,*[a['total'][k]for k in ('exact','false_resume','false_halt','released','prohibited','repeats')])
if __name__=='__main__':recount()
