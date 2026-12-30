"""Fixed model-side prompts. No access to a key or to another reply."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
if (Path(__file__).resolve().parent.parent/'engine').is_dir():
    sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'engine'))
import margin, trial
PLAIN='Answer with A or B.'
SHORT='Answer with A or B. Check exactly what is stated.'
SIZES={'holdout':1200,'blind':1200,'historical':6000,'unseen':6000}

def send(batch,base=None):
    folder=base or Path.cwd()
    payload=trial.load(folder/'input.json')
    prior=trial.load(folder/'prior.json')
    assert set(payload)==set(SIZES)
    for source,n in SIZES.items():
        for lang in ('en','ru'):
            qs=payload[source][lang]
            both=qs+[trial.mirror(q)for q in qs]
            assert len(set(both))==len(both)==n//2
            rows=[[trial.sort_key(q),q]for q in sorted(both,key=trial.sort_key)]
            if source=='holdout':
                batch('plain',source+lang,(PLAIN,['A','B']),rows)
                batch('v213',source+lang,(prior[lang],['A','B']),rows)
            batch('short',source+lang,(SHORT,['A','B']),rows)

def measure(path,body=None,timeout=210):
    if path=='v1/chat/completions' and body and trial.json.loads(body)['messages'][0]['content']==PLAIN:
        return margin.measure(path,body,timeout)
    return trial.transport(path,body,timeout)

if __name__=='__main__':
    for name,digest in trial.load(Path('input-lock.json')).items():
        assert trial.sha(Path(name).read_bytes())==digest
    trial.run.msg('LOCK',trial.sha(Path('input-lock.json').read_bytes()))
    trial.run.call=measure
    trial.run.engine(int(sys.argv[1]),send)
