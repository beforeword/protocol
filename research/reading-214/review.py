"""Blind review of the same 20 first-turn questions in all complete arms."""
import hashlib,json,sys,zlib
from pathlib import Path as P
from collections import Counter
from tasks.open_score import scope
def sha(b):return hashlib.sha256(b).hexdigest()
def pick(data,order):
    # Reserve one bilingual semantic question per domain from the first matched block.
    chosen=[]
    for d in sorted(set(r['domain'] for r in data.values())):
        available={}
        for i,key in enumerate(order[:1000]):
            r=data[key]
            if r['domain']!=d or scope(r)!='review':continue
            # Labels balanced in each bilingual contrast, keyed independently of any predictions.
            k=(r['group'],r['probe_key'])
            available.setdefault(k,{})[r['lang']]=i
        pairs=[v for v in available.values() if set(v)=={'ru','en'}]
        chosen.extend(min(pairs,key=lambda v:sha(('214-audit/'+order[v['en']]).encode())).values())
    assert len(set(chosen))==20
    return sorted(chosen)
def run():
    data={x['id']:x for x in map(json.loads,P('tasks/heldout.jsonl').read_bytes().splitlines())}
    order=json.loads(P('mapping.json').read_bytes())
    positions=pick(data,order)
    ids=[order[i] for i in positions]
    print('selection',sha(('\n'.join(ids)+'\n').encode()),len(ids))
    if len(sys.argv)<=1:return
    where=P('audit');where.mkdir(exist_ok=True)
    salt=where/'private.seed'
    if not salt.exists():
        import secrets
        salt.write_bytes(secrets.token_bytes(32))
    for idx in map(int,sys.argv[1:]):
        bundle=[];truth={}
        for arm in range(3):
            rows=[[x for x in json.loads(zlib.decompress(P(f'evidence/{idx}_{kind}{arm}_0').read_bytes()))] for kind in 'of']
            for i in positions:
                q=data[order[i]]
                token=sha(salt.read_bytes()+f'{idx}:{arm}:{i}'.encode())[:10]
                truth[token]=[idx,arm,i,q['domain'],q['lang']]
                bundle.append(dict(id=token,question=q['prompt'],response=rows[0][i],followup=q['followup'],reply=rows[1][i]))
        (where/f'truth{idx}.json').write_text(json.dumps(truth))
        (where/f'set{idx}.jsonl').write_text(''.join(json.dumps(v,ensure_ascii=False)+'\n' for v in sorted(bundle,key=lambda x:x['id'])))
    if len(sys.argv)==4:
        entries=[s for j in [0,1,2] for s in (where/f'set{j}.jsonl').read_text().splitlines()]
        for n in range(2):
            entries.sort(key=lambda s:sha((str(n)+s[:24]).encode()))
            (where/f'blind{n}.jsonl').write_text('\n'.join(entries)+'\n')
if __name__=='__main__':run()
