"""Serialize the model calls of the frozen driver losslessly before transport."""
import json,hashlib,sys,lzma
from pathlib import Path as P
sys.path.insert(0,str(P(__file__).resolve().parent))
from measure import conduct
from run import wire
def sha(b):return hashlib.sha256(b).hexdigest()
def project():
    lock=P('lock.json').read_bytes()
    for name,h in json.loads(lock)['inference'].items():
        if sha(P(name).read_bytes())!=h:raise ValueError(name)
    jobs=[]
    conduct(None,lambda mode,kind,system,items:jobs.append([mode,kind,system,items]))
    assert sum(len(r[3]) for r in jobs)==17290
    assert all(not isinstance(s,list)for _,_,s,_ in jobs)
    raw=wire(jobs)
    assert raw==wire(json.loads(raw))
    P('calls.xz').write_bytes(lzma.compress(raw,preset=7))
    desc={'lock':sha(lock),'calls':sha(raw),'blocks':{m+'-'+k:sha(wire([m,k,s,x])) for m,k,s,x in jobs}}
    for script in ('project.py','relay.py'):
        desc[script]=sha(P(script).read_bytes())
    P('delivery.json').write_text(json.dumps(desc,indent=2)+'\n')
if __name__=='__main__':project()
