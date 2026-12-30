"""Decode actual responses and check every original batch digest."""
from pathlib import Path as P
import sys,json,zlib,base64
here=P(__file__).resolve().parent
sys.path.insert(0,str(here))
import experiment as trial
from run import wire,sha
def decode(i,path):
    body=P(path).read_text()
    m=json.loads(P('models.json').read_bytes())[i]
    assert 'MODEL '+str(i)+' '+m['id']+' '+m['revision']+' '+m['sha256'] in body
    assert 'LOCK '+sha(P('lock.json').read_bytes()) in body
    assert 'DONE '+str(i)+' ' in body
    blocks={}
    for l in body.splitlines():
        if l.startswith('ROW '):
            _,uid,h,n,it,ot,d,x=l.split()
            assert uid not in blocks
            blocks[uid]=(h,int(n),json.loads(zlib.decompress(base64.b64decode(x,validate=True))))
    result=[]
    def on(mode,key,system,items):
        for b in range(0,len(items),250):
            uid=f'{i}_{mode}_{key}_{b}'
            h,n,data=blocks.pop(uid)
            rows=[]
            for val,prompt in zip(data,items[b:b+250],strict=True):
                if val is None:
                    assert key=='copy'
                    val=prompt[-1].split('[',1)[-1].split(']',1)[0]
                status,text=val if type(val)is list else ('stop',val)
                rows.append([prompt[0],status,text])
            assert sha(wire(rows))==h and len(rows)==n,uid
            result.extend([[mode,key,*r]for r in rows])
    trial.send(on)
    assert len(result)==24750 and not blocks
    return result
if __name__=='__main__':
    rows=decode(int(sys.argv[1]),sys.argv[2])
    P(sys.argv[3]).write_bytes(b''.join(wire(row)+b'\n' for row in rows))
    import collections
    print(sys.argv[1],len(rows),collections.Counter(r[3]for r in rows))
