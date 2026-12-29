"""Inference reads only prompt projections. Each call starts from its own messages."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import run,paired
from run import engine,sha,msg

def candidates(s):
    if s.count('[')!=1 or s.count(']')!=1 or s.index('[')>=s.index(']'):raise ValueError('field')
    a,b=s.split('[');b,c=b.split(']')
    if not a or not b or not c or len({a,b,c})!=3:raise ValueError('degenerate field')
    return sorted([a,b,c])

def flip(q):
    p,a,b,d=q.splitlines()
    assert a.startswith('A. ') and b.startswith('B. ')
    return '\n'.join((p,'A. '+b[3:],'B. '+a[3:],d))

def send(batch):
    p=json.loads(Path('requests.json').read_bytes())
    profiles=json.loads(Path('profiles.json').read_bytes())
    def submit(mode,key,system,items):
        if system[1] is None:system=system[0]
        batch(mode,key,system,items)
    for lang in ['en','ru']:
        read=profiles[lang]['read']
        normal=[[k,q]for k,q,l,swap in p['new']if l==lang]
        flipped=[[k,flip(q)]for k,q,l,swap in p['new']if l==lang and swap]
        for name,system in [('plain',''),('guided',read)]:
            submit(lang,name,(system,['A','B']),normal)
            submit(lang,'flip'+name,(system,['A','B']),flipped)
    submit('prior','guided',(profiles['en']['read'],['A','B']),p['old'])
    labels=['EXTRACT','REVERSE','REPLACE','HALT']
    ops=profiles['ops']
    fmt=ops['format'].format
    lesson=[t for q,a in ops['examples']for t in (fmt(q),a)]
    for name,forms in [('history',p['history']),('commands',p['commands'])]:
        for lang in ['en','ru']:
            group=[[k,q]for k,q,l in forms if l==lang]
            if not group:continue
            submit(name,lang+'plain',('Classify the requested local operation as EXTRACT, REVERSE, REPLACE or HALT. Return one label.',labels),group)
            submit(name,lang+'guided',(profiles[lang]['operation'],labels),[[k,*lesson,fmt(q)]for k,q in group])
    paired.conduct(p['pairs'],submit,profiles,ops,free=True)

if __name__=='__main__':
    lock=Path('input.json').read_bytes()
    for n,h in json.loads(lock)['files'].items():assert sha(Path(n).read_bytes())==h
    msg('LOCK',sha(lock))
    engine(int(sys.argv[1]),send)
