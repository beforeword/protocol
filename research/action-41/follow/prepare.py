from pathlib import Path as P
import sys,hashlib,os,shutil,secrets,json
here=P(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent/'paths')]
import draw_extra,paired,validate
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base=P(sys.argv[1]);job=base/'job';old=P(sys.argv[2]);blind=base/'blind'
seed=blind/'draw.txt'
if not seed.exists():seed.write_text(secrets.token_hex(32))
values=draw_extra.make(seed.read_text()+'extra')
s=seed.read_text()+'newpairs'
pairs=paired.generate(s)
keys=validate.verify(pairs,[old/'blind/pairs.json',*[P(p) for p in sys.argv[3:]]])
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,separators=(',',':'))+'\n')
dump(blind/'key.json',values);dump(blind/'pairs.json',pairs);dump(blind/'expected.json',keys)
dump(job/'extra.json',[[q['id'],q['prompt']]for q in values]);(job/'pairs.txt').write_text(s)
for f in ['run.py','measure2.py','read.txt','extras.json']:shutil.copyfile(here/f,job/f)
for f in ['requests.json','profiles.json','weights.py','transport.py','models.json','paired.py','experiment.py']:shutil.copyfile(old/'job'/f,job/f)
(job/'receive.py').write_text((old/'job/receive.py').read_text().replace('import experiment,transport','import measure2 as experiment,transport'))
items='experiment.py paired.py profiles.json weights.py models.json requests.json extra.json pairs.txt run.py read.txt measure2.py extras.json'.split()
v=dict(files={f:sha(job/f)for f in items},source={f:sha(here/f)for f in ['draw_extra.py','route.py','plan.md','prepare.py']},keys={f.name:sha(f)for f in sorted(blind.iterdir())})
dump(job/'input.json',v);dump(here/'input.json',v)
os.chdir(job);sys.path.insert(0,str(job));import measure2
n=[]
def count(mode,key,sys,requests):
    if isinstance(sys,tuple)and sys[1]=='answers':
        for _,q in requests:
            a,b,c=q.splitlines()
            assert b[3:]!=c[3:]
    n.append(len(requests))
measure2.send(count)
print(len(n),sum(n));assert sum(n)==11470
