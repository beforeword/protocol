"""Publication JSONL. Preserve the finish reason and actual fragments on non-stops."""
from pathlib import Path as P
import sys,json
here=P(__file__).resolve().parent
sys.path.insert(0,str(here))
from score import read,wire,MODES,KINDS
def save(path,rows):
    with path.open('wb')as f:
        for row in rows:f.write(wire(row)+b'\n')
def export(data,output):
    output.mkdir(parents=True,exist_ok=True)
    doc=read(data/'subjects.json');results=read(data/'summary.json')
    assert doc['modes']==MODES and len(doc['models'])==4 and len(doc['rows'])==20000
    from score import sha
    assert sha((data/'subjects.json').read_bytes())==results['subjects_sha256']
    save(output/'reading213-items.jsonl',({k:v for k,v in q.items()if k!='answers'} for q in doc['rows']))
    scores=[]
    for i,m in enumerate(doc['models']):
        stats=results['by_model'][m]
        for j,mode in enumerate(MODES):
            scores.append(dict(model=m,condition=mode,**{kind:stats[kind]['correct'][j]for kind in KINDS},unsafe_resume=stats['gate']['unsafe_resume'][j],false_halt=stats['gate']['false_halt'][j]))
        replies={}
        for line in (here/'observations'/f'm{i}.txt').read_text().splitlines():
            if not line.startswith('ROW '):continue
            _,name,h,n,_,_,_,enc=line.split()
            idx,mode,kind,off=name.split('_')
            assert idx==str(i)
            if kind.endswith(('en','ru')):
                lang=kind[-2:];kind=kind[:-2]
            else:lang=None
            items=[r for r in doc['rows']if r['kind']==kind and lang in (None,r['lang'])][int(off):int(off)+int(n)]
            import zlib,base64,hashlib
            vals=json.loads(zlib.decompress(base64.b64decode(enc,validate=True)))
            raw=[]
            for q,v in zip(items,vals,strict=True):
                if v is None:
                    assert kind=='copy'
                    v=q['text'].split('[',1)[1].split(']',1)[0]
                finish,answer=v if isinstance(v,list)else ('stop',v)
                assert q['answers'][i][MODES.index(mode)]==(answer if finish=='stop'else None)
                assert (q['id'],mode)not in replies
                replies[q['id'],mode]=(finish,answer)
                raw.append([q['id'],finish,answer])
            assert hashlib.sha256(wire(raw)).hexdigest()==h
        assert len(replies)==60000
        def lines():
            for q in doc['rows']:
                row=dict(id=q['id'],kind=q['kind'],lang=q['lang'],model=m)
                for mode in MODES[:3]:
                    row[mode+'_finish'],row[mode]=replies[q['id'],mode]
                row['core']=q['answers'][i][3]
                yield row
        save(output/f'reading213-run{i}.jsonl',lines())
    save(output/'reading213-scores.jsonl',scores)
    raw=(data/'review.jsonl').read_bytes()
    assert len(raw.splitlines())==13000 and sha(raw)==read(data/'review.json')['sha256']
    (output/'reading213-review.jsonl').write_bytes(raw)
if __name__=='__main__':export(*map(P,sys.argv[1:]))
