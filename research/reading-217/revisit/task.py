"""Post hoc 2.16 replay using 2.17.1 phrasing, on all 2,000 positions per model."""
from follow.retest import prompt,engine,query,copy_reply,wire,msg,sha,P,json,zlib,system
def run(index,raw,put,seed,start=0,end=2):
 assert index in (0,1,2,4,5) and 0<=start<end<=2
 d=P('trial');b=(d/'legacy.json').read_bytes()
 assert sha(b)==json.loads((d/'lock.json').read_bytes())['files']['legacy.json']
 for name,h in json.loads(P('follow/lock.json').read_bytes())['files'].items():assert sha(P(name).read_bytes())==h
 if index in (4,5):
  import preflight
  preflight.configure(index-3)
 def worker(pool,model):
  for j in range(start,end):
   batch=json.loads(b)[j*1000:(j+1)*1000]
   def one(item):
    i,l,text=item
    for n in range(3):
     a=query(model,system(l,3),[i,prompt(l,text)])
     if a[1]!='error':break
    state,body=copy_reply(a[1],a[2])
    return [i,state,body,a[3],a[4],n]
   result=list(pool.map(one,sorted(batch,key=lambda x:x[1])))
   key=f'{index}_o3_{j}';b2=zlib.compress(wire(result),6)
   put(key,b2);msg('RECEIPT',key,sha(b2),len(result))
 engine(index,worker)
