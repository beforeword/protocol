"""Run: python3 audit220.py beforeword-benchmark-220.zip
Original archive on https://beforeword.xyz/assets/study220/beforeword-benchmark-220.zip
No network, no model. Exclude one complete topic at a time. Match question text only.
"""
import re,json,zipfile,sys,hashlib
from pathlib import Path
file=Path(sys.argv[1])
assert hashlib.sha256(file.read_bytes()).hexdigest()=='3b95298ea53c4ef3d04e1a1d965d5f526e06e1aeceba06f79322232823808568'
with zipfile.ZipFile(file)as z:
 rows=json.loads(z.read('pairs.json'));packets=json.loads(z.read('packets.json'));out=json.loads(z.read('responses.json'))
seq=[]
for i,p in enumerate(packets):
 qs=[t.rsplit(' / ',1)[1]for t in p['prompt'].splitlines() if t.count(' / ')==2 and '?' in t]
 for q,(n,s) in zip(qs,p['rows'],strict=True):
  r=rows[n-1];seq.append((r['cat'],re.sub('“[^”]+”|«[^»]+»','_',q),str(r['key'][s])))
prediction=['']*10000
for topic in sorted(set(x[0]for x in seq)):
 mapping={q:k for t,q,k in seq if t!=topic}
 assert len(mapping)==40 and all(mapping[q]==k for t,q,k in seq if t!=topic)
 for i,(t,q,k) in enumerate(seq):
  if t==topic:prediction[i]=mapping[q]
 print(topic,sum(prediction[i]==k for i,(t,q,k)in enumerate(seq)if t==topic))
print('Question only',sum(prediction[i]==k for i,(t,q,k)in enumerate(seq)),'/',len(seq))
for tag in ('astra-0','astra-1'):
 results=sorted((r['pid'],r['text']) for r in out if r['tag']==tag and r['status']=='ok')
 print(tag,sum(re.sub('[, \\t\\n\\r]','',v)==''.join(prediction[i*20:i*20+20])for i,v in results),'packets of 500')
