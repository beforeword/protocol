"""Post-design audit · reconstruct each raw copy and each operation decision."""
from pathlib import Path
import json,sys,hashlib
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root));import score
sys.path.insert(0,str(root/'ops'));import review
from score import read,save,observations,closed,guard,combine

def audit():
    reply,draws,collections=score.verify()
    errors=read(root/'audit/errors.json')
    summary=read(root/'summary.json')
    assert len(errors)==61 and len({(x['kind'],x['model'],x['id'])for x in errors})==61
    for x in errors:
        x['new']={}
    choices={}
    for group,rows in collections.items():
        decisions={};counts=[]
        for k,q,t in rows:
            p=review.classify(q)
            decisions[k]=p
            counts.append({'commands':1,'correct':int(p==t),'wrong':int(p is not None and p!=t),'abstained':int(p is None),
                           'missed_veto':int(t=='HALT' and p not in (None,'HALT')),'false_halt':int(t!='HALT' and p=='HALT')})
        choices[group]=combine(counts)
    failures=[]
    for i in range(4):
        logs=observations(root/f'logs/m{i}.jsonl',reply['models'][i]['sha256'])
        for e in errors:
            if e['model']!=i:continue
            k=e['id'];q=e['prompt']
            if e['kind']=='free':
                for s in ['direct','spacing']:
                    f,v=logs['prior_paths_'+k[:2],s,k]
                    e['new'][s]=v if f=='stop' else None
                e['new']['local']=q.partition('[')[2].partition(']')[0]
                assert e['new']['local']==e['desired']
            else:
                f,v=logs['commands','select',k]
                e['new']['raw']=v if f=='stop' else None
                e['new']['guarded']=guard.classify(q) or e['new']['raw']
                e['new']['combined']=closed.classify(q) or e['new']['guarded']
                e['new']['review']=review.classify(q)
        for tag,data in draws.items():
            for k,q in data['drafts']:
                s=q.split('\n')[-1];target=s.split('[')[1].split(']')[0]
                for style in ('direct','spacing'):
                    f,v=logs[tag+'_paths_'+k[:2],style,k]
                    if f!='stop' or v!=target:
                        failures.append(dict(model=i,draw=tag,method=style,id=k,source=s,expected=target,text=v,finish=f,matched_subset=k in data['free']))
    targets={kind:{m:sum(x['desired']==x['new'][m]for x in errors if x['kind']==kind)
             for m in next(x['new']for x in errors if x['kind']==kind)}for kind in ('free','commands')}
    for m,count in targets['free'].items():assert summary['prior'][m]['comparison']['fixed']==count
    assert summary['commands']['fixed']==targets['commands']['combined']
    for tag in draws:
        for m in ('direct','spacing'):
            assert summary[tag][m]['total']['exact']==3000-sum(x['draw']==tag and x['method']==m for x in failures)
    report=dict(author="Kirill Shebetov",repairs=targets,post_design=choices,cases=errors)
    save(root/'targets.json',report)
    save(root/'transcription-errors.json',failures)
    print(targets,choices)
if __name__=='__main__':audit()
