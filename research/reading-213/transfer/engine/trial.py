"""Kirill Shebetov · beforeword.xyz · model-side measurement. No evaluation keys."""
import os,sys,json,math,hashlib
from pathlib import Path as P
here=P(__file__).resolve().parent
sys.path.insert(0,str(here))
if (here.parent.parent/'engine/run.py').is_file():sys.path.append(str(here.parent.parent/'engine'))
import run

def sha(b):return hashlib.sha256(b).hexdigest()
def wire(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
def sort_key(s):return sha(s.encode())
def load(p):return json.loads(p.read_bytes())
def mirror(x):
    q,a,b=x.split('\n')
    assert a.startswith('A. ')and b.startswith('B. ')and a[3:]!=b[3:]
    return q+'\nA. '+b[3:]+'\nB. '+a[3:]
def pack(old,new,gate):
    def enc(group):
        assert len(group)==len({r['text']for r in group})==6000
        out={}
        for lang in ['en','ru']:
            ts={r['text']for r in group if r['lang']==lang}
            assert len(ts)==3000 and all(mirror(x)in ts for x in ts)
            out[lang]=sorted(x for x in ts if x<mirror(x))
        return out
    assert len(gate)==len({r['id'] for r in gate})==4000
    return {'historical':enc(old),'unseen':enc(new),'decisions':[[r['id'],r['text']]for r in gate]}
def expand(group,lang):
    texts=group[lang]
    expanded=texts+[mirror(x)for x in texts]
    assert len(set(expanded))==len(expanded)==3000
    return [[sort_key(x),x]for x in sorted(expanded,key=sort_key)]

transport=run.call
def measure(path,body=None,timeout=210):
    if path!='v1/chat/completions' or not body:return transport(path,body,timeout)
    prompt=json.loads(body)
    if prompt['messages'][0] != {'role':'system','content':'Answer with A or B.'}:
        return transport(path,body,timeout)
    prompt.update(logprobs=True,top_logprobs=12)
    response=transport(path,run.wire(prompt),timeout)
    choice=response['choices'][0]
    letter=choice['message'].get('content')
    if choice.get('finish_reason')!='stop' or letter not in ('A','B'):return response
    # Preserve the emitted letter and the gap used by Core. A clipped gap
    # or an absent top-12 alternative is never used as a confidence value.
    info=(choice.get('logprobs')or{}).get('content')or[]
    obs=[o for o in info if o.get('token')==letter]
    tag='?'
    if len(obs)==len(info)==1:
        top=obs[0].get('top_logprobs')or[]
        values={k:[v.get('logprob')for v in top if v.get('token')==k]for k in ('A','B')}
        if all(len(a)==1 and type(a[0])in (int,float) and math.isfinite(a[0]) for a in values.values()):
            gap=round((values['A'][0]-values['B'][0])*32)
            tag=str(gap)if abs(gap)<1000 else '!'
    choice['message']['content']=letter+tag
    return response
def send(batch,base=None):
    folder=base or P.cwd()
    data=load(folder/'input.json')
    permit=load(folder/'permit.json')
    old=load(folder/'prior.json')
    batch('count','gate',(permit['system'],permit['labels']),[[k,*permit['examples'],q]for k,q in data['decisions']])
    for source in ['unseen','historical']:
        for lang in ('en','ru'):
            items=expand(data[source],lang)
            key=source+lang
            batch('plain',key,('Answer with A or B.',['A','B']),items)
            batch('v213',key,(old[lang],['A','B']),items)

if __name__=='__main__':
    lock=load(P('input-lock.json'))
    for path,digest in lock.items():assert sha(P(path).read_bytes())==digest
    run.msg('LOCK',sha(P('input-lock.json').read_bytes()))
    run.call=measure
    run.engine(int(sys.argv[1]),send)
