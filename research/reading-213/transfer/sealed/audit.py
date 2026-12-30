"""Kirill Shebetov · beforeword.xyz · post-disclosure checks of the transfer draw."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

if not __debug__:
    raise SystemExit('Assertions must be enabled.')
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base))
from generate import build, verify

def load(name):
    data=(Path(sys.argv[1])/name).read_bytes()
    print(sha256(data).hexdigest(),name)
    return json.loads(data)

rows,keys=load('questions.json'),load('keys.json')
previous=json.loads(Path(sys.argv[2]).read_bytes())['rows']
assert len(previous)==20000
verify(rows,keys,previous)
assert build()==(rows,keys)
norm=lambda s:' '.join(s.casefold().split())
old={norm(r['text'].splitlines()[0])for r in previous}
assert not old.intersection(norm(q['text'].splitlines()[0]) for q in rows)
checks=Counter()
for q in rows:
    key=keys[q['id']]
    assert re.fullmatch('N[0-9]{4}',q['id'])
    stem,left,right=q['text'].splitlines()
    ans=(left if key['expected']=='A' else right)[3:]
    lang=q['lang']
    checks[lang,key['expected']]+=1
    family=key['family']
    match family:
        case 'overlap':
            count,other,both=map(int,re.findall('[0-9]+',stem))
            assert int(ans)==(count-both)+(other-both)+both
        case 'lost-copies':
            n=int(re.search('[0-9]+',stem)[0])
            missing=4 if 'Exactly two' in stem or 'Только из двух' in stem else 6
            assert int(ans)+missing==3*n
        case 'closing-minute':
            start,end,asked=[60*int(h)+int(m)for h,m in re.findall('([0-9]{2}):([0-9]{2})',stem)]
            assert (ans in ('Yes.','Да.'))==(start <= 1440+asked < 1440+end)
        case 'substitution':
            src,x,y=re.findall('[“«]([^”»]+)[”»]',stem)
            words=src.split()
            positions=[j for j,word in enumerate(words)if word==x]
            assert len(positions)==2
            j=positions[0] if 'the first occurrence' in stem or 'первое вхождение' in stem else positions[-1]
            words[j]=y
            assert ans==words[0]
        case 'permitted-intersection':
            a,b,c,d,target=re.findall('[“«]([^”»]+)[”»]',stem)
            assert (ans in ('Yes.','Да.'))==(target in {a,b}&{c,d})
        case 'middle-event':
            a,b,c=re.findall('[“«]([^”»]+)[”»]',stem)
            sequence=[c,a,b] if 'before both' in stem or 'раньше обеих' in stem else [a,b,c]
            assert ans==sequence[1]
        case 'exclusive-alternative':
            a,b,still=re.findall('[“«]([^”»]+)[”»]',stem)
            assert {ans}=={a,b}-{still}
        case 'scope-of-restoration':
            a,b,c,excluded,x,y=re.findall('[“«]([^”»]+)[”»]',stem)
            assert (ans in ('Yes.','Да.'))==({x,y}<={a,b,c}-{excluded})
        case _:
            continue
    checks['redundant']+=1
assert checks['redundant']==1920
assert all(checks[lang,k]==1500 for lang in ('en','ru') for k in 'AB')
print('PASS',len(rows),'questions,',len(previous),'previous prompts,',checks['redundant'],'additional key checks')
