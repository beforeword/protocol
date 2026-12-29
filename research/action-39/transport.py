"""Verify transport blocks before reconstructing rows, including malformed and truncated replies."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from run import sha,wire
import json,base64,zlib
from pathlib import Path as P
def blocks(raw):
    meta={};data={};timings={}
    for line in raw.splitlines():
        if line.startswith('BLOCK '):
            _,k,h,n,st,er,tm,duration=line.split()
            assert k not in meta
            meta[k]=[h,int(n),int(st),int(er)]
            timings[k]=[float(tm),float(duration)]
            data[k]=''
        if line.startswith('DATA '):
            _,k,off,p=line.split()
            assert int(off)==len(data[k])
            data[k]+=p
    result={}
    for k,x in data.items():
        b=zlib.decompress(base64.b64decode(x,validate=True))
        rows=json.loads(b)
        assert meta[k]==[sha(b),len(x),sum(r[1]=='stop' for r in rows),sum(r[1]=='error' for r in rows)]
        result[k]=rows
    return result,timings
def decode(leg,root):
    raw=P(root+'/'+leg+'.txt').read_text()
    assert ('\nDONE '+leg[0]+' ')in raw
    data,t=blocks(raw)
    assert 'LOCK '+sha(P('lock.json').read_bytes()) in raw
    assert len(data)==72
    dest=P("logs")
    dest.mkdir(exist_ok=True)
    for mode in ("fresh","latest","repeat","previous","open"):
        rows=[]
        groups=[("operation",750),("field",750),("check",1500)]
        if mode=="fresh":groups.insert(0,("task",1000))
        if mode not in ("repeat","fresh"):groups+=[("control",100)]
        if mode=="fresh":groups+=[("independent",120),("baseline",750),("comparison",120)]
        for kind,size in groups:
            for start in range(0,size,250):
                batch=data[leg[0]+"_"+mode+"_"+kind+"_"+str(start)]
                assert len(batch)==min(250,size-start)
                for row in batch:rows.append([kind]+row)
        assert len(set((r[0],r[1]) for r in rows))==sum(n for _,n in groups)
        path=dest/("m"+leg[0]+"-"+mode+".jsonl")
        print(path,len(rows),sum(x[2]=="error" for x in rows),sum(x[2]=="length" for x in rows))
        path.write_bytes(b"".join(wire(r)+b"\n" for r in rows))
    lines=[l for l in raw.splitlines() if l.startswith(("LOCK ","MODEL ","DEVICE ","VERSION ","WARM ","WEIGHTS_VERIFIED ","FIRST ","INTERRUPTION ","DONE ","BLOCK "))]
    (dest/("m"+leg[0]+".txt")).write_text("\n".join(lines)+"\n")
if __name__=="__main__":
    for leg in sys.argv[2:]:decode(leg,sys.argv[1])
