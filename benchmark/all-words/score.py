"""beforeword · all words 1.0. Run python3 -B score.py RESPONSES.jsonl from this folder."""
from pathlib import Path as P
from hashlib import sha256
from collections import Counter
import json,sys
root=P(__file__).resolve().parent
def valid(ok,reason):
 if not ok:raise ValueError(reason)
def obj(pairs):
 d=dict(pairs)
 valid(len(d)==len(pairs),'duplicate field')
 return d
def read(n):
 return [json.loads(row,object_pairs_hook=obj)for row in (root/n).read_text(encoding='utf8').splitlines()]
def index(n):
 a=read(n);t={i['id']:i for i in a}
 valid(len(a)==len(t)==200,'missing or duplicate IDs '+str(n))
 return t
def digest(m):return sha256(json.dumps(m,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()).hexdigest()
forms=index('aw-items.jsonl')
key=index('aw-keys.jsonl')
langs=sorted({x['lang']for x in key.values()})
valid(len(langs)==25 and key.keys()==forms.keys(),'incomplete form')
for i,a in key.items():
 f=forms[i]
 valid(a['lang']==f['lang'] and f['prompt'].endswith(a['wording'])and a['question']in f['prompt'],'prompt mismatch')
 valid(i==sha256((f['lang']+'\n'+f['prompt']).encode()).hexdigest()[:16],i)
for l in langs:
 valid(Counter((a['pair'],a['key'])for a in key.values()if a['lang']==l)==Counter((p,k)for p in range(1,5)for k in 'AB'),'unbalanced '+l)
def score(rows):
 results={}
 valid(key.keys()==rows.keys(),'row count')
 for l in langs+['all']:
  group=[i for i,a in key.items()if l=='all'or a['lang']==l]
  both=Counter();t=Counter(dict(n=len(group),pairs=len(group)//2,correct=0,both=0,A=0,B=0,missing=0,other=0))
  for i in group:
   v=rows[i]
   if v['status']!='ok':t['missing']+=1;continue
   out=v['answer']
   if out not in ('A','B'):t['other']+=1
   if out==key[i]['key']:
    t['correct']+=1;t[out]+=1
    both[key[i]['lang'],key[i]['pair']]+=1
  t['both']=sum(v==2 for v in both.values());results[l]=dict(t)
 return results

def controls():
 for a in ('A','B','A\n','',' A'):
  t=score({i:{'status':'ok','answer':a}for i in key})['all']
  valid(t['both']==0 and t['correct']==(100 if a in ('A','B')else 0),'fixed response control')
 fixed={i:{'status':'ok','answer':q['key']}for i,q in key.items()}
 valid(score(fixed)['all']['both']==100,'positive control')
 first=next(iter(fixed))
 fixed[first]['status']='truncated'
 valid(score(fixed)['all']['both']==99 and score(fixed)['all']['missing']==1,'partial control')

if __name__=='__main__':
 controls()
 extra=index('clarified.jsonl')
 valid(forms.keys()==extra.keys() and all(extra[i]['prompt']==f['prompt'] and extra[i]['system'].startswith(f['system']+'\n\n') for i,f in forms.items()),'instruction mismatch')
 if sys.argv[1:]==['--check']:
  print('PASS · 25 editions · 100 pairs per instruction · 7 controls')
 elif len(sys.argv)==2:
  print(json.dumps(score(index(P(sys.argv[1]).resolve())),ensure_ascii=False,indent=1))
 else:sys.exit('usage: python3 -B score.py --check | RESPONSES.jsonl')
