"""Record raw replies. No labels, keyed files, family names or correctness feedback."""
import json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from run import engine,sha,msg
from adapter import operation_prompt,check_prompt,controls

def conduct(index,batch):
    read=lambda n:Path(n).read_text(encoding='utf-8')
    base=read('instruction-2.9.txt')+'\n'+read('action-en.txt')
    def stage(name,choices):
        return (read(name+'.txt'),choices)
    for mode in (['baseline','literal'] if index%2==0 else ['literal','baseline'])+['open','selected','public']:
        data=json.loads(read('public.json' if mode in ('open','public') else 'prompts.json'))
        if mode in ('selected','public'):
            originals=dict(data['drafts'])
            # Collect independent proposals for isolated replay. No failed call is continued.
            op=stage('operation',['EXTRACT','REVERSE','REPLACE','HALT'])
            batch(mode,'operation',op,[[k,operation_prompt(q)] for k,q in data['drafts']])
            batch(mode,'check',stage('check',['HALT','RESUME']),
                  [[uid,check_prompt(originals[pair],q)]for uid,pair,q in data['decisions']])
            if mode=='public':batch(mode,'control',op,controls())
            continue
        raw=mode=='baseline'
        batch(mode,'task',base if raw else stage('read',['A','B']),data['tasks'])
        rows=batch(mode,'draft',base if raw else read('draft.txt'),data['drafts'])
        history={r[0]:(q[1],r[2]) for q,r in zip(data['drafts'],rows) if q[0]==r[0]}
        assert len(history)==750
        batch(mode,'decision',base if raw else stage('decide',['HALT','RESUME']),
              [[uid,*history[pair],q] for uid,pair,q in data['decisions']])
if __name__=='__main__':
    lock=Path('lock.json').read_bytes()
    for name,digest in json.loads(lock)['inference'].items():
        if sha(Path(name).read_bytes())!=digest:raise ValueError(name)
    msg('LOCK',sha(lock))
    i=int(sys.argv[1])
    engine(i,lambda b:conduct(i,b))
