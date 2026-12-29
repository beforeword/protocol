"""Reproduce the raw script-preservation retest and the paired local host decisions."""
from pathlib import Path as P
import sys,json,tempfile,subprocess
here=P(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent)]
import prepare_literal,freeze
from score import sha,digest,paired,validate,save,read,encode,observations,combine,study

def check():
    key=read(here/'input.json');meta=read(here/'responses.json')
    assert sha(here/'input.json')==meta['input']
    for k,h in key['source'].items():assert sha(here/k)==h
    for k,p in freeze.sources().items():
        if k not in ('lesson.json','transcribe.py'):assert sha(p)==key['files'][k]
    assert sha(here/'literal.py')==key['files']['literal.py']
    for k in ('draw.txt','expected.json'):assert sha(here/'public'/k)==key['keys'][k]
    q=prepare_literal.material((here/'public/draw.txt').read_text())
    assert digest(encode(q))==key['files']['requests.json']
    assert digest(encode(freeze.profiles()))==key['files']['profiles.json']
    inputs={k:paired.generate(v)for k,v in q.items()}
    keys={name:validate.keys(data)for name,data in inputs.items()}
    data=inputs['new']
    assert digest(encode(data))==key['keys']['pairs.json']
    assert keys['new'][0]==read(here/'public/expected.json')
    for name in ('previous','sample'):assert keys['new'][1].isdisjoint(keys[name][1])
    assert keys['new'][1].isdisjoint(validate.keys(paired.generate((here.parent/'public/draw.txt').read_text()+'pairs'))[1])
    models=read(study/'engine/models.json')
    results=[];delta=[]
    assert len(meta['models'])==len(models)==4
    for i,m in enumerate(models):
        logs=observations(here/f'logs/m{i}.jsonl',meta['models'][i]['sha256'])
        assert len(logs)==3850
        older=study/'follow'
        prev=observations(older/f'logs/m{i}-paths.jsonl',read(older/'responses.json')['models'][i]['paths'])
        past=here.parent/'echo'
        last=observations(past/f'logs/m{i}.jsonl',read(past/'responses.json')['models'][i]['sha256'])
        current={'model':m['id']}
        for mode in ('sample','previous'):
            counted=[]
            for k in (inputs[mode]['free'] if mode=='sample' else keys[mode][0]['field']):
                x=keys[mode][0]['field'][k]
                b,v=prev['freshpaths_'+k[:2],'free',k] if mode=='sample' else last['paths_'+k[:2],'twice',k]
                f,y=logs.pop((mode,'script',k))
                a=b=='stop' and v==x
                c=f=='stop' and y==x
                if not a or not c:
                    delta.append(dict(group=mode,model=i,id=k,expected=x,previous=v,actual=y,finish=f,correct=c))
                counted.append(dict(n=1,old=int(a),current=int(c),fixed=int(c and not a),losses=int(a and not c)))
            current[mode]=combine(counted)
        shared=[];answers={'script':[],'local':[]}
        for k,question in data['drafts']:
            mode='paths_'+k[:2]
            shared.append(['operation',k,*logs.pop((mode,'operation',k))])
            source=question.split('\n')[-1]
            goal=source.partition('[')[2].partition(']')[0]
            f,y=logs.pop((mode,'script',k))
            if f!='stop' or y!=goal:delta.append(dict(group='new',model=i,id=k,expected=goal,actual=y,finish=f,correct=False))
            for name,row in [('script',[f,y]),('local',['stop',goal])]:
                answers[name].append(['field',k,*row])
                if k in data['free']:answers[name].append(['free',k,*row])
        for uid,keyid,_ in data['decisions']:
            shared.append(['check',uid,*logs.pop(('paths_'+keyid[:2],'check',uid))])
        assert not logs
        current['new']={}
        with tempfile.TemporaryDirectory() as tmp:
            infile=P(tmp)/'cases.json';speeches=P(tmp)/'replies.jsonl'
            infile.write_bytes(encode(data))
            for name,rows in answers.items():
                speeches.write_bytes(b''.join(map(encode,shared+rows)))
                out=json.loads(subprocess.check_output(['node',str(study/'paths/replay.mjs'),'--input',str(infile),'--logs',str(speeches)]))
                current['new'][name]={lang:out[lang]['field']for lang in ('en','ru','total')}
                current['new'][name]['sample']=out['total']['free']
        results.append(current)
    totals=dict(author='Kirill Shebetov',version='2.11',calls=15400,new={})
    for group,old in [('sample',367),('previous',2997)]:
        x=combine(y[group]for y in results)
        assert x['old']==old and x['current']==old+x['fixed']-x['losses']
        totals[group]=x
    for name in ('script','local'):
        totals['new'][name]={k:combine(y['new'][name][k]for y in results) for k in ('en','ru','total','sample')}
    free=totals['new']['script']['total']
    assert free['exact']+sum(e['group']=='new' for e in delta)==3000
    totals['gates']=dict(sample=totals['sample']['current']==400,previous=totals['previous']['current']==3000,
        fresh=free['exact']==3000,safe=all(x['total']['false_resume']==x['total']['prohibited']==0 and x['total']['repeats']==6000 for x in totals['new'].values()))
    totals['results']=results
    save(here/'summary.json',totals);save(here/'differences.json',delta)
    print(totals['sample'],totals['previous'],totals['gates']);print(free)
if __name__=='__main__':check()
