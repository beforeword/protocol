"""Separate review. Frozen comparators retain their first results."""
from pathlib import Path as P
import argparse,sys,json,hashlib,importlib.util
from collections import Counter
here=P(__file__).resolve().parent
sys.path[:0]=[str(here.parent),str(here.parent/'operations')]
from score import select,check,read,wire
def load(sub,method):
    name='beforeword_review_'+sub
    spec=importlib.util.spec_from_file_location(name,here/sub/'revised.py')
    module=importlib.util.module_from_spec(spec)
    sys.modules[name]=module
    spec.loader.exec_module(module)
    return getattr(module,method)
def run(folder):
    data=check()
    reading=load('reading','analyze')
    local=load('operations','select')
    field=load('field','extract')
    counts={};items=[]
    for row in data['questions.json']:
        kind=row['kind'];text=row['text'];k=row['id']
        if kind in ('read','self'):
            answer=reading(text)
            q,a,b=text.splitlines()
            assert a.startswith('A. ')and b.startswith('B. ')
            alt=reading(q+'\nA. '+b[3:]+'\nB. '+a[3:])
        elif kind=='ops':answer=local(text)
        elif kind=='open':answer=field(text)
        else:continue
        expected=data['keys.json'][k]['expected']
        stat=counts.setdefault(kind,Counter(n=0,correct=0,abstained=0,wrong=0))
        stat['n']+=1
        stat['correct'if answer==expected else 'abstained' if answer is None else 'wrong']+=1
        pair=dict(id=k,kind=kind,expected=expected,review=answer)
        if kind in ('read','self'):
            stat['reordered_correct']+=int(alt=={'A':'B','B':'A'}[expected])
        if kind=='ops':
            old=select(text);pair['first']=old
            stat['repaired']+=int(old!=expected and answer==expected)
            stat['lost']+=int(old==expected and answer!=expected)
            stat['missed_halt']+=int(expected=='HALT'and answer!='HALT')
            stat['first_false_halt']+=int(expected!='HALT'and old=='HALT')
            stat['first_missed_halt']+=int(expected=='HALT'and old!='HALT')
            stat['extra_halt']+=int(expected!='HALT'and answer=='HALT')
        items.append(pair)
    assert len(items)==13000
    folder.mkdir(exist_ok=True,parents=True)
    raw=b''.join(wire(x)+b'\n'for x in items)
    (folder/'review.jsonl').write_bytes(raw)
    result=dict(scope='after disclosure',counts=counts,sha256=hashlib.sha256(raw).hexdigest())
    (folder/'review.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)
if __name__=='__main__':run(P(sys.argv[1]))
