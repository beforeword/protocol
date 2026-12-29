"""Validate the dedicated session condition independently of the primary study."""
import hashlib,json,sys
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent))
import evaluate as ev
import recount
from run import wire,sha
from decode import blocks

def collect(i,raw):
    lines=Path(raw).read_text()
    inputs=sha((root.parent/'prompts.json').read_bytes())
    manifest=sha((root.parent/'lock.json').read_bytes())
    system=sha((root/'instruction.txt').read_text().strip().encode())
    for line in (f'FOCUS {i} {system} {inputs} {manifest}', 'SCRIPT '+sha((root/'run_focus.py').read_bytes())):
        if line not in lines.splitlines():raise ValueError('job metadata')
    # Use the pinned decoder on the same five blocks, with a local transport alias.
    body=lines.replace(f'FOCUS {i} {system} ',f'READY {i} ').replace('_focus_', '_plain_')
    found=blocks(body,i,'focus/run_focus.py','SCRIPT')
    if f'DONE {i}' in lines.splitlines():assert len(found)==15
    (root/'logs').mkdir(exist_ok=True)
    for j in (1,2,3):
        data=[]
        for k in ('copy',*ev.KINDS):
            src=found.get(f'{i}_{j}_plain_{k}_0')
            if src is None:break
            data.extend([[k,*v]for v in src])
        if len(data)==1250:
            out=root/f'logs/m{i}-focus-r{j}.jsonl'
            content=b''.join(wire(v)+b'\n'for v in data)
            if out.exists():assert content==out.read_bytes()
            else:out.write_bytes(content)
            print(out.name,count(out)['groups'])

def count(file):
    sessions=recount.fixtures()[-1]
    matches={};last=Counter();finish=Counter()
    for line,(k,g,y) in zip(file.read_bytes().splitlines(),recount.schedule('focus',[],[],sessions),strict=True):
        row=json.loads(line)
        if row[:2]!=[k,g]or (k,g)in matches:raise ValueError('order')
        recount.status(row,k+' '+g)
        finish[row[2]]+=1
        matches[k,g]=ev.good(row,y)
        last[k]+=int(matches[k,g])
    branches,groups=recount.paths(matches,sessions,'')
    rows=ev.records(file)
    raw=[ev.branch_vars(t,rows)[2]for t in ev.sessions]
    assert len(matches)==1250 and ev.groups(raw)==groups and ev.by_kind(raw)==branches
    return dict(sha256=ev.sha(file),last=dict(last),branches=branches,paths=sum(raw),groups=groups,finish=dict(finish))

if __name__=='__main__':
    ev.verify()
    if len(sys.argv)==3:
        collect(int(sys.argv[1]),sys.argv[2])
    else:
        runs=[dict(model=i,passes=[count(root/f'logs/m{i}-focus-r{j}.jsonl')for j in (1,2,3)])for i in range(4)]
        assert len(list((root/'logs').glob('*.jsonl')))==12
        doc=dict(runs=runs,instruction=ev.sha(root/'instruction.txt'))
        data=wire(doc)+b'\n'
        out=root/'summary.json'
        if sys.argv[1:]==['--write']:out.write_bytes(data)
        assert data==out.read_bytes()
        for x in runs:print(x['model'],[(p['paths'],p['groups'],p['finish'])for p in x['passes']])
        print('15,000 separate follow-up positions')
