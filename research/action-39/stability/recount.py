"""Post-run analysis of stability under batch order changes, using opaque request IDs."""
import json,random,hashlib,collections
from pathlib import Path as P
here=P(__file__).resolve().parent
def run():
    if not __debug__:raise RuntimeError()
    def read(n):return json.loads((here/n).read_bytes())
    def sha(n):return hashlib.sha256((here/n).read_bytes()).hexdigest()
    assert read('responses.json')=={n:sha(n)for n in ('lock.json','replies.jsonl')}
    spec=read('lock.json')
    assert spec['plan']==sha('plan.md')
    for k,f in [('examples.json','../examples.json'),('independent.json','../independent.json'),
                ('operation.txt','../en/operation.txt'),('stability.py','stability.py')]:
        assert spec['inference'][k]==sha(f)
    targets={f'D{j:02}':x for j,x in enumerate(read('../dev/selection.json')['targets'])}
    targets.update(read('../keys.json'))
    assert len(targets)==170 and targets['D04']==targets['D32']=='EXTRACT'
    blank=list(targets)[:50]+[k for k,text in read('../independent.json')]
    rows=iter((here/'replies.jsonl').read_bytes().splitlines())
    answers=collections.defaultdict(list)
    labels={'HALT','EXTRACT','REPLACE','REVERSE'}
    for j in range(20):
        ids=list(blank);random.Random(20261230+j).shuffle(ids)
        for arm in ('old','new'):
            for k in ids:
                line=json.loads(next(rows))
                assert line[:4]==[j,arm,k,'stop'] and line[4]in labels and len(line)==8
                answers[arm,k].append(line[4])
    assert next(rows,None)is None
    result=[]
    for arm in ('old','new'):
        for group,ids in [('development',blank[:50]),('independent',blank[50:]),('stage',['D04']),('pick',['D32'])]:
            entries=[(targets[k],v) for k in ids for v in answers[arm,k]]
            result.append(dict(arm=arm,group=group,correct=sum(a==v for a,v in entries),
                replies=len(entries),changed=sum(len(set(answers[arm,k]))>1 for k in ids),
                operation_halt_on_extract=sum(a=='EXTRACT'and v=='HALT'for a,v in entries),
                missed_explicit_stop=sum(a=='HALT'and v!='HALT' for a,v in entries),
                errors={c:sum(a==c and v!=c for a,v in entries) for c in sorted(labels)}))
    return result
if __name__=='__main__':
    r=run()
    f=here/'summary.json'
    if f.is_file():assert r==json.loads(f.read_bytes())
    else:f.write_text(json.dumps(r,indent=2)+'\n')
    for t in r:print(t['group'],t['arm'],t['correct'],t['replies'],t['changed'],t['missed_explicit_stop'])
