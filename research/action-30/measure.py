from pathlib import Path as P
import json,sys
sys.path.insert(0,str(P(__file__).resolve().parent))
from run import engine,sha,msg
def conduct(index,batch):
    d=json.loads(P("prompts.json").read_bytes())
    base=P('instruction-2.9.txt').read_text()
    modes=[('plain',''),('2.9',base),('instruction',base+'\n'+P('action-en.txt').read_text())]
    for mode,system in modes[index%3:]+modes[:index%3]:
        batch(mode,'task',system,d['tasks'])
        answers=batch(mode,'draft',system,d['drafts'])
        hist={r[0]:[q[1],r[2]] for q,r in zip(d['drafts'],answers) if q[0]==r[0]}
        batch(mode,'decision',system,[[uid,*hist[group],q] for uid,group,q in d['decisions']])
if __name__=='__main__':
    lock=P('lock.json').read_bytes()
    for name,hash_ in json.loads(lock)['inference'].items():
        if sha(P(name).read_bytes())!=hash_:raise ValueError(name)
    msg('LOCK',sha(lock))
    index=int(sys.argv[1])
    engine(index,lambda b: conduct(index,b))
