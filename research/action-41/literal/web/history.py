"""Keep exactly the matched raw generation for each original error."""
from pathlib import Path
import json,hashlib
d=Path(__file__).resolve().parents[1]
def join(records):
    observed={}
    for folder,method in [('echo','echo'),('script','script')]:
        base=d/folder
        meta=json.loads((base/'responses.json').read_bytes())
        for i,info in enumerate(meta['models']):
            raw=(base/f'logs/m{i}.jsonl').read_bytes()
            assert hashlib.sha256(raw).hexdigest()==info['sha256']
            for mode,stage,key,finish,value,*rest in map(json.loads,raw.splitlines()):
                if mode=='sample' and stage==method:
                    assert (i,key,method) not in observed
                    observed[i,key,method]=value if finish=='stop'else None
    assert len(observed)==800
    for item in records:
        if item['kind']=='free':
            for method in ['echo','script']:item['new'][method]=observed[item['model'],item['id'],method]
            assert item['new']['echo']==item['desired']
