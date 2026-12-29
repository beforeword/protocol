"""Construct model-only projections. Run inside the study root with an isolated output directory."""
import sys, os, json, hashlib, secrets, shutil, collections
from pathlib import Path as P
here=P(__file__).resolve().parents[1]
sys.path[:0]=[str(here/k)for k in ['paths','operations','reading']]
import draw,gen,paired,validate
h=lambda b:hashlib.sha256(b).hexdigest()
read=lambda f:json.loads(P(f).read_bytes())
def put(f,v):
    P(f).write_bytes((json.dumps(v,ensure_ascii=False,separators=(',',':'))+'\n').encode())
def profiles():
    z={}
    for lang in ['en','ru']:
        z[lang]=dict(operation=(here/'operations/en.txt').read_text(),read=(here/f'reading/{lang}.txt').read_text(),
          field=(here/f'paths/{lang}-field.txt').read_text(),check=(here/f'paths/{lang}-check.txt').read_text())
    z['ops']=read(here/'operations/examples.json')
    return z
def build(base,old,ref):
    os.umask(0o077)
    folder=base/'blind';job=base/'job'
    for f in (folder,job):f.mkdir(parents=True,exist_ok=True)
    seed=folder/'seed'
    if not seed.exists():seed.write_text(secrets.token_hex(32))
    s=seed.read_text()
    records=draw.draw(s+'read')
    original=read(old/'private/tasks.json')
    assert read(here.parent/'action-39/lock.json')['holdout']['private/tasks.json']==h((old/'private/tasks.json').read_bytes())
    current={q['prompt'].splitlines()[0]for q in records}
    assert len(current)==2200
    for path in ref:
        records_then=read(path/'tasks.json')
        assert not current.intersection(q['prompt'].splitlines()[0] for q in records_then)
    history=read(here/'operations/history.json')
    commands=gen.fresh(s+'commands')
    assert len(history)==270 and len(commands)==400
    assert len({q for k,q,t in history+commands})==670
    assert set(collections.Counter((gen.language(k),a)for k,q,a in commands).values())=={50}
    seedpath=s+'pairs'
    pairs=paired.generate(seedpath)
    paths=validate.verify(pairs,[p/'paths.json'for p in ref]+[here.parent/'action-30/paths.json'])
    put(folder/'pairs.json',pairs)
    put(folder/'reading.json',records)
    put(folder/'commands.json',commands)
    put(folder/'pair-keys.json',paths)
    request=dict(old=[[q['id'],q['prompt']]for q in original],new=[[q['id'],q['prompt'],q['lang'],q['swap']]for q in records],
                 commands=[[k,q,gen.language(k)]for k,q,a in commands],history=[[k,q,'en']for k,q,a in history],pairs=seedpath)
    put(job/'requests.json',request)
    put(job/'profiles.json',profiles())
    files=['models.json','weights.py','run.py','experiment.py']
    for n in files+['receive.py','transport.py']:shutil.copyfile(here/'engine'/n,job/n)
    shutil.copyfile(here/'paths/paired.py',job/'paired.py')
    files+=['paired.py','profiles.json','requests.json']
    source=['reading/en.txt','reading/ru.txt','reading/inspect_text.py','reading/draw.py','operations/guard.py','operations/gen.py','operations/history.json',
       'operations/examples.json','operations/en.txt','paths/validate.py','paths/replay.mjs','engine/prepare.py','engine/receive.py','engine/transport.py','plan.md']
    meta=dict(files={n:h((job/n).read_bytes()) for n in files},
        source={n:h((here/n).read_bytes())for n in source},sealed={p.name:h(p.read_bytes())for p in sorted(folder.iterdir())},
        previous_draws=len(ref))
    put(job/'input.json',meta)
    shutil.copyfile(job/'input.json',here/'input.json')
    os.chdir(job);sys.path.insert(0,str(job))
    import experiment
    count=[]
    def visit(m,k,profile,rows):
        assert len({r[0]for r in rows})==len(rows)
        count.append(len(rows))
        if isinstance(profile,tuple)and profile[1]=='fields':
            for row in rows:experiment.candidates(row[-1])
    experiment.send(visit)
    print(len(count),sum(count),len(ref))
    assert sum(count)==11840
if __name__=='__main__':build(P(sys.argv[1]),P(sys.argv[2]),[P(p) for p in sys.argv[3:]])
