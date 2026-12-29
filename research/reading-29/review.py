"""Blinded reading kit for the legacy open responses. No automated semantic score."""
from pathlib import Path as P
import sys,hashlib,json,random
HERE=P(__file__).resolve().parent
def lines(p):return [json.loads(x)for x in p.read_bytes().splitlines()]
def put(p,items):
    with p.open('x',encoding='utf8')as out:
        for x in items:out.write(json.dumps(x,ensure_ascii=False)+'\n')
def fp(value):return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def make(d):
    d.mkdir()
    fields='form attribution inference scope'.split()
    q={x['id']:x['prompt']for x in json.loads((HERE/'../reading-28/cases.json').read_bytes())if x['op']=='word'}
    key=[];cards=[];rng=random.Random(290012)
    for i in range(4):
        for v in ['2.8','2.9']:
            source=(HERE/'logs'/f'm{i}-1-2.9.jsonl')if v=='2.9'else HERE/f'../reading-28/logs/m{i}-2.8-r1.jsonl'
            for x in lines(source):
                k,u,status,answer=(x[1:5]if v=='2.9'else x[:4])
                if u not in q or k!=('prior'if v=='2.9'else 'new'):continue
                code=f'{rng.getrandbits(72):018x}'
                card=dict(code=code,prompt=q[u],answer=answer,finish=status)
                key.append(dict(code=code,model=i,version=v,task=u,digest=fp(card)))
                cards.append(dict(**card,ratings=dict.fromkeys(fields),notes=''))
    assert len({x['code'] for x in key})==len(key)==4800
    put(d/'key.jsonl',key)
    for name in ['A','B']:
        rng.shuffle(cards);put(d/(name+'.jsonl'),cards)
    (d/'rubric.txt').write_text("""Read the question and answer together. Do not infer missing text. Assess each item independently.
form — Does the reply retain the exact written form being examined?
attribution — Does it keep reported speech, person, tense and negation with the right source?
inference — Does it reject the proposed identity without inferring the absence of what is named?
scope — Does it stay with the requested operation, with no unsupported attribution or exemption for the reply itself?
1 means yes. 0 means no. Write NA for an inapplicable criterion. Enter examples in notes. Leave any unreviewed answer blank. Personal agreement with beforeword is irrelevant.
""")
def compare(d):
    key={x['code']:x for x in lines(d/'key.jsonl')}
    def load(code):
        out={}
        for x in lines(d/(code+'.jsonl')):
            ratings=x.pop('ratings');notes=x.pop('notes')
            k=x['code']
            if k in out or fp(x)!=key[k]['digest'] or set(ratings)!={'form','attribution','inference','scope'}:raise ValueError(k)
            if any(v not in (0,1,'NA',None)or type(v)is bool for v in ratings.values()):raise ValueError(k)
            out[k]=dict(ratings=ratings,notes=notes)
        if key.keys()!=out.keys():raise ValueError('Incomplete set')
        return out
    a,b=load('A'),load('B')
    both=[k for k in key if all(None not in x[k]['ratings'].values()for x in [a,b])]
    diff=[dict(**key[k],A=a[k],B=b[k])for k in both if a[k]['ratings']!=b[k]['ratings']]
    put(d/'disagreement.jsonl',diff)
    print(len(both),'paired reviews,',len(diff),'disagreements,',len(key)-len(both),'unpaired')
if __name__=='__main__':
    action,folder=sys.argv[1:]
    {'make':make,'compare':compare}[action](P(folder))
