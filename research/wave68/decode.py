"""Decode one worker's stdout to new files, refusing conflicting or out-of-order records."""
import argparse, base64, hashlib, json, re, zlib
from pathlib import Path

HERE=Path(__file__).resolve().parent
def decode(raw,index,third):
    chunks={}
    for key,pos,data in re.findall(r'^DATA (\S+) (\d+) ([A-Za-z0-9+/=]+)',raw,re.M):
        parts=chunks.setdefault(key,{})
        offset=int(pos)
        if offset in parts and not (parts[offset].startswith(data) or data.startswith(parts[offset])):
            raise ValueError('conflicting transport data')
        parts[offset]=max((data,parts.get(offset,'')),key=len)
    blocks={}
    for key,digest,length,stops,errors in re.findall(r'^BLOCK (\S+) ([a-f0-9]{64}) (\d+) (\d+) (\d+)',raw,re.M):
        if not re.fullmatch(str(index)+r'_[123]_(?:2\.6|2\.5|plain)_(?:0|250|500|750|1000)',key):
            raise ValueError(key)
        if (key[2]=='3') != third:
            continue
        data=chunks.get(key,{})
        if sorted(data)!=list(range(0,int(length),2500)):
            continue
        encoded=''.join(data[p] for p in sorted(data))
        if len(encoded)!=int(length):
            continue
        buf=zlib.decompress(base64.b64decode(encoded,validate=True))
        if hashlib.sha256(buf).hexdigest()!=digest:
            raise ValueError('block hash')
        rows=json.loads(buf)
        if len(rows)!=(48 if key.endswith('_1000') else 250):
            raise ValueError('block length')
        if sum(t[1]=='stop' for t in rows)!=int(stops) or sum(t[1]=='error' for t in rows)!=int(errors):
            raise ValueError('finish reasons')
        if key in blocks and blocks[key]!=rows:
            raise ValueError('conflicting block')
        blocks[key]=rows
    ids=[r[0] for r in json.loads((HERE/'prompts.json').read_bytes())]
    for rnd in ([3] if third else [1,2]):
        for mode in ['2.6','2.5','plain']:
            group=[r for start in range(0,len(ids),250) for r in blocks.get(f'{index}_{rnd}_{mode}_{start}',[])]
            if not group:
                continue
            if [r[0] for r in group]!=ids[:len(group)]:
                raise ValueError('ID order')
            data=b''.join(json.dumps(r,separators=(',',':'),ensure_ascii=False).encode()+b'\n' for r in group)
            yield f'm{index}-{mode}-r{rnd}.jsonl',data

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('index',type=int,choices=(0,1))
    parser.add_argument('log',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--third',action='store_true')
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    for name,data in decode(args.log.read_text(),args.index,args.third):
        with (args.out/name).open('xb') as f:
            f.write(data)
        print(name,len(data.splitlines()),hashlib.sha256(data).hexdigest())
