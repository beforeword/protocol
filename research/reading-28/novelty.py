"""Recheck normalized prompt identity offline. Rebuild the index with a previous Hub snapshot."""
from pathlib import Path
import json,hashlib,sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from prepare import norm,build
def fingerprint(s):return hashlib.sha256(norm(s).encode()).hexdigest()
def rebuild(folder):
    import pyarrow.parquet as pq
    past=set()
    for table,key in [('prompts','prompt'),('comparison48','question'),('routing22','question'),('routing22','user_message'),('instruction25','question'),('wave'+'68','prompt')]:
        past.update(fingerprint(t[key]) for t in pq.read_table(folder/(table+'.parquet'),columns=[key]).to_pylist() if t[key])
    for path in ('../reading-27/prompts.json','../wave'+'68/addendum/cases.json'):
        past.update(fingerprint(t[1])for t in json.loads((ROOT/path).read_bytes()))
    return ''.join(h+'\n'for h in sorted(past)).encode()
if __name__=='__main__':
    index=ROOT/'prior-digests.txt'
    if len(sys.argv)==2:
        data=rebuild(Path(sys.argv[1]))
        if not index.exists():index.write_bytes(data)
        assert data==index.read_bytes()
    lines=index.read_text().splitlines()
    new={fingerprint(x['prompt'])for x in build()}
    assert len(set(lines))==len(lines)==8182 and len(new)==1000 and not new.intersection(lines)
    print('1,000 distinct English prompts · 8,182 earlier strings · zero exact normalized overlaps')
