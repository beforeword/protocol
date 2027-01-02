"""Supplement collection amendment after the first three calls. No request bodies change."""
import orrun as h
import sys
baseitems=h.items
def order(packets):
 # After 28 supplementary no-instruction packets, prioritize their missing
 # counterparts. Then alternate four EN pairs and one RU pair, preserving
 # the original within-language order. No response content enters the order.
 positions={n:i for i,p in enumerate(packets)for n in p['rows']}
 mate={i:positions[((p['rows'][0]-1)^1)+1]for i,p in enumerate(packets)}
 groups={k:[]for k in ('en','ru')}
 for i,p in enumerate(packets):
  if mate[i]>i:groups[p['lang']].append((i,mate[i]))
 out=[]
 for j in range(50):
  pairblock=groups['en'][j*4:j*4+4]+groups['ru'][j:j+1]
  out.extend(t for xy in pairblock for t in xy)
 first=list(range(28))
 todo=first+[mate[i]for i in first if mate[i]not in first]
 todo+= [i for i in out if i not in todo]
 assert sorted(todo)==list(range(500)) and all(mate[i] in todo[:100]for i in todo[:100])
 return todo
def amended(packets,route):
 if '--paired' in sys.argv:
  jobs={i:(n,c,i,k,body,max(cap,350_000_000)) for n,c,i,k,body,cap in baseitems(packets,route)if n=='grok'and c==0}
  for i in order(packets):yield jobs[i]
  return
 for n,c,i,k,body,cap in baseitems(packets,route):
  if n=='grok':
   yield n,c,i,k,body,max(cap,100_000_000)
def run():
 orig=h.spec
 def spec(p,z):
  h.items=baseitems
  try:return orig(p,z)
  finally:h.items=amended
 p=h.packs()
 z=h.read(h.LAB/'extra.json')['zdr']
 data=h.read(h.LAB/'extra.json');data.pop('frozen')
 h.check(orig(p,z)==data,'data mismatch')
 h.check(h.public()['grok']==z['grok'],'route mismatch')
 h.items=amended;h.spec=spec
 for n in ['opus','carbon']:
  r=h.read(h.OUT/'replies'/(n+'-1-0.json'))
  h.check(r['http']==403 and r['text']is None,'unexpected provider result')
 h.check(h.read(h.OUT/'replies'/'grok-1-0.json')['status']=='charge-exceeded','unexpected first packet')
 # First continuation used 12 workers. Adjust only concurrency after a graceful stop.
 # Never change packets, provider, price limits, request hashes or response selection.
 if '--parallel' in sys.argv or '--steady' in sys.argv:
  def fixed_spec(p,z):
   active=h.N
   h.N=12
   try:return spec(p,z)
   finally:h.N=active
  # After a burst of HTTP 429 responses, return to bounded concurrency.
  h.N=16 if '--steady' in sys.argv else 48
  h.spec=fixed_spec
 if '--paired' in sys.argv:
  seen,total=h.state()
  h.check(all(f'grok-1-{n}'in seen for n in range(500)),'missing first round')
  h.check(all((h.OUT/'replies'/(k+'.json')).exists()for k in seen),'outstanding calls')
  h.check(all(f'grok-0-{n}'in seen for n in range(28)),'missing first block')
  print('Paired continuation',len(seen),h.sha(h.wire(order(p))),flush=True)
 if '--pace' in sys.argv or '--paired' in sys.argv:
  # Space requests and wait before retrying a rate-limited call.
  # Same one retry at most, only when no reply was received.
  clock=h.time.monotonic
  lock=h.threading.Lock()
  gate=[0.]
  api=h.http
  def paced(path,token,body):
   with lock:
    s=gate[0]-clock()
    if s>0:h.time.sleep(s)
    gate[0]=clock()+2.6
   try:return api(path,token,body)
   except h.HTTPError as e:
    if e.code==429:
     v=str((e.headers or {}).get('Retry-After','0'))
     pause=max(21,int(v) if v.isdigit() else 0)
     with lock:gate[0]=max(gate[0],clock()+pause)
     print('Rate limit hold',pause,flush=True)
    raise
  original_send=h.send
  def send(task,token,out):return original_send(task,token,out,api=paced)
  h.send=send
 h.run(p,z,h.key())
if __name__=='__main__':run()
