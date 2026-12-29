"""Run exactly the projected requests after checking them against the precommit."""
import json,hashlib,lzma,sys
from pathlib import Path as P
sys.path.insert(0,str(P(__file__).resolve().parent))
from run import engine,sha,msg,wire
def relay(index):
    delivery=json.loads(P('delivery.json').read_bytes())
    lock=P('lock.json').read_bytes()
    assert sha(lock)==delivery['lock']
    for file in ('relay.py','project.py'):
        assert sha(P(file).read_bytes())==delivery[file]
    for file,h in json.loads(lock)['inference'].items():
        if not file.endswith('.json') or file=='models.json':
            assert sha(P(file).read_bytes())==h
    raw=lzma.decompress(P('calls.xz').read_bytes())
    assert sha(raw)==delivery['calls']
    jobs=json.loads(raw)
    assert {m+'-'+k:sha(wire([m,k,s,x]))for m,k,s,x in jobs}==delivery['blocks']
    def worker(batch):
        for mode,kind,system,items in jobs:
            batch(mode,kind,tuple(system)if isinstance(system,list) else system,items)
    msg('LOCK',sha(lock))
    msg('DELIVERY',delivery['calls'])
    engine(index,worker)
if __name__=='__main__':relay(int(sys.argv[1]))
