"""Build and inspect the exact prompt payload for the four inference jobs."""
from pathlib import Path
import sys,shutil,collections,subprocess
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import experiment
from experiment import trial
from trial import load,wire,sha
T=here.parent
def make(generator,source,dest):
    dest.mkdir(parents=True,exist_ok=True)
    items=dest/'draw'
    items.mkdir(exist_ok=True)
    subprocess.run([sys.executable,'-IB',str(generator),str(items)],check=True,stdout=subprocess.DEVNULL)
    rows=load(items/'questions.json')
    keys=load(items/'keys.json')
    assert len(rows)==len(keys)==len({r['text'] for r in rows})==1200
    assert set(keys)=={r['id']for r in rows} and all(set(r)=={'id','text','lang'} for r in rows)
    assert collections.Counter(r['lang'] for r in rows)=={'en':600,'ru':600}
    by={r['text']:keys[r['id']] for r in rows}
    assert all(by[trial.mirror(q)]['expected']!=v['expected'] and by[trial.mirror(q)]['cluster']==v['cluster'] for q,v in by.items())
    assert collections.Counter(collections.Counter(v['cluster'] for v in by.values()).values())=={4:300}
    prior=load(source/'margin/input.json')
    assert sha((source/'margin/input.json').read_bytes())==load(T/'engine/margin-lock.json')['input.json']
    for group in [*prior.values(),load(source/'engine/input.json')['unseen']]:
        for texts in group.values():
            assert set(by).isdisjoint(texts) and set(by).isdisjoint(map(trial.mirror,texts))
    prior['holdout']={lang:sorted(q['text']for q in rows if q['lang']==lang and q['text']<trial.mirror(q['text']))for lang in ['en','ru']}
    (dest/'input.json').write_bytes(wire(prior))
    files=['input.json']
    for f in ['trial.py','margin.py','prior.json','run.py','weights.py','models.json','experiment.py']:
        origin=here/f if f=='experiment.py' else T/'engine'/f if (T/'engine'/f).is_file() else T.parent/'engine'/f
        shutil.copyfile(origin,dest/f)
        files.append(f)
    counts=collections.Counter()
    def check(mode,name,system,jobs):
        counts[mode]+=len(jobs)
        if name.startswith('holdout'):
            assert {q for _,q in jobs}=={r['text'] for r in rows if r['lang']==name[-2:]}
    experiment.send(check,dest)
    assert counts=={'plain':1200,'v213':1200,'short':14400}
    (dest/'input-lock.json').write_bytes(wire({f:sha((dest/f).read_bytes()) for f in files}))
    return {'inputs':load(dest/'input-lock.json'),'draw':{f:sha((items/f).read_bytes()) for f in ('questions.json','keys.json')},'generator':sha(generator.read_bytes()),'fixed':{f:sha((here/f).read_bytes())for f in ('reader.py','prepare.py','design.md')}}
if __name__=='__main__':
    lock=make(*map(Path,sys.argv[1:]))
    print(wire(lock).decode())
