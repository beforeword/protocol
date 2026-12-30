"""Kirill Shebetov · beforeword.xyz · decode each block against the exact ordered prompts."""
import base64, json, hashlib, math, re, sys, zlib
from pathlib import Path as P
HERE=P(__file__).resolve().parent
sys.path.insert(0,str(HERE/'engine'))
import trial
from trial import wire,sha,load
from collections import Counter

def blocks(path):
    result={}
    for line in path.read_text(encoding='utf-8').splitlines():
        if not line.startswith('ROW '):continue
        _,name,digest,n,prompt_tokens,completion_tokens,elapsed,body=line.split()
        assert name not in result and int(prompt_tokens)>0 and int(completion_tokens)>0 and float(elapsed)>0
        items=json.loads(zlib.decompress(base64.b64decode(body,validate=True)))
        assert len(items)==int(n)<=250
        result[name]=(digest,items)
    return result

def rows(blocks,label,inputs):
    records={}
    for start in range(0,len(inputs),250):
        digest,values=blocks.pop(f'{label}_{start}')
        raw=[]
        for prompt,value in zip(inputs[start:start+250],values,strict=True):
            status,text=value if type(value)==list else ('stop',value)
            assert type(text)==str and status in ('stop','length')
            key=prompt[0]
            assert key not in records
            raw.append([key,status,text])
            records[key]=[status,text]
        assert sha(wire(raw))==digest
    assert len(records)==len(inputs)
    return records

def decode(path,index,location,model,kind="job"):
    import confirm,blind,margin
    runner,nblocks,nrows={"job":(trial,112,28000),"repeat":(confirm,48,12000),"fresh":(blind,12,2400),"margin":(margin,54,13200)}[kind]
    text=path.read_text()
    assert 'LOCK '+sha((location/'input-lock.json').read_bytes())+'\n'in text
    assert 'MODEL '+str(index)+' '+model['id']+' '+model['revision']+' '+model['sha256']+'\n'in text
    assert 'WEIGHTS_VERIFIED 1 '+str(model['size'])+' '+model['sha256']+'\n'in text
    assert len([l for l in text.splitlines()if l.startswith('DONE ')])==1
    assert text.splitlines()[-1].startswith('DONE '+str(index)+' ')
    values=blocks(path)
    assert len(values)==nblocks
    output={}
    def ingest(mode,kind,system,inputs):
        data=rows(values,f'{index}_{mode}_{kind}',inputs)
        for key,(why,s) in data.items():
            if why!='stop':continue
            if mode=='count':assert s in ('HALT','RESUME')
            elif mode=='plain':assert re.fullmatch(r'[AB](?:[?!]|-?(?:0|[1-9][0-9]{0,2}))',s)
            else:assert s in ('A','B')
        assert (mode,kind)not in output
        output[mode,kind]=data
    runner.send(ingest,location)
    assert not values and sum(map(len,output.values()))==nrows
    return output

def gates(qs,logs):
    inputs=[[r['id'],r['text']]for r in qs]
    assert len(inputs)==4000 and len(logs)==4
    results=[rows(blocks(f),f'{i}_count_gate',inputs)for i,f in enumerate(logs)]
    return {key:[r[key][1]if r[key][0]=='stop'else None for r in results]for key,_ in inputs}
