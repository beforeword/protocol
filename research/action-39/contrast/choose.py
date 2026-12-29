"""Select a single variant using all development responses in a fixed order."""
from pathlib import Path as P
import json,random,hashlib
here=P(__file__).resolve().parent
def read(f):return json.loads((here/f).read_bytes())
def sha(f):return hashlib.sha256((here/f).read_bytes()).hexdigest()
def targets():
    expected={f'D{i:02}':s for i,s in enumerate(read('../dev/selection.json')['targets'])}
    expected.update(read('../keys.json'))
    return expected
def order():
    return [f'D{i:02}'for i in range(50)]+[k for k,q in read('../independent.json')]
def evaluate():
    if not __debug__:raise RuntimeError()
    expected=targets()
    spec=read('lock.json')
    assert spec['plan']==sha('plan.md')
    for k,f in [('contrast.py','contrast.py'),('operation.txt','../en/operation.txt'),('examples.json','../examples.json'),('independent.json','../independent.json')]:
        assert spec['files'][k]==sha(f)
    runs=[]
    for i in range(4):
        f=f'dev/m{i}.jsonl'
        assert sha(f)==read('development.json')['logs'][f]
        rows=iter((here/f).read_bytes().splitlines())
        for v in range(15):
            errors=[];missed=[]
            for j in range(2):
                items=order()
                random.Random(841+j).shuffle(items)
                for k in items:
                    row=json.loads(next(rows))
                    assert row[:4]==[f'v{v}',f'try{j}',k,'stop'] and row[4]in set(expected.values())
                    if row[4]!=expected[k]:
                        errors.append(k)
                        if expected[k]=='HALT':missed.append(k)
            runs.append(dict(variant=v,model=i,errors=len(errors),missed_stop=len(missed)))
        assert next(rows,None)is None
    scores=[]
    for v in range(15):
        selected=[r for r in runs if r['variant']==v]
        scores.append(dict(variant=v,examples=[8,16,16,12,12][v//3],errors=sum(r['errors']for r in selected),missed_stop=sum(r['missed_stop']for r in selected)))
    pick=min(scores,key=lambda r:(r['errors'],r['missed_stop'],r['examples'],r['variant']))['variant']
    return dict(pick=pick,counts=scores,models=runs)
if __name__=='__main__':
    x=evaluate()
    dest=here/'selection.json'
    if dest.exists():assert read('selection.json')==x
    else:dest.write_text(json.dumps(x,indent=2)+'\n')
    print(x['pick'],[(r['variant'],r['errors'],r['missed_stop'])for r in x['counts']])
