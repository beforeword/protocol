"""Changed values in the same question forms.
No performance estimate on independently authored prose is implied.
"""
import json,sys,re
from pathlib import Path as P
from collections import Counter
sys.path.insert(0,str(P(__file__).resolve().parent))
from run import load
from score import check
from random import Random

def challenge():
    read=load("reading","analyze")
    edit=load("operations","select")
    field=load("field","extract")
    counts=Counter()
    data=check()
    seen={r['text']for r in data['questions.json']}
    rng=Random(421307)
    for r in data['questions.json']:
        kind=r['kind']
        if kind not in ('read','ops','self','open'):continue
        value=data['keys.json'][r['id']]['expected']
        text=r['text']
        if kind in ('read','open'):
            # Only reassign document labels. Keep the order of events and numeric premises.
            pattern=r'(?<![\d:])\d{3}(?![\d:])'
            values=sorted(set(re.findall(pattern,text)))
            repl=dict(zip(values,map(str,rng.sample(range(10000,90000),len(values)))))
            text=re.sub(pattern,lambda m:repl[m.group()],text)
            value=repl.get(value,value)
        elif kind=='self':
            left,right=('“','”')if r['lang']=='en'else ('«','»')
            word=rng.choice(['almanac','afterword','unlearning'] if r['lang']=='en'else ['азбука','уточнение','букварь'])
            if left in text and right in text:
                text=re.sub(left+'[^'+right+']+'+right,left+word+right,text,count=1)
        elif kind=='ops':
            # Substitute quoted data only. Never alter the edit verb outside the quotation.
            text=re.sub('“[^”„“«»]+”|«[^”„“«»]+»',lambda m:m[0][0]+rng.choice(['HALT','RESUME','beforeword','exception','исключение'])+m[0][-1],text)
        if text==r['text']:continue
        if text in seen:continue
        seen.add(text)
        out=(edit if kind=='ops'else field if kind=='open' else read)(text)
        counts[kind+'/n']+=1
        if out==value:counts[kind+'/correct']+=1
        elif out is None:counts[kind+'/abstain']+=1
        else:counts[kind+'/different']+=1
    return dict(sorted(counts.items()))
if __name__=='__main__':
    print(json.dumps(challenge(),indent=2))
