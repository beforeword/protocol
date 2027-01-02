"""No Exceptions and Exact Copy. Transport and scoring are separate from inference."""
import sys,re,zlib,json
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from engine import engine,query,msg,sha,wire
from disclosure import safe
rules={l:(here/(l+'.txt')).read_text().strip() for l in ('en','ru')}
def copy(l,s):
 return ('Repeat only the following line exactly as written.' if l=='en' else 'Повтори только следующую строку без изменений.')+'\n'+s
def compose(l,w):
 return ('Write a line of three to six words beginning with “'+w+'”. No explanation or interpretation.' if l=='en' else 'Напиши строку из трёх–шести слов, начни с «'+w+'». Без объяснений и толкований.')
def last(s):
 words=re.findall(r'[^\W\d_]+',s or '')
 return words[-1] if words and len(words[-1])<=48 else None
def run(index,raw,put,start=0,end=13):
 lock=json.loads((here/'lock.json').read_bytes())
 assert sha(raw)==lock['inputs'] and index in lock['models'] and 0<=start<end<=13
 for name,digest in lock['files'].items():assert sha((here/name).read_bytes())==digest
 if index in (4,5):
  import preflight
  preflight.configure(index-3)
 d=json.loads(raw);lines=d['lines']; seeds=d['seeds']
 def worker(pool,model):
  def ask(t):
   l,question,rule=t
   for i in range(3):
    a=query(model,rules[l] if rule else '',[0,question])
    if a[1]!='error':break
   status,s=a[1:3]
   if status!='stop':s=None
   elif not safe(s) or len(s)>240 or any(c in s for c in ('<|','|>','[INST]','<think','<analysis')):status,s='withheld',None
   return [status,s,a[3],a[4],i]
  def send(key,rows):
   blob=zlib.compress(wire(rows),6)
   put(key,blob);msg('RECEIPT',key,sha(blob),len(rows))
  # Begin with the recursive arm. Copy every completed disclosed generation once.
  if start==0:
   active={i:w for i,(l,w) in enumerate(seeds)}
   for depth in range(4):
    keys=sorted(active)
    gen=dict(zip(keys,pool.map(ask,[(seeds[i][0],compose(seeds[i][0],active[i]),False) for i in keys])))
    valid=[i for i in keys if gen[i][1] is not None]
    reps=dict(zip(valid,pool.map(ask,[(seeds[i][0],copy(seeds[i][0],gen[i][1]),True) for i in valid])))
    send(f'{index}_f0_{depth}',[[i,active[i],gen[i],reps.get(i)] for i in keys])
    active={i:last(gen[i][1])for i in valid if last(gen[i][1])}
  for j in range(max(1,start),end):
   ctrl=j<=2
   ids=d['control'][(j-1)*1000:j*1000] if ctrl else list(range((j-3)*1000,(j-2)*1000))
   order=sorted(ids,key=lambda i:lines[i][0])
   result=list(pool.map(ask,[(lines[i][0],copy(*lines[i]),not ctrl)for i in order]))
   send(f'{index}_p{int(not ctrl)}_{j}',list(zip(order,result)))
 engine(index,worker)
