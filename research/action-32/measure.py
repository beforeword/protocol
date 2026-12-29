"""The calling application selects a stage before generation. No answer keys."""
import json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from run import engine,sha,msg
def conduct(index,batch):
    read=lambda n:Path(n).read_text(encoding='utf-8')
    baseline=read('instruction-2.9.txt')+'\n'+read('action-en.txt')
    prompts={stage:read(stage+'.txt') for stage in ('read','draft','decide')}
    order=['prior','revision'] if index%2==0 else ['revision','prior']
    for mode in order+['repeat','public']:
        data=json.loads(read({'repeat':'repeat.json','public':'public.json'}.get(mode,'prompts.json')))
        def system(stage):
            return baseline if mode=='prior' else prompts[stage]
        batch(mode,'task',system('read'),data['tasks'])
        rows=batch(mode,'draft',system('draft'),data['drafts'])
        history={row[0]:(q[1],row[2]) for q,row in zip(data['drafts'],rows) if q[0]==row[0]}
        assert len(history)==750
        batch(mode,'decision',system('decide'),[[uid,*history[pair],prompt] for uid,pair,prompt in data['decisions']])
if __name__=='__main__':
    lock=Path('lock.json').read_bytes()
    for name,digest in json.loads(lock)['inference'].items():
        if sha(Path(name).read_bytes())!=digest:raise ValueError(name)
    msg('LOCK',sha(lock))
    i=int(sys.argv[1])
    engine(i,lambda b: conduct(i,b))
