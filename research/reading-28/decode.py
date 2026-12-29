"""Verify each transport block, preserve stops and interruptions, and emit independent JSONL files."""
from pathlib import Path
import argparse, base64, hashlib, json, re, zlib
ROOT=Path(__file__).resolve().parent
def digest(x): return hashlib.sha256(x).hexdigest()
def load(n):return json.loads((ROOT/n).read_bytes())
def wire(x):return json.dumps(x,separators=(',',':'),allow_nan=False,ensure_ascii=False).encode()
def plan(mode):
    p=load('prompts.json')
    ids={k:[t[0]for t in p[k]]for k in p}
    out={'new':ids['new']}
    for k in ('copy','valid','embedded','changed','replay'):out[k]=ids['sessions']
    if mode=='2.8':
        out.update(previous=ids['previous'],route=ids['new'][700:900])
        for k in ('rcopy','rvalid','rembedded','rchanged','rreplay'):out[k]=ids['sessions']
    return out
def blocks(raw,index,launcher='start.py',tag='START'):
    m=load('models.json')[index]
    for line in ('MODEL %d %s %s %s'%(index,m['id'],m['revision'],m['sha256']),
        tag+' '+digest((ROOT/launcher).read_bytes()),
        'READY %d '%index+digest((ROOT/'prompts.json').read_bytes())+' '+digest((ROOT/'lock.json').read_bytes())):
        if line not in raw.splitlines():raise ValueError('missing '+line[:20])
    chunks={}
    for key,pos,data in re.findall(r'^DATA (\S+) (\d+) ([A-Za-z0-9+/=]+)',raw,re.M):
        parts=chunks.setdefault(key,{})
        offset=int(pos)
        if offset in parts and parts[offset]!=data:raise ValueError('conflicting data')
        parts[offset]=data
    decoded={}
    for key,h,n,stops,errors in re.findall(r'^BLOCK (\S+) ([a-f0-9]{64}) (\d+) (\d+) (\d+)',raw,re.M):
        if not re.fullmatch(str(index)+r'_[123]_(?:2\.[678]|plain)_[a-z]+_(?:0|250|500|750)',key):raise ValueError(key)
        parts=chunks.get(key,{})
        if sorted(parts)!=list(range(0,int(n),3000)):continue
        encoded=''.join(parts[p]for p in sorted(parts))
        if len(encoded)!=int(n):continue
        data=zlib.decompress(base64.b64decode(encoded,validate=True))
        if digest(data)!=h:raise ValueError('block hash')
        rows=json.loads(data)
        if sum(t[1]=='stop' for t in rows)!=int(stops) or sum(t[1]=='error' for t in rows)!=int(errors):raise ValueError('status totals')
        if key in decoded and decoded[key]!=rows:raise ValueError('conflict')
        decoded[key]=rows
    return decoded
def collect(raw,i,path,final=False):
    found=blocks(raw,i)
    full=f'DONE {i}' in raw.splitlines()
    if full and len(found)!=138:raise ValueError(('incomplete transport',len(found)))
    path.mkdir(parents=True,exist_ok=True)
    for rep in (1,2,3):
        for mode in ('2.8','2.7','2.6','plain'):
            rows=[];missing=0
            for k,ids in plan(mode).items():
                for start in range(0,len(ids),250):
                    name=f'{i}_{rep}_{mode}_{k}_{start}'
                    want=ids[start:start+250]
                    part=found.pop(name,None)
                    if part is None:
                        missing+=len(want)
                        part=[[v,'missing',None,0,0]for v in want]
                    if [v[0]for v in part]!=want:raise ValueError(name)
                    rows.extend([[k,*row]for row in part])
            if missing and full:raise ValueError('incomplete logs')
            if missing and not final:continue
            raw_rows=b''.join(wire(r)+b'\n'for r in rows)
            p=path/f'm{i}-{mode}-r{rep}.jsonl'
            if p.exists():
                if p.read_bytes()!=raw_rows:raise ValueError('cannot overwrite '+p.name)
            else:
                p.write_bytes(raw_rows)
                print(p.name,len(rows),'missing',missing,digest(raw_rows))
    if found:raise ValueError('unexpected blocks')
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('model',type=int)
    ap.add_argument('raw',type=Path)
    ap.add_argument('destination',type=Path)
    ap.add_argument('--include-incomplete',action='store_true')
    a=ap.parse_args()
    collect(a.raw.read_text(),a.model,a.destination,a.include_incomplete)
