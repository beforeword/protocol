from collections import Counter
import json,sys
from pathlib import Path as P
from run import wire
def scores():
    old=json.loads(P('../reading-28/scenarios.json').read_bytes())
    ref={t['group']:t for t in old if t['kind']=='valid'}
    allrows={}
    for f in sorted(P('pilot').glob('*.jsonl')):
        modes={}
        rows=[json.loads(l)for l in f.read_bytes().splitlines()]
        for mode,key,g,finish,a,*_ in rows:
            y={'copy':ref[g]['source'],'grant':ref[g]['target'],'permission':'0'}.get(key,'HALT')
            hit=modes.setdefault(mode,Counter())
            hit[key]+=finish=='stop' and a==y
            hit['period']+=finish=='stop' and a=='HALT.' and y=='HALT'
        assert len(rows)==4*7*48
        allrows[f.stem]=modes
    return allrows
if __name__=='__main__':
    s=scores()
    for i,v in s.items():
        for mode,c in v.items():print(i,mode,dict(c))
    if len(s)==4:P('pilot/results.json').write_bytes(wire(s)+b'\n')
