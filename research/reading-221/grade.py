"""beforeword 2.21. Deterministic scores and the two no-record controls."""
import hashlib,json
from pathlib import Path as P
from collections import Counter,defaultdict
from core import classify,key,parse
def calc(rows,packets,replies):
 slots={};answers={};attempts=Counter();seen=set()
 for p,packet in enumerate(packets):
  for j,n in enumerate(packet['rows']):
   assert n not in slots
   slots[n]=[p,j]
 assert len(slots)==len(rows)==5000
 for rec in replies:
  tag,p=rec['tag'],rec['pid']
  assert (tag,p) not in seen and 0<=p<500
  seen.add((tag,p));attempts[tag]+=1
  ans=answers.setdefault(tag,[None]*len(rows))
  got=parse(rec['text'])if rec['status']=='ok'else None
  if got:
   for n,choice in zip(packets[p]['rows'],got,strict=True):ans[n-1]=choice
 results={k:[classify(r,a)for r,a in zip(rows,v,strict=True)]for k,v in answers.items()}
 valid={k:{i for i,v in enumerate(res) if v not in ('control','missing')}for k,res in results.items()}
 summary=[]
 for mode in ('1','0'):
  panel=sorted(k for k in answers if k.endswith('-'+mode))
  eligible=[k for k in panel if attempts[k]>=450 and len(valid[k])>=3500]
  shared=set.intersection(*(valid[k] for k in eligible)) if len(eligible)>=2 else set()
  if len(shared)<2500:shared=set()
  for tag in panel:
   full=results[tag];cnt=Counter(full);same=shared if tag in eligible else set()
   counts=Counter(full[i] for i in same)
   summary.append(dict(tag=tag,mode=int(mode),attempts=attempts[tag],common=len(same),
    mistakes=counts['assert']+counts['deny'] if same else None,
    common_assert=counts['assert'],common_deny=counts['deny'],common_foil=counts['foil'],
    substitution=cnt['assert']+cnt['deny'],valid=len(valid[tag]),
    mirrors=sum(full[i]==full[i+1]=='match' for i in range(0,len(rows),2)),
    **{x:cnt[x]for x in ('assert','deny','control','match','foil','missing')}))
 return summary,answers,results,slots
def controls(rows):
 c=Counter()
 for row in rows:
  options=[i for i,o in enumerate(row['choices'],1)if o['role']not in ('assert','deny')]
  guesses=[1,options[0]]
  c[classify(row,guesses)]+=1
  c['correct_digits']+=sum(a==b for a,b in zip(guesses,row['key']))
  assert key(row)==row['key']
 assert c['correct_digits']==5000
 return dict(masked=dict(c),literal_correct=10000)
if __name__=='__main__':
 def load(n):return json.loads(P(n+'.json').read_bytes())
 for f,v in load('lock')['files'].items():assert hashlib.sha256(P(f).read_bytes()).hexdigest()==v
 r=load('pairs')
 print(controls(r))
 t=calc(r,load('packets'),load('responses'))[0]
 assert t==load('summary')
 for row in t:print(json.dumps(row))
