"""Follow-up selection only. Reuse no scores and read no labels here."""
from pathlib import Path as P
import sys,json
sys.path.insert(0,str(P(__file__).resolve().parent))
import contrast as c
from run import msg,engine,sha
def send(batch):
    pick=json.loads(P('selection.json').read_bytes())['pick']
    fmt=json.loads(P('examples.json').read_bytes())['format']
    forms=[['D%02d'%i,text] for i,(text,label)in enumerate(c.t.forms())]+json.loads(P('independent.json').read_bytes())
    challenge=json.loads(P('challenge.json').read_bytes())
    assert len({q for _,q in forms+challenge})==270
    for name,v in [('candidate',pick),('primary',0)]:
        system,ops=c.variant(v)
        demo=[x for q,a in ops for x in (fmt.format(q),a)]
        def submit(mode,pairs):
            batch(mode,name,(system,c.t.labels),[[k,*demo,fmt.format(q)]for k,q in pairs])
        submit('challenge',challenge)
        submit('seen',forms)
        if name=='candidate':
            for mode,pairs in json.loads(P('paired.json').read_bytes()).items():submit(mode,pairs)
if __name__=='__main__':
    lock=P('lock.json').read_bytes()
    for n,h in json.loads(lock)['files'].items():assert sha(P(n).read_bytes())==h
    msg('LOCK',sha(lock));engine(int(sys.argv[1]),send)
