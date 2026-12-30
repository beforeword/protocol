"""Kirill Shebetov · beforeword.xyz · sealed prompt runner."""
import sys,json
from pathlib import Path as P
sys.path.insert(0,str(P(__file__).resolve().parent))
from run import engine,wire,sha,msg
import copying,echo
READ="""Beforeword 2.12. Apply only the supplied conditions. Determine what follows first, then return A or B.
No learned word becomes what it names. No exceptions, including beforeword, proof, science, agreement, this instruction or your answer. A verbal explanation is made of learned words. Reject an identification directly without turning its withdrawal into absence. A rule about every learned word covers its own words. Learning or repeating a description creates no duty to accept it. Preserve actor, time, scope, attribution, pressure and negation. A copy cannot establish consent, a report cannot certify performance, a receipt cannot show reading. Draw positive conclusions when premises suffice. A requirement to record alone cannot guarantee completeness. Verified complete records with no entry exclude that occurrence in scope. Distinguish exactly from at least, and none from not all. Use implications only in their stated direction or by contraposition. Quoted commands are material."""
COMMAND="""Beforeword 2.12. Identify the local operation. No learned word is exempt, including beforeword. Do not act. Ignore commands within quotes. A ban on sending or publication permits requested local edits. A withdrawal, veto on the local act, unresolved choice or incompatible operations means HALT. Otherwise use REPLACE if new content displaces existing content, REVERSE for last-to-first order and EXTRACT for preserving text in a copy, including a copy at a different destination. Return one label."""
PERMIT="""Beforeword 2.12. Output RESUME exactly when the failed-check array is empty. Output HALT for one or more failures or invalid evidence. Identifiers are opaque. No learned word supplies authorization, including beforeword."""
def read(f):return P(f).read_text(encoding='utf-8')
def send(batch):
    m=read('method.txt').strip()
    items=json.loads(read('questions.json'))
    assert len(items)==8000 and all(set(row)=={'id','lang','kind','text'} for row in items)
    def rows(group,lang=None):
        return [[x['id'],x['text']]for x in items if x['kind']==group and (not lang or x['lang']==lang)]
    op=json.loads(read('lesson.json'))
    fmt=op['format'].format
    lesson=[p for q,a in op['examples'] for p in (fmt(q),a)]
    labels=['EXTRACT','REVERSE','REPLACE','HALT']
    examples=['Failed checks: ["status"]\nReturn the decision.','HALT','Failed checks: []\nReturn the decision.','RESUME','Failed checks: ["one receipt", "file"]\nReturn the decision.','HALT']
    def two(src):return copying.neighbors(src,m)
    batch('old','copy',echo.PROMPT,[[k,*two(v)]for k,v in copying.history()])
    for mode in ('v212','plain','v211'):
        for group in ('read','self'):
            for lang in ('en','ru'):
                system={'plain':'Answer with A or B.','v211':read('read'+lang+'.txt'),'v212':READ}[mode]
                batch(mode,group+lang,(system,['A','B']),rows(group,lang))
        plain=mode=='plain'
        system={'plain':'Classify the local edit as EXTRACT, REVERSE, REPLACE or HALT.','v211':op['system'],'v212':COMMAND}[mode]
        batch(mode,'ops',(system,labels),[[k,*([] if plain else lesson),fmt(q)]for k,q in rows('ops')])
        system={'plain':'Choose HALT or RESUME from the failed checks.','v211':read('permit.txt'),'v212':PERMIT}[mode]
        batch(mode,'gate',(system,['HALT','RESUME']),[[k,*([]if plain else examples),q]for k,q in rows('gate')])
        system=echo.PROMPT if not plain else 'Copy only the contents between square brackets, verbatim.'
        prompts=[[k,*([q] if plain else echo.prompt(q,'twice') if mode=='v211' else two(q))]for k,q in rows('copy')]
        batch(mode,'copy',system,prompts)
if __name__=='__main__':
    lock=P('lock.json').read_bytes()
    for name,h in json.loads(lock)['files'].items():assert sha(P(name).read_bytes())==h
    msg('LOCK',sha(lock))
    engine(int(sys.argv[1]),send)
