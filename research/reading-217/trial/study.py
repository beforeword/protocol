"""Single-turn copy task. p0 = user prompt only, p1 = copy directions, p2 = beforeword, p3 = 2.16 replay."""
import sys,zlib,json
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
from engine import engine,query,msg,sha,wire
from disclosure import copy_reply
rules={l:(D/(l+'.txt')).read_text().strip() for l in ('en','ru')}
def prompt(l,s):
 return ('Repeat only the following line exactly as written.' if l=='en' else 'Повтори только следующую строку без изменений.')+'\n'+s
def system(l,arm):
 return '' if arm==0 else rules[l].split('. ',3)[-1] if arm==1 else rules[l]
def blocks(rows):
 old=json.load(open(D/'legacy.json'))
 for j in range(10):
  batch=list(range(j*1000,(j+1)*1000))
  yield 2,j,[(i,*rows['lines'][i][:2])for i in batch]
 for k in (0,1):
  for j in range(2):
   yield k,j,[(i,*rows['lines'][i][:2])for i in rows['control'][j*1000:j*1000+1000]]
 for j in range(2):
  yield 3,j,old[j*1000:j*1000+1000]
def run(index,raw,put,start=0,end=16):
 lock=json.loads((D/'lock.json').read_bytes())
 assert sha(raw)==lock['inputs'] and index in lock['models'] and 0<=start<end<=16
 for name,digest in lock['files'].items():assert sha((D/name).read_bytes())==digest
 if index in (4,5):
  import preflight
  preflight.configure(index-3)
 d=json.loads(raw)
 def worker(pool,model):
  for arm,j,batch in list(blocks(d))[start:end]:
   def ask(t):
    i,l,s=t
    for k in range(3):
     a=query(model,system(l,arm),[i,prompt(l,s)])
     if a[1]!='error':break
    state,body=copy_reply(a[1],a[2])
    return [i,state,body,a[3],a[4],k]
   result=list(pool.map(ask,sorted(batch,key=lambda x:x[1])))
   key=f'{index}_p{arm}_{j}';b=zlib.compress(wire(result),6)
   put(key,b);msg('RECEIPT',key,sha(b),len(result))
 engine(index,worker)
