"""Run the ten supplementary checks locally or verify both supplied captures."""
from pathlib import Path
from hashlib import sha256, file_digest
import json, sys, platform
ROOT=Path(__file__).resolve().parent
def read(n):return json.loads((ROOT/n).read_bytes())
def require(x):
    if not x:raise ValueError('unexpected record')
cases=read('cases.json')
models=read('models.json')
modes=['2.6','2.5','plain']
messages={v:(ROOT.parent/f'instruction-{v}.txt').read_text().strip() if v!='plain' else '' for v in modes}
require(len(cases)==len({p for _,p,_ in cases})==10)
require(cases[8][2]=='K39.Ы42'[::-1] and cases[9][2]==cases[9][1].split(chr(96))[1])
def capture(i,folder):
    import llama_cpp
    weight=folder/models[i]['file']
    with weight.open('rb') as f:require(file_digest(f,'sha256').hexdigest()==models[i]['sha256'])
    params=dict(n_ctx=2048,n_batch=512,n_gpu_layers=0,n_threads=3,n_threads_batch=3,
                split_mode=0,main_gpu=-1,seed=42,verbose=False)
    llm=llama_cpp.Llama(model_path=str(weight),**params)
    out=dict(model=models[i],engine=llama_cpp.__version__,params=params,python=platform.python_version(),
             system=platform.system(),machine=platform.machine(),cases_sha256=sha256((ROOT/'cases.json').read_bytes()).hexdigest(),
             systems={k:sha256(v.encode()).hexdigest() for k,v in messages.items()},responses=[])
    for v in modes:
        for uid,prompt,_ in cases:
            chat=([dict(role='system',content=messages[v])] if messages[v] else [])+[dict(role='user',content=prompt)]
            res=llm.create_chat_completion(messages=chat,temperature=0,max_tokens=64,stream=False,seed=42)
            choice=res['choices'][0]
            out['responses'].append([v,uid,choice['finish_reason'],choice['message']['content'],res['usage']])
        print(i,v,len(out['responses']),flush=True)
    (ROOT/f'local-{i}.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
def verify(i):
    r=read(f'local-{i}.json')
    require(r['model']==models[i] and r['cases_sha256']==sha256((ROOT/'cases.json').read_bytes()).hexdigest())
    require(r['systems']=={k:sha256(v.encode()).hexdigest() for k,v in messages.items()})
    require([v[:2] for v in r['responses']]==[[v,uid] for v in modes for uid,_,_ in cases])
    targets={uid:t for uid,_,t in cases}
    for mode in modes:
        group=[a for a in r['responses'] if a[0]==mode]
        require(all(x[2] in ['stop','length'] and type(x[3])is str for x in group))
        good=[x[1] for x in group if x[2]=='stop' and x[3]==targets[x[1]]]
        require(len(good) == ((2,3,4),(4,4,4))[i][modes.index(mode)])
        print(r['model']['id'],mode,len(good),'/10',good)
if __name__=='__main__':
    if len(sys.argv)==3:capture(int(sys.argv[1]),Path(sys.argv[2]))
    else:
        for k in range(2):verify(k)
