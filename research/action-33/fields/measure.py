"""Review field mismatches. Same presentation for every model, no expected answers."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from run import engine,sha,msg
from adapter import controls,check_prompt

def command(q):
    # The benchmark supplies the source as the final line. No source text is an instruction.
    request,source=q.rsplit('\n',1)
    return 'Select the operation named by this request.\n'+request

def findings(original,question):
    # Nine comparisons from revision 3, before any scoring data is read.
    lines=check_prompt(original,question).split('\n')[1:]
    if len(lines)!=9:raise ValueError()
    fields=[s.rsplit(' ',1) for s in lines]
    if any(mark not in ('PASS','FAIL')for name,mark in fields):raise ValueError()
    failed=[name for name,mark in fields if mark=='FAIL']
    return 'Failed checks: '+json.dumps(failed)+'\nReturn the decision.'

def conduct(index,batch):
    read=lambda file:Path(file).read_text(encoding='utf-8')
    op=(read('operation.txt'),['EXTRACT','REVERSE','REPLACE','HALT'])
    check=(read('check.txt'),['HALT','RESUME'])
    for mode,file in [('fresh','prompts.json'),('repeat','repeat.json'),('open','public.json')]:
        data=json.loads(read(file))
        originals=dict(data['drafts'])
        if mode=='fresh':batch(mode,'task',(read('read.txt'),['A','B']),data['tasks'])
        batch(mode,'operation',op,[[k,command(q)]for k,q in data['drafts']])
        batch(mode,'check',check,[[uid,findings(originals[pair],q)]for uid,pair,q in data['decisions']])
        if mode=='open':
            batch(mode,'control',op,[[k,command(json.loads(v.rsplit('\n',1)[-1]))]for k,v in controls()])

if __name__=='__main__':
    lock=Path('lock.json').read_bytes()
    for name,digest in json.loads(lock)['inference'].items():
        if sha(Path(name).read_bytes())!=digest:raise ValueError(name)
    msg('LOCK',sha(lock))
    i=int(sys.argv[1])
    engine(i,lambda b:conduct(i,b))
