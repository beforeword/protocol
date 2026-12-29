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
