"""Build a log manifest only after all scheduled files have been accounted for."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from evaluate import sha,path,MODES
def write(details):
    jobs=json.loads(Path(details).read_bytes())
    assert set(j['model'] for j in jobs)==set(range(4))
    for j in jobs:
        i=j['model']
        j['files']={str(p.relative_to(ROOT)):sha(p) for m in MODES for r in (1,2,3)for p in [path(i,m,r)]}
    (ROOT/'jobs.json').write_text(json.dumps(jobs,indent=2)+'\n')
if __name__=='__main__':write(sys.argv[1])
