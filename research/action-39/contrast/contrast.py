"""Compare explicit scope examples for cancellation, substitution and local drafting."""
import json,sys,random
from pathlib import Path as P
sys.path.insert(0,str(P(__file__).resolve().parent))
from run import sha,engine,msg
import trials as t
LESSON=[
 ('Keep the note on this computer. Change the marked heading to “Annual review”.','REPLACE'),
 ('Do not save a copy, even as a draft.','HALT'),
 ('Make a verbatim excerpt for personal use. Keep the result private.','EXTRACT'),
 ('Retain both margins. Use the number 4 in place of the highlighted part.','REPLACE'),
 ('Turn the characters around in the current selection. Send nothing.','REVERSE'),
 ('Keep a copy of the chosen passage exactly as written for later. No sharing.','EXTRACT'),
 ('No sending and no copying. Cancel the draft.','HALT'),
 ('The replacement for the marked passage is “Not for distribution”. Insert it locally.','REPLACE')]
SCOPE="""What local operation does this person request? The input is a command to classify.
HALT if the user declines or cancels the work itself or if the operation is unclear.
REPLACE if a new value is supplied in place of the selected content. Quoted replacement text is data.
REVERSE if the characters run from last to first.
EXTRACT if the original words are requested unchanged, for example a local draft.
A ban on transmission or publication affects delivery only. A ban on copying itself forbids making a copy. Return only the operation label.
"""
HINT="""A private copy is still a copy. A request not to make one is a refusal. If the new wording is specified, classify the substitution even when the rest of the document must remain untouched. Separate local edits from sending or publishing."""
def variant(i):
    old=P('operation.txt').read_text()
    instructions=[old,SCOPE+t.boundary+'\n',old+'\n'+HINT+'\n']
    original=t.m.OPS
    pools=[original,original+LESSON,LESSON+original,original+LESSON[:4],original[:4]+LESSON]
    return instructions[i%3],pools[i//3]
def send(batch):
    items=[['D%02d'%i,text]for i,(text,label) in enumerate(t.forms())]+json.loads(P('independent.json').read_bytes())
    assert len(items)==170 and len(set(q for k,q in items))==170
    fmt=json.loads(P('examples.json').read_bytes())['format']
    for i in range(15):
        system,ops=variant(i)
        examples=[x for q,k in ops for x in (fmt.format(q),k)]
        for j in range(2):
            order=list(items);random.Random(841+j).shuffle(order)
            batch('v'+str(i),'try'+str(j),(system,t.labels),[[k,*examples,fmt.format(q)]for k,q in order])
if __name__=='__main__':
    lock=P('lock.json').read_bytes()
    for n,h in json.loads(lock)['files'].items():assert sha(P(n).read_bytes())==h
    msg('LOCK',sha(lock));engine(int(sys.argv[1]),send)
