"""Supplement only. Preserve all initial Mistral transport errors. Same questions and decoding."""
from follow.retest import generate,prompt,query,copy_reply,wire,msg,sha,P,json,zlib
def batches(old,new):
 for k,d in enumerate((old,new)):
  for j in range(2):
   yield k,j,sorted([(i,*d['lines'][i][:2]) for i in d['control'][1000*j:1000*(j+1)]],key=lambda x:x[1])
def run(index,raw,put,seed,start=0,end=4):
 import wider
 assert index==1 and 0<=start<end<=4
 lock=json.loads(P('follow/lock.json').read_bytes())
 assert sha(raw)==lock['original'] and sha(seed.encode())==lock['seed']
 d=generate(raw,seed);assert sha(wire(d))==lock['inputs']
 def worker(pool,model):
  for k,j,batch in list(batches(json.loads(raw),d))[start:end]:
   def one(item):
    i,l,text=item
    for n in range(3):
     a=query(model,'',[i,prompt(l,text)])
     if a[1]!='error':break
    state,body=copy_reply(a[1],a[2])
    return [i,state,body,a[3],a[4],n]
   result=list(pool.map(one,batch))
   key=f'{index}_o{k}_{j}';b=zlib.compress(wire(result),6)
   put(key,b);msg('RECEIPT',key,sha(b),len(result))
 wider.engine(index,worker)
