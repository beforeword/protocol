"""Project a sealed file to inference inputs. ID map and answer material stay with the evaluator."""
from pathlib import Path
from hashlib import sha256
import collections,json,sys
H=Path(__file__).resolve().parent
dump=lambda v:json.dumps(v,ensure_ascii=False,separators=(',',':')).encode()
read=lambda f:json.loads((H/f).read_bytes())
def prepare(src):
    assert sha256(src).hexdigest()=='d2932f8544093c132ef50520dfd92adceed36d358b694e7bbd91ade5e3886367'
    data=list(map(json.loads,src.splitlines()))
    assert len({x['id'] for x in data})==10000
    groups=collections.defaultdict(lambda:collections.defaultdict(list))
    for row in data:
        groups[row['domain'],row['family']][row['group']].append(row)
    assert len(groups)==250 and all(len(x)==10 for x in groups.values())
    panels=[]
    for step in range(10):
        rows=[]
        for key,vals in sorted(groups.items()):
            ordered=sorted(vals,key=lambda k:sha256(('214//'+k).encode()).hexdigest())
            rows.extend(vals[ordered[step]])
        panels.append(sorted(rows,key=lambda r:(r['lang'],r['family'],r['probe'])))
    rows=sum(panels,[])
    assert all(len(p)==1000 and len([r for r in p if r['lang']=='en'])==500 for p in panels)
    p=read('prior.json')
    instructions={l:['',p[l].split('\n',1)[1],(H/'instruction'/f'{l}.txt').read_text()] for l in ('ru','en')}
    return [instructions,[[r[x] for x in ('lang','probe','prompt','followup')] for r in rows]],[r['id'] for r in rows]
if __name__=='__main__':
    doc,ids=prepare(Path(sys.argv[1]).read_bytes())
    for name,d in [('inputs',doc),('mapping',ids)]:
        payload=dump(d);Path(name+'.json').write_bytes(payload);print(name,sha256(payload).hexdigest())
