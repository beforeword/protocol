"""Verify transport blocks before reconstructing rows, including malformed and truncated replies."""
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
    dest=P('pilot'if leg[1]in 'dp'else 'logs')
    dest.mkdir(exist_ok=True)
    out={}
    for key,rows in data.items():
        i,mode,k,bi=key.split('_')
        assert i==leg[0]
        path=(dest/f'm{i}-{mode}.jsonl') if leg[1]not in 'dp'else(dest/f'm{i}.jsonl')
        out.setdefault(path,[]).extend([[mode,k]+r for r in rows])
    for path,rows in out.items():
        assert len(set(tuple(x[:3])for x in rows))==len(rows)
        print(path,len(rows),sum(x[3]=='error'for x in rows),sum(x[3]=='length'for x in rows))
        path.write_bytes(b''.join(wire(x)+b'\n'for x in rows))
    first={};failed=[]
    for line in raw.splitlines():
        if line.startswith('FIRST '):
            f=line.split();first['_'.join(f[1:-1])]=int(f[-1])
        if line.startswith('INTERRUPTION '):
            f=line.split();failed.append([*f[1:6],json.loads(zlib.decompress(base64.b64decode(f[6])))])
    if first:
        assert first.keys()==t.keys()
        for k in t:t[k].append(first[k])
    if failed:(dest/f'{leg}-transport.json').write_bytes(wire(failed)+b'\n')
    (dest/f'{leg}-time.json').write_bytes(wire(t)+b'\n')
if __name__=='__main__':
    import sys
    for leg in sys.argv[1:]:decode(leg,'../../../b29/raw')
