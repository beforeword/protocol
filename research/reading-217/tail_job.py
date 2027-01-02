"""Resume only the two missing Llama blocks from the logged 25-minute jobs."""
from pathlib import Path as P
import sys,json,zlib
from follow.retest import engine,wire,sha,query,msg,copy_reply,generate,tasks,prompt,system as new
from study import system as original,blocks
def run(index,raw,put,seed,start=15,end=16):
 assert index==2 and start==15 and end==16
 lock=json.loads(P('follow/lock.json').read_bytes())
 for name,h in lock['files'].items():assert sha(P(name).read_bytes())==h
 for name,h in json.loads(P('trial/lock.json').read_bytes())['files'].items():assert sha(P('trial',name).read_bytes())==h
 assert sha(raw)==lock['original']and sha(seed.encode())==lock['seed']
 a=json.loads(raw);b=generate(raw,seed);assert sha(wire(b))==lock['inputs']
 def worker(pool,model):
  for key,row,sys_prompt in [('2_p3_1',list(blocks(a))[15],original),('2_f1_1',list(tasks(b,a))[15],new)]:
   arm,j,batch=row
   assert arm==int(key[3]) and j==1
   def one(item):
    i,l,text=item
    for n in range(3):
     ret=query(model,sys_prompt(l,arm),[i,prompt(l,text)])
     if ret[1]!='error':break
    state,body=copy_reply(ret[1],ret[2])
    return [i,state,body,ret[3],ret[4],n]
   result=list(pool.map(one,sorted(batch,key=lambda x:x[1])))
   packed=zlib.compress(wire(result),6);put(key,packed);msg('RECEIPT',key,sha(packed),len(result))
 engine(index,worker)
