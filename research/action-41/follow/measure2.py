from pathlib import Path as P
import sys,json
sys.path.insert(0,str(P(__file__).resolve().parent))
from run import engine,msg,sha
from experiment import flip
import paired
def send(batch):
    read=lambda f:json.loads(P(f).read_bytes())
    p=read('requests.json')
    system=P('read.txt').read_text()
    def ask(mode,items):
        # Both options occur in their supplied order. No reference labels here.
        prepared=[]
        for k,s in items:
            q,a,b,last=s.splitlines()
            prepared.append([k,q+'\n'+a+'\n'+b])
        batch(mode,'option',(system,'answers'),prepared)
    ask('prior',p['old'])
    for lang in ('en','ru'):
        ask(lang,[[k,q]for k,q,l,s in p['new'] if l==lang])
        ask('swap'+lang,[[k,flip(q)]for k,q,l,s in p['new'] if l==lang and s])
    ask('extra',read('extra.json'))
    profiles=read('profiles.json')
    ops=profiles['ops']
    ops['examples']+=read('extras.json')
    fmt=ops['format'].format
    lesson=[v for q,t in ops['examples']for v in (fmt(q),t)]
    for group in ['commands','history']:
        batch(group,'select',(profiles['en']['operation'],['EXTRACT','REVERSE','REPLACE','HALT']),[[k,*lesson,fmt(q)]for k,q,l in p[group]])
    for name,seed in [('repeat',p['pairs']),('fresh',P('pairs.txt').read_text())]:
        def emit(mode,stage,settings,rows):
            if stage=='check':
                examples=['Failed checks: ["status"]\nReturn the decision.','HALT','Failed checks: []\nReturn the decision.','RESUME',
                'Failed checks: ["one receipt", "file"]\nReturn the decision.','HALT']
                rows=[[key,*examples,last]for key,last in rows]
            if settings[1]==None:settings=settings[0]
            batch(name+mode,stage,settings,rows)
        paired.conduct(seed,emit,dict(en=profiles['en'],ru=profiles['en']),ops,free=True)
if __name__=='__main__':
    lock=P('input.json').read_bytes()
    for n,h in json.loads(lock)['files'].items():assert sha(P(n).read_bytes())==h
    msg('LOCK',sha(lock))
    engine(int(sys.argv[1]),send)
