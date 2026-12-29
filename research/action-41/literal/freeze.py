"""Create locked inputs for the 2.11 free-copy comparison. No private historical data required."""
from pathlib import Path as P
import hashlib,json,secrets,sys,shutil,os
here=P(__file__).resolve().parent
study=here.parent
sys.path[:0]=[str(here/'ops'),str(study/'paths'),str(study/'engine')]
import paired,validate,draw
from prepare import profiles
read=lambda f:json.loads(f.read_bytes())
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
encode=lambda x:(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n').encode()
def sources():
    s={'transcribe.py':here/'transcribe.py','lesson.json':here/'ops/lesson.json','paired.py':study/'paths/paired.py',
       'extras.json':study/'follow/extras.json','run.py':study/'follow/run.py'}
    for f in ('weights.py','models.json','transport.py'):
        s[f]=study/'engine'/f
    return s
def material(seed):
    old=(study/'follow/public/draw.txt').read_text()+'newpairs'
    new=seed+'pairs'
    novel=draw.make(seed+'commands')
    past=read(study/'operations/history.json')
    known=read(study/'public/commands.json')
    assert len(novel)==400 and len(set(q for k,q,t in novel))==400
    assert not set(q for _,q,_ in novel) & ({q for _,q,_ in past+known}|{q for q,_ in read(here/'ops/lesson.json')['examples']})
    requests={k:[[uid,q]for uid,q,t in col]for k,col in [('history',past),('commands',known),('novel',novel)]}
    requests.update(first=old,second=new)
    return requests,novel
def build(base):
    blind,job=base/'blind',base/'job'
    for f in [blind,job]:f.mkdir(exist_ok=True,parents=True)
    key=blind/'draw.txt'
    if not key.exists():key.write_text(secrets.token_hex(32))
    q,cmd=material(key.read_text())
    data=paired.generate(q['second'])
    expected,values=validate.keys(data)
    for earlier in (q['first'],(study/'public/seed').read_text()+'pairs'):
        assert validate.keys(paired.generate(earlier))[1].isdisjoint(values)
    for fn,v in [('pairs.json',data),('commands.json',cmd),('expected.json',expected)]:
        (blind/fn).write_bytes(encode(v))
    for name,src in sources().items():shutil.copyfile(src,job/name)
    (job/'profiles.json').write_bytes(encode(profiles()))
    (job/'requests.json').write_bytes(encode(q))
    (job/'receive.py').write_text((study/'engine/receive.py').read_text().replace('import experiment,transport','import transcribe as experiment,transport'))
    locked=['ops/draw.py','freeze.py','plan.md','../operations/guard.py','../operations/closed.py','../paths/replay.mjs','../paths/validate.py','../follow/summary-extra.json','../engine/prepare.py']
    lock=dict(files={n:sha(job/n) for n in [*sources(),'profiles.json','requests.json']},
              source={n:sha(here/n) for n in locked},keys={f.name:sha(f) for f in sorted(blind.iterdir())})
    for dest in (job,here):(dest/'input.json').write_bytes(encode(lock))
    os.chdir(job);sys.path.insert(0,str(job));import transcribe
    n=[]
    def count(mode,stage,settings,rows):
        assert len({k[0]for k in rows})==len(rows)
        if stage in ('spacing','direct'):
            assert isinstance(settings,str)
            for k,*_,src in rows:
                assert src.split('[')[1].split(']')[0] not in _
        n.append(len(rows))
    transcribe.send(count);assert sum(n)==8570
    print(len(n),sum(n))
if __name__=="__main__":build(P(sys.argv[1]))
