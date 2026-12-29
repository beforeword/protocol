import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import experiment,transport
from run import sha,wire
leg=sys.argv[1];i=int(leg[0])
raw=Path(leg+'.txt').read_text()
assert 'LOCK '+sha(Path('input.json').read_bytes())in raw and 'DONE '+str(i)+' ' in raw
m=json.loads(Path('models.json').read_bytes())[i]
assert 'MODEL '+str(i)+' '+m['id']+' '+m['revision']+' '+m['sha256'] in raw
blocks,t=transport.blocks(raw)
logs=Path('logs');logs.mkdir(exist_ok=True)
out=[]
def take(mode,kind,s,prompts):
    rows=[]
    for j in range(0,len(prompts),250):
        rows+=blocks.pop(f'{i}_{mode}_{kind}_{j}')
    assert [x[0]for x in rows]==[x[0]for x in prompts]
    out.extend([mode,kind,*r]for r in rows)
experiment.send(take)
assert not blocks
dest=logs/('m'+str(i)+'.jsonl')
dest.write_bytes(b''.join(wire(row)+b'\n' for row in out))
print('model',i,len(out),'errors',sum(r[3]=='error'for r in out),'length',sum(r[3]=='length'for r in out))
