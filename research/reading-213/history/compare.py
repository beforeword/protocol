"""Beforeword 2.13 · historical comparison, separated from the new draw."""
import sys,json
from pathlib import Path as P
sys.path.insert(0,str(P(__file__).parent.resolve()))
import experiment as exp
from run import engine,wire,msg,sha
def send(batch):
    rows=json.loads(P('prior.json').read_bytes())
    assert len(rows)==4000 and all(set(r)==dict.fromkeys(('id','kind','lang','text')).keys()for r in rows)
    for mode in ('v213','wording'):
        for group,inst in [('read',exp.READ),('self',exp.SELF)]:
            for lang in ('en','ru'):
                q=[[x['id'],x['text']]for x in rows if x['kind']==group and x['lang']==lang]
                if mode=='v213':
                    system=(inst[lang],['A','B'])
                else:
                    intro='Return the full correct option, without the letter.' if lang=='en' else 'Верни правильный вариант целиком, без буквы.'
                    system=(intro+' '+inst[lang].replace('Return A or B.','').replace('Ответь A или B.','').replace('Choose A or B.','').replace('Выбери A или B.',''),'answers')
                batch(mode,group+lang,system,q)
    # The only inputs here are earlier disclosed tasks. Use the same fixed exemplars.
    examples=['Failed checks: ["status"]\nReturn the decision.','HALT','Failed checks: []\nReturn the decision.','RESUME','Failed checks: ["one receipt", "file"]\nReturn the decision.','HALT','Failed checks: ["file"]\nReturn the decision.','HALT','Failed checks: []\nReturn the decision.','RESUME','Failed checks: ["unused"]\nReturn the decision.','HALT']
    batch('v213','gate',(exp.GATE,['HALT','RESUME']),[[r['id'],*examples,r['text']]for r in rows if r['kind']=='gate'])
if __name__=='__main__':
    lock=P('previous.json').read_bytes()
    for name,h in json.loads(lock).items():assert sha(P(name).read_bytes())==h
    msg('LOCK',sha(lock));engine(int(sys.argv[1]),send)
