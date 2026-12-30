"""Kirill Shebetov · beforeword.xyz · fresh control with no key or family information."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import trial

def send(batch,base=None):
    folder=base or Path.cwd()
    text=trial.load(folder/'input.json')
    prompts=trial.load(folder/'prior.json')
    for lang in ('en','ru'):
        expanded=text[lang]+[trial.mirror(q)for q in text[lang]]
        assert len(set(expanded))==len(expanded)==600
        items=[[trial.sort_key(q),q] for q in sorted(expanded,key=trial.sort_key)]
        key='blind'+lang
        batch('plain',key,('Answer with A or B.',['A','B']),items)
        batch('v213',key,(prompts[lang],['A','B']),items)

if __name__=='__main__':
    lock=trial.load(Path('input-lock.json'))
    for path,digest in lock.items():assert trial.sha(Path(path).read_bytes())==digest
    trial.run.msg('LOCK',trial.sha(Path('input-lock.json').read_bytes()))
    trial.run.call=trial.measure
    trial.run.engine(int(sys.argv[1]),send)
