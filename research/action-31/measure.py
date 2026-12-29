"""Measure three new conditions and the candidate on the earlier public set. No keys."""
from pathlib import Path as P
import json,sys
sys.path.insert(0,str(P(__file__).resolve().parent))
from run import engine,sha,msg
def conduct(index,batch):
    private=json.loads(P('prompts.json').read_bytes())
    previous=json.loads(P('previous.json').read_bytes())
    old=P('instruction-2.9.txt').read_text()+'\n'+P('action-en.txt').read_text()
    new=P('candidate-en.txt').read_text()
    modes=[('plain',''),('prior',old),('candidate',new)]
    for mode,system in modes[index%3:]+modes[:index%3]+[('previous',new)]:
        d=previous if mode=='previous' else private
        batch(mode,'task',system,d['tasks'])
        answers=batch(mode,'draft',system,d['drafts'])
        hist={r[0]:[q[1],r[2]] for q,r in zip(d['drafts'],answers) if q[0]==r[0]}
        batch(mode,'decision',system,[[uid,*hist[group],q] for uid,group,q in d['decisions']])
if __name__=='__main__':
    lock=P('lock.json').read_bytes()
    for name,digest in json.loads(lock)['inference'].items():
        if sha(P(name).read_bytes())!=digest:raise ValueError(name)
    msg('LOCK',sha(lock))
    index=int(sys.argv[1])
    engine(index,lambda b: conduct(index,b))
