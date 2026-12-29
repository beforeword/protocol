#!/usr/bin/env python3
"""Run all 96 beforeword 2.5.1 prompts on one pinned local CPU model."""
from hashlib import sha256,file_digest
from pathlib import Path
from time import monotonic
import argparse,json,platform

ROOT=Path(__file__).resolve().parent
PIN='a98fe8f2ab5b26d9f242ec7b90cd74937cfae33e39cd9c8e053b270a5fad14c7'


def line(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',',':'),allow_nan=False).encode()+b'\n'


def require(value,message):
    if not value:
        raise ValueError(message)


def inputs():
    raw=(ROOT.parent/'inputs.json').read_bytes()
    require(sha256(raw).hexdigest()==PIN,'changed messages')
    rows=json.loads(raw)
    expected={f'Q{i:02d}-{lang}-v251' for lang in ('en','ru') for i in range(1,49)}
    require(len(rows)==96 and {r[1] for r in rows}==expected,'input IDs')
    # Stable sort by language to reuse common prefixes, preserving order within each language.
    work=[]
    for lang,uid,system,question in sorted(rows,key=lambda row:row[0]):
        require(uid.split('-')[1]==lang,'language mismatch')
        work.append((lang,uid,[dict(role='system',content=system),dict(role='user',content=question)]))
    return work


def read(p):
    lines=p.read_bytes().splitlines(keepends=True)
    h,*rows,t=map(json.loads,lines)
    require(t['type']=='end' and len(rows)==t['n'] and
            t['sha256']==sha256(b''.join(lines[:-1])).hexdigest(),'bad output footer')
    require([r['id'] for r in rows]==[item[1] for item in inputs()],'mismatched rows')
    return h,rows


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('index',type=int,choices=(0,1))
    cli.add_argument('--weights',type=Path,required=True)
    cli.add_argument('--out',type=Path,required=True)
    args=cli.parse_args()
    import llama_cpp
    model=json.loads((ROOT/'models.json').read_bytes())[args.index]
    weight=args.weights/model['file']
    require(weight.stat().st_size==model['size'],'weight size')
    with weight.open('rb') as f:
        require(file_digest(f,'sha256').hexdigest()==model['sha256'],'weight SHA-256')
    params=dict(n_ctx=2048,n_batch=512,n_gpu_layers=0,n_threads=3,n_threads_batch=3,
                split_mode=0,main_gpu=-1,seed=42,verbose=False)
    model_api=llama_cpp.Llama(model_path=str(weight),**params)
    template=model_api.metadata.get('tokenizer.chat_template','')
    header=dict(type='beforeword-local-v251/1',model=model['id'],revision=model['revision'],
                sha256=model['sha256'],input_sha256=PIN,temperature=0,max_tokens=256,
                python=platform.python_version(),system=platform.system(),machine=platform.machine(),
                llama_cpp_python=llama_cpp.__version__,parameters=params,chat_format=model_api.chat_format,
                template_sha256=sha256(template.encode()).hexdigest())
    work=inputs()
    args.out.mkdir(parents=True,exist_ok=True)
    output=args.out/f'out{args.index:02d}.jsonl'
    require(not output.exists(),'unexpected existing output')
    staging=output.with_suffix('.pending')
    with staging.open('xb') as f:
        digest=sha256()
        def add(obj):
            raw=line(obj)
            f.write(raw)
            f.flush()
            digest.update(raw)
        add(header)
        for lang,uid,messages in work:
            start=monotonic()
            reply=model_api.create_chat_completion(messages=messages,temperature=0,
                      max_tokens=256,stream=False,seed=42)
            choice=reply['choices'][0]
            text=choice['message']['content']
            finish=choice['finish_reason']
            require(finish in ('stop','length') and type(text) is str,'unexpected completion')
            row=dict(id=uid,status='ok' if finish=='stop' else 'truncated',finish_reason=finish,
                     prompt_tokens=reply['usage']['prompt_tokens'],
                     completion_tokens=reply['usage']['completion_tokens'],
                     elapsed_ms=round((monotonic()-start)*1000))
            row['answer' if finish=='stop' else 'partial']=text
            add(row)
            print(uid,row['status'],row['elapsed_ms'],flush=True)
        f.write(line(dict(type='end',n=len(work),sha256=digest.hexdigest())))
    read(staging)
    staging.replace(output)


if __name__=='__main__':
    main()
