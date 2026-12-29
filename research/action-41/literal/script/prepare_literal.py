from pathlib import Path as P
import sys,secrets,shutil,os,json
here=P(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from freeze import paired,validate,read,sha,encode,profiles,sources
def material(seed):
    root=here.parents[1]
    return {'previous':(root/'literal/echo/public/draw.txt').read_text()+'copy','sample':(root/'follow/public/draw.txt').read_text()+'newpairs','new':seed+'scripts'}
def setup(base):
    b,j=base/'blind',base/'job'
    if not (b/'draw.txt').exists():(b/'draw.txt').write_text(secrets.token_hex(32))
    q=material((b/'draw.txt').read_text())
    data=paired.generate(q['new']);e,z=validate.keys(data)
    for x in [q['sample'],q['previous'],(here.parent/'public/draw.txt').read_text()+'pairs',(here.parents[1]/'public/seed').read_text()+'pairs']:
        assert validate.keys(paired.generate(x))[1].isdisjoint(z)
    (b/'expected.json').write_bytes(encode(e))
    (b/'pairs.json').write_bytes(encode(data))
    paths=sources();del paths['lesson.json'],paths['transcribe.py']
    paths['literal.py']=here/'literal.py'
    for k,p in paths.items():shutil.copyfile(p,j/k)
    (j/'receive.py').write_text((here.parents[1]/'engine/receive.py').read_text().replace('import experiment,transport','import literal as experiment,transport'))
    (j/'requests.json').write_bytes(encode(q));(j/'profiles.json').write_bytes(encode(profiles()))
    lock=dict(files={k:sha(j/k)for k in [*paths,'requests.json','profiles.json']},source={n:sha(here/n)for n in ['plan.md','prepare_literal.py','../echo/summary.json']},keys={f.name:sha(f)for f in sorted(b.iterdir())})
    for f in [here,j]:(f/'input.json').write_bytes(encode(lock))
    os.chdir(j);sys.path.insert(0,str(j));import literal
    counts=[]
    literal.send(lambda m,t,s,rows:counts.append(len(rows)))
    assert sum(counts)==3850
    print(sum(counts))
if __name__=='__main__':setup(P(sys.argv[1]))
