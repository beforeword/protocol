#!/usr/bin/env python3
"""Local inference for Q37/Q02 or all questions under both instructions."""
from hashlib import sha256,file_digest
from pathlib import Path
from time import monotonic
import argparse,json,platform

ROOT=Path(__file__).resolve().parent
PIN='db122c714bab82260e1fd8667dbc3f334aa0aca6fe21b1ebd5a8a496da42610f'


def line(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',',':'),allow_nan=False).encode()+b'\n'


def require(value,message):
    if not value:
        raise ValueError(message)


def inputs():
    raw=(ROOT/'inputs.json').read_bytes()
    require(sha256(raw).hexdigest()==PIN,'changed messages')
    return json.loads(raw)


def read(p):
    lines=p.read_bytes().splitlines(keepends=True)
    h,*rows,t=map(json.loads,lines)
    require(t['type']=='end' and len(rows)==t['n'] and
            t['sha256']==sha256(b''.join(lines[:-1])).hexdigest(),'bad output footer')
    require([r['id'] for r in rows]==[item[1] for item in inputs()][:len(rows)],'mismatched rows')
    return h,rows


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('index',type=int,choices=(0,1))
    cli.add_argument('--weights',type=Path,required=True)
    cli.add_argument('--out',type=Path,required=True)
    cli.add_argument('--full',action='store_true')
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
    header=dict(type='beforeword-local/1',model=model['id'],revision=model['revision'],
                sha256=model['sha256'],input_sha256=PIN,temperature=0,max_tokens=256,
                python=platform.python_version(),system=platform.system(),machine=platform.machine(),
                llama_cpp_python=llama_cpp.__version__,parameters=params,chat_format=model_api.chat_format,
                template_sha256=sha256(template.encode()).hexdigest())
    work=inputs()[:192 if args.full else 8]
    args.out.mkdir(parents=True,exist_ok=True)
    output=args.out/f'out{args.index:02d}.jsonl'
    prior=[]
    if output.exists():
        old,prior=read(output)
        require(old==header and args.full and len(prior)==8,'unexpected existing output')
    staging=output.with_suffix('.pending')
    with staging.open('xb') as f:
        digest=sha256()
        def add(obj):
            raw=line(obj)
            f.write(raw)
            f.flush()
            digest.update(raw)
        add(header)
        for row in prior:add(row)
        for lang,uid,messages in work[len(prior):]:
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
