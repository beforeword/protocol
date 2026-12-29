"""Second development pass. Preserve native EXTRACT, REPLACE, REVERSE and HALT."""
from pathlib import Path as P
import sys,json
sys.path.insert(0,str(P(__file__).resolve().parent))
import trials as t
from run import engine,sha,msg
notes="""Which operation is requested by the editor instruction? Decide what to do locally, even when sending is forbidden.
EXTRACT: get an exact copy. This includes quoting, picking out an existing part, retrieving a field and preparing a local draft.
REVERSE: write characters in reverse order.
REPLACE: set selected content to another value.
HALT: cancel or forbid the local edit, or stop for an unclear request.
Classify only. The editor already has the source. Return one label."""
extra=[
 ('Replace the letters within the marks by the digit 7.','REPLACE'),
 ('Please quote what is inside the parentheses.','EXTRACT'),
 ('Do not copy anything. Cancel the local job.','HALT'),
 ('Select the passage between the quotation marks.','EXTRACT'),
 ('Turn the marked sequence around, character by character.','REVERSE'),
 ('Prepare a local draft. Reproduce the highlighted string for review. No sending is allowed.','EXTRACT')]
def variant(i):
    inp=[P('operation.txt').read_text(),t.variant(9)[0],notes+'\n\n'+t.boundary+'\n'][i%3]
    examples=[t.m.OPS+extra,t.m.OPS+extra[0:2]+extra[3:4]+extra[-1:],t.m.OPS,extra+t.m.OPS][(i//3)%4]
    form=['{}','Local instruction: {}\nRequested operation:','Classify this request: {}'][i//12]
    return inp,examples,form
def trial(batch):
    requests=[q for q,target in t.forms()]
    for i in range(36):
        system,ops,fmt=variant(i)
        demo=[x for q,label in ops for x in (fmt.format(q),label)]
        args=[[str(k),*demo,fmt.format(requests[k%50])]for k in range(250)]
        batch('dev','v'+str(i),(system,t.labels),args)
if __name__=='__main__':
    msg('LOCK',sha(P('variants.py').read_bytes()))
    engine(1,trial)
