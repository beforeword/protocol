"""Join recorded unrestricted model replies for every known miss without altering the scores."""
from pathlib import Path
import sys,json
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here/'web'))
from history import join
if not __debug__:raise RuntimeError('Enable assertions')
obj=json.loads((here/'targets.json').read_bytes())
join(obj['cases'])
for name in ['echo','script']:
    obj['repairs']['free'][name]=sum(v['new'][name]==v['desired'] for v in obj['cases'] if v['kind']=='free')
assert obj['repairs']['free']['echo']==33
for method in ('echo','script'):
    s=json.loads((here/method/'summary.json').read_bytes())['sample']
    if method=='echo':s=s['echo']
    assert s['fixed']==obj['repairs']['free'][method]
p=here/'cases.json';raw=(json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode()
if p.exists():assert p.read_bytes()==raw
else:p.write_bytes(raw)
print(obj['repairs'])
