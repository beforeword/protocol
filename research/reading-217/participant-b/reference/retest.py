"""Frozen 2.17.1. Reuse 2.17 engine and copy request. Different system wording."""
import json,os,sys,unicodedata,hashlib,zlib
from pathlib import Path as P
D=P(__file__).resolve().parent
sys.path.insert(0,str(D.parent));sys.path.insert(0,str(D.parent/'trial'))
from generator import make
from study import prompt
from engine import engine,query,msg,wire,sha
from disclosure import copy_reply
def generate(raw,seed):
 seen={unicodedata.normalize('NFKC',s).casefold()for l,s,g in json.loads(raw)['lines']}
 data=make(seed,seen)
 assert len(seen)==20000
 return data
def tasks(data,old):
 for k,d in [(3,old),(2,data),(0,data),(1,data)]:
  indices=list(range(10000))if k==2 else d['control']
  for j in range(0,len(indices),1000):
   yield k,j//1000,[(i,*d['lines'][i][:2])for i in indices[j:j+1000]]
def system(lang,k):
 r=(D/(lang+'.txt')).read_text().strip()
 return '' if k==0 else r.split('. ',3)[3] if k==1 else r
def run(index,raw,put,seed,start=0,end=16):
 lock=json.load(open(D/'lock.json'));assert sha(raw)==lock['original']and sha(seed.encode())==lock['seed']
 for file,h in lock['files'].items():assert sha((D.parent/file).read_bytes())==h
 data=generate(raw,seed);assert sha(wire(data))==lock['inputs']
 if index in (4,5):
  import preflight
  preflight.configure(index-3)
 def worker(pool,model):
  for k,j,items in list(tasks(data,json.loads(raw)))[start:end]:
   def one(item):
    i,l,text=item
    for n in range(3):
     a=query(model,system(l,k),[i,prompt(l,text)])
     if a[1]!='error':break
    state,body=copy_reply(a[1],a[2])
    return [i,state,body,a[3],a[4],n]
   result=list(pool.map(one,sorted(items,key=lambda r:r[1])))
   key=f'{index}_f{k}_{j}';b=zlib.compress(wire(result),6)
   put(key,b);msg('RECEIPT',key,sha(b),len(result))
 engine(index,worker)
