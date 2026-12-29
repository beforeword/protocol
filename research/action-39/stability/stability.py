"""Order sensitivity of the prior and current Llama operation selectors."""
import random,json,sys
from pathlib import Path as P
sys.path.insert(0,str(P(__file__).resolve().parent))
import trials as t
from run import engine,sha,msg,wire
def orders():
    groups=[['D%02d'%i,text]for i,(text,label)in enumerate(t.forms())]+json.loads(P('independent.json').read_bytes())
    assert len(groups)==170 and len(set(s for k,s in groups))==170
    for j in range(20):
        items=list(groups)
        random.Random(20261230+j).shuffle(items)
        yield j,items
def send(batch):
    cfg=json.loads(P('examples.json').read_bytes())
    assert cfg['examples']==[list(x)for x in t.m.OPS] and cfg['format']=='Classify this request: {}'
    for j,items in orders():
        for arm in (['old','new'] if j%2==0 else ['new','old']):
            fmt=cfg['format'] if arm=='new' else '{}'
            teach=[x for q,a in cfg['examples'] for x in (fmt.format(q),a)]
            batch('order'+str(j),arm,(P('operation.txt').read_text(),t.labels),
                  [[k,*teach,fmt.format(text)] for k,text in items])
if __name__=='__main__':
    pin=P('lock.json').read_bytes()
    for n,h in json.loads(pin)['inference'].items():assert sha(P(n).read_bytes())==h
    msg('LOCK',sha(pin))
    engine(1,send)
