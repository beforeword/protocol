"""Run the repaired cursor on the original batches without any server or model."""
from pathlib import Path
import sys,json
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root))
import repair,restore
from run import wire
import evaluate as ev
for i,mode,keys,expected in [(1,'2.7',('copy','valid','embedded','changed','replay'),197),(3,'2.8',('new',),329)]:
    current=ev.records(ev.path(i,mode,1))
    first=current.copy()
    repair.partial=[]
    for key in keys:
        for p in sorted((root/'interruptions').glob(f'{i}_1_{mode}_{key}_[0-9]*.json')):
            if p.name.endswith('-retry.json'):continue
            initial=json.loads(p.read_bytes())
            repair.partial.append((p.stem,initial))
            for row in initial:first[key,row[0]]=[key,*row]
    with repair.Partial(max_workers=2)as pool:
        pool.at=138  # A prefix cursor must have no effect on the independent partial cursor.
        queried=[]
        for name,rows in repair.partial:
            key=name.split('_')[3]
            def request(item):
                queried.append((key,item[0]))
                return current[key,item[0]][1:]
            got=list(pool.map(request,rows))
            assert got==[current[key,x[0]][1:]for x in rows]
        assert len(set(queried))==len(queried)==expected
    raw=ev.tally(first,mode);final=ev.tally(current,mode)
    counts=tuple((x['matched'],x['paths'],x['groups'])for x in (raw,final))
    assert counts=={1:((348,55,0),(348,57,0)),3:((570,103,1),(886,103,1))}[i]
    print('First attempt and completed record',i,counts)
