"""Recount a released correctness matrix without opening the held-out prompts."""
from pathlib import Path
import collections, itertools, sys, json
def total(cols):
    out={'n':len(cols),'correct':[sum(a) for a in zip(*cols)]}
    for a,b,key in [(1,0,'213_base'),(2,0,'214_base'),(2,1,'214_213')]:
        out[key]=[sum(row[a] and not row[b] for row in cols),sum(row[b] and not row[a] for row in cols)]
    return out
def unpack(group):
    assert len(group)==3
    return [[(n>>i)&1 for n in list(map(lambda c:int(c,16),group))] for i in range(4)]
def recount(source):
    out={}
    for key,items in source.items():
        data=[unpack(s) for s in items]
        assert len(data)==250
        out[key]=data
    assert len(out)==10
    parts={}
    for d,items in list(out.items())+[('all',list(itertools.chain.from_iterable(out.values())))]:
        rows=[v for g in items for v in g]
        parts[d]=dict(rows=total(rows),ru=total([r for g in items for r in g[:2]]),en=total([r for g in items for r in g[2:]]))
        for label,sl in [('quad',slice(None)),('ru_pair',slice(2)),('en_pair',slice(2,None))]:
            parts[d][label]=total([[int(all(v)) for v in zip(*g[sl])] for g in items])
    return parts
if __name__=='__main__':
    root=Path(__file__).resolve().parent
    for f in sorted((root/'results').glob('*.marks.json')):
        data=json.loads(f.read_bytes())
        analysis=recount(data['matrix'])
        report=json.loads((f.parent/f.name.replace('.marks','.score')).read_bytes())
        assert report['choice']==analysis
        print(data['model'],analysis['all']['rows']['correct'],analysis['all']['quad']['correct'])
