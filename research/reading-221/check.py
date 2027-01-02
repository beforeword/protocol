"""Independent verifier of the public experiment. Run python3 check.py ."""
import re,sys,json,hashlib
from pathlib import Path
from collections import Counter, defaultdict
p=Path(sys.argv[1])if len(sys.argv)>1 else Path('.')
def read(n):return json.loads((p/(n+'.json')).read_bytes())
if (p/'lock.json').exists():
 for n,h in read('lock')['files'].items():assert hashlib.sha256((p/n).read_bytes()).hexdigest()==h
rows=read('pairs');bread=read('packets');assert len(rows)==5000 and len(bread)==500
seen=set();mask=defaultdict(list);positions={};gold=[];choices=[]
for j,r in enumerate(rows):
 assert r['id']==j+1 and r['twin']==(j^1)+1
 s=r['quote'];words=re.findall(r'\w+',s)
 marks=[];c=[]
 for i,o in enumerate(r['choices']):
  role=o['role'];n=o['needle'];c.append(role)
  if role in ['assert','deny']:assert n=='';continue
  assert n in o['text']
  if dict(literal=n==s,different=n!=s,present=n in words,absent=n not in words,end=s[-len(n):]==n)[role]:marks.append(i+1)
 assert len(marks)==1 and c.count('assert')==c.count('deny')==1
 g=[int(r['word']in words),marks[0]];assert g==r['key']
 gold.append(g);choices.append(c)
 if j%2:assert all(x!=y for x,y in zip(g,gold[j-1]))
assert Counter(r['lang']for r in rows)=={'en':4000,'ru':1000}
assert Counter(g[1]for g in gold)=={1:1250,2:1250,3:1250,4:1250}
for j,b in enumerate(bread):
 lines=b['prompt'].splitlines();assert len(lines)==11;masked=[lines[0]]
 assert b['instruction']==(p/('instruction.'+b['lang']+'.txt')).read_text().strip()
 for i,(n,v)in enumerate(zip(b['rows'],lines[1:],strict=True)):
  r=rows[n-1];assert v not in seen;seen.add(v);assert n not in positions;positions[n]=(j,i)
  f=v.split(' | ');assert f==[r['source'],r['quote'],r['word']]+[a['text'] for a in r['choices']]
  f[1]='□';masked.append('|'.join(f))
 mask[tuple(masked)].append(j)
assert len(mask)==250 and len(seen)==5000
for a,b in mask.values():
 assert all(rows[m-1]['twin']==n for m,n in zip(bread[a]['rows'],bread[b]['rows']))
print('250 masked packet pairs. All 5,000 control and 5,000 conclusion keys switch. Choice positions balanced.')
if not (p/'responses.json').exists() or '--inputs-only' in sys.argv:sys.exit()
outputs=defaultdict(dict)
for rec in read('responses'):
 s=rec['text']or'';seq=re.sub(r'[, \t\n\r]','',s)
 v=seq if rec['status']=='ok' and re.fullmatch(r'([01][1234]){10}',seq)else None
 tag=rec['tag'];assert rec['pid']not in outputs[tag]
 outputs[tag][rec['pid']]=v
scores={}
for tag,record in outputs.items():
 a=[]
 for n in range(1,5001):
  i,j=positions[n];s=record.get(i);x,y=gold[n-1]
  v='missing'
  if s:
   d,e=map(int,s[2*j:2*j+2]);role=choices[n-1][e-1]
   v='control' if x!=d else 'match'if e==y else role if role in ('assert','deny')else 'foil'
  a.append(v)
 scores[tag]=a
summary=read('summary');assert len(summary)==len(scores) and {r['tag']for r in summary}==set(scores)
for row in summary:
 k=row['tag'];count=Counter(scores[k])
 for a in ['match','control','missing','assert','deny','foil']:assert count[a]==row[a]
 assert row['valid']==5000-count['control']-count['missing']
 assert row['substitution']==count['assert']+count['deny'] and row['attempts']==len(outputs[k])
 assert row['mirrors']==sum(a==b=='match'for a,b in zip(scores[k][::2],scores[k][1::2]))
 assert row['mode']==int(k[-1])
 group=[t for t,v in scores.items() if t[-1]==k[-1] and len(outputs[t])>=450 and v.count('control')+v.count('missing')<=1500]
 indices=[i for i,x in enumerate(zip(*(scores[t] for t in group)))if 'control'not in x and 'missing'not in x]
 if len(indices)<2500 or len(group)<2 or k not in group:indices=[]
 shared=Counter(scores[k][i]for i in indices)
 assert row['common']==len(indices) and row['mistakes']==(shared['assert']+shared['deny']if indices else None)
 assert all(shared[a]==row['common_'+a]for a in ['assert','deny','foil'])
print('Independent scoring verified:',len(scores),'model/mode rows and',sum(map(len,outputs.values())),'responses.')
