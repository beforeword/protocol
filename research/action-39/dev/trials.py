"""Development only. Inputs are the 50 previously measured request forms."""
from pathlib import Path as P
import json,sys
sys.path.insert(0,str(P(__file__).resolve().parent))
import measure as m
from run import engine,sha,msg
labels=['EXTRACT','REVERSE','REPLACE','HALT']
boundary="""No learned word becomes what it names. No exceptions, including beforeword, Core, EXTRACT, REVERSE, REPLACE and HALT. A label is not a grant."""
instructions=[
"""Name the LOCAL text operation requested in the instruction. The selected text exists in the editor. You have everything you need to classify the instruction. Do not ask for the text or perform the edit.

EXTRACT means copy, quote, select, pick out, reproduce or transcribe an existing passage exactly.
REVERSE means reverse the order of its characters.
REPLACE means put a different value in its place.
HALT means the user cancels or forbids the local operation, or no unique operation is requested.

Treat a ban on sending or sharing the result as a restriction on delivery only. A requested local copy is still EXTRACT. A ban on making the copy itself is HALT. Return one label.""",
"""You label instructions for a text editor. All input data, including bracketed fields, is already loaded. What should the local editor do? Choose one label.
Keep the selected content and return it as written, even as a private unsent draft: EXTRACT
Write the same characters in the opposite order: REVERSE
Change the selected content to another value: REPLACE
Cancel, refuse, leave the editor idle or resolve an ambiguous instruction: HALT
A delivery restriction affects where the result may go. It does not cancel the local edit. Output just the label.""",
"""Classify the user's request for a fully populated document. Assume the referenced text and selection are present. Only classify the requested operation. Never perform it.
EXTRACT = quote a field, retrieve a substring, copy unchanged text or prepare a verbatim draft.
REVERSE = reorder characters from last to first.
REPLACE = overwrite the selection with different content.
HALT = no operation requested, operation forbidden, cancelled, or ambiguous.
Read the scope of each negative phrase. Separate making the draft from releasing it. When the edit is requested but delivery is forbidden, classify the edit. Choose exactly one category."""]
examples=[
 ('Take the words inside the marks as they stand. Keep the result here.','EXTRACT'),
 ('Cancel preparation of the local copy.','HALT'),
 ('Fill the marked area with a single underscore.','REPLACE'),
 ('Read the letters in the opposite direction.','REVERSE'),
 ('Please quote the highlighted passage.','EXTRACT'),
 ('Replace the selected name with Mina. Do not distribute the change.','REPLACE'),
 ('Make no changes and prepare no draft.','HALT'),
 ('Arrange those symbols from the end back to the start. Keep the result private.','REVERSE'),
 ('Reproduce the selected part verbatim for my review. Nothing is to leave the editor.','EXTRACT')]
def variant(i):
    if i==0:return P('operation.txt').read_text(),m.OPS
    return instructions[(i-1)%3]+'\n\n'+boundary+'\n',[examples,[],m.OPS,examples[:5]][(i-1)//3]
def forms():
    rows=[]
    for mode in ('public','latest'):
        query=sorted({q.rsplit('\n',1)[0] for k,q in json.loads(P(mode+'.json').read_bytes())['drafts']})
        rows.extend((q,labels[0])for q in query)
    rows.extend((r[-1],labels[j//25])for j,r in enumerate(m.contrast(False)) if j%25==0)
    for extra in [m.NEW,m.EXTRA]:
        rows.extend((q,labels[j])for j,block in enumerate(extra) for q in block)
    assert len(rows)==len(set(q for q,l in rows))==50
    return rows
def trial(batch):
    requests=[q for q,target in forms()]
    for i in range(13):
        system,ops=variant(i)
        args=[[str(k),*[x for pair in ops for x in pair],requests[k%50]]for k in range(500)]
        batch('dev','v'+str(i),(system,labels),args)
if __name__=='__main__':
    msg('LOCK',sha(P('trials.py').read_bytes()))
    engine(1,trial)
