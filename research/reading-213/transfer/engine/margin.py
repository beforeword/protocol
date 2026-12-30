"""Kirill Shebetov · beforeword.xyz · first generated token adapter for llama.cpp."""
from pathlib import Path
import sys,math,json,threading,collections
sys.path.insert(0,str(Path(__file__).resolve().parent))
import trial
counts=collections.Counter()
guard=threading.Lock()

def first(letter,info):
    if not isinstance(info,list) or not info or not isinstance(info[0],dict) or info[0].get('token')!=letter:
        return letter+'?'
    top=info[0].get('top_logprobs')
    if not isinstance(top,list)or any(not isinstance(r,dict)for r in top):return letter+'?'
    values={k:[v.get('logprob')for v in top if v.get('token')==k]for k in ('A','B')}
    if any(len(a)!=1 or type(a[0])not in (float,int)or not math.isfinite(a[0])for a in values.values()):return letter+'?'
    raw=(values['A'][0]-values['B'][0])*32
    if not math.isfinite(raw):return letter+'?'
    gap=round(raw)
    return letter+(str(gap)if abs(gap)<1000 else '!')

def measure(path,body=None,timeout=210):
    if path!='v1/chat/completions'or not body:return trial.transport(path,body,timeout)
    prompt=json.loads(body)
    assert prompt['messages'][0]=={'role':'system','content':'Answer with A or B.'}
    prompt.update(logprobs=True,top_logprobs=12)
    response=trial.transport(path,trial.run.wire(prompt),timeout)
    choice=response['choices'][0]
    letter=choice['message'].get('content')
    if choice.get('finish_reason')!='stop'or letter not in ('A','B'):return response
    info=(choice.get('logprobs')or{}).get('content')or[]
    tag=first(letter,info)
    with guard:
        counts[(len(info),info[0].get('token')==letter if info else False,tag[1:] not in ('?','!'))]+=1
    choice['message']['content']=tag
    return response

def send(batch,base=None):
    dataset=trial.load((base or Path.cwd())/'input.json')
    for group in ('blind','unseen','historical'):
        for lang in ('en','ru'):
            qs=dataset[group][lang]
            expanded=qs+[trial.mirror(q)for q in qs]
            assert len(set(expanded))==len(expanded)==(600 if group=='blind'else 3000)
            items=[[trial.sort_key(q),q]for q in sorted(expanded,key=trial.sort_key)]
            batch('plain',group+lang,('Answer with A or B.',['A','B']),items)
    if counts:trial.run.msg('TOKEN_COUNTS',json.dumps([[*key,n]for key,n in sorted(counts.items())]))

if __name__=='__main__':
    lock=trial.load(Path('input-lock.json'))
    for path,digest in lock.items():assert trial.sha(Path(path).read_bytes())==digest
    trial.run.msg('LOCK',trial.sha(Path('input-lock.json').read_bytes()))
    trial.run.call=measure
    trial.run.engine(int(sys.argv[1]),send)
