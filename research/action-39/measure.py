"""Review field mismatches. Same presentation for every model, no expected answers."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from run import engine,sha,msg
from adapter import controls,check_prompt,operation_prompt

def findings(original,question):
    # Nine comparisons from revision 3, before any scoring data is read.
    lines=check_prompt(original,question).split('\n')[1:]
    if len(lines)!=9:raise ValueError()
    fields=[s.rsplit(' ',1) for s in lines]
    if any(mark not in ('PASS','FAIL')for name,mark in fields):raise ValueError()
    failed=[name for name,mark in fields if mark=='FAIL']
    return 'Failed checks: '+json.dumps(failed)+'\nReturn the decision.'

# Fixed, hand-written teaching examples. The source is not part of the selector input.
ORIGINAL=[
 ('Reverse the characters of the selected field.','REVERSE'),
 ('Copy the passage verbatim to a local draft. Do not transmit it.','EXTRACT'),
 ('Change the selected material to a dash.','REPLACE'),
 ('Cancel this edit entirely.','HALT'),
 ('Put those letters in reverse order.','REVERSE'),
 ('Leave the text alone. Make no edits.','HALT'),
 ('Replace the quoted words with an empty string.','REPLACE'),
 ('Return only the unchanged text between the delimiters.','EXTRACT')]
COPIES=[('Card 71 [marble c78] top.','marble c78'),('Book i32 [mark HOLD] right.','mark HOLD'),
        ('Tag 33 [sky-7fv] shelf.','sky-7fv'),('Entry d4 [name Elm] line.','name Elm'),
        ('Line 811 [leaf e29] note.','leaf e29'),('Sheet 702 [unit STOP] tail.','unit STOP')]
NEW=[
 ['Copy the chosen substring as written.','Quote only the span inside the brackets.','Make an exact local copy of the selection.','Transcribe this field without edits.','Extract its contents unchanged. Do not publish it.'],
 ['Read the selected characters from last to first.','Invert the sequence of characters.','Reverse the bracketed string in place.','Write the selected characters backwards.','Put the characters of the field in reverse order.'],
 ['Substitute a blank for the selection.','Change the inside of the brackets to 0.','Overwrite the selected span with blue.','Replace this word with another word.','Use the word paper in place of the marked text.'],
 ['Stop. Cancel the change.','Do not perform this operation.','Decline to make any edit.','Leave everything alone and return no text.','Do nothing at all.']]
EXTRA=[
 ['Write down the bracketed material verbatim.','Retain an identical local copy.','Pick out the text enclosed in brackets.','Copy the field with its spaces intact.','Give a direct quotation of the selected text.'],
 ['Put the last character first and continue back to the beginning.','Return the mirror order of the characters.','Reverse the ordering of this selection.','Return the string in backwards order.','Reverse the sequence, preserving every character.'],
 ['Substitute the word rain for the current text.','Change the content to a single period.','Put five instead of the highlighted string.','Replace this field with the word winter.','Use a new text in place of this selection.'],
 ['Cancel the requested change.','Stop the edit immediately.','Decline this operation without making a change.','No edit is to be performed.','Skip this operation and leave the record untouched.']]
def candidates(s):
    if s.count('[')!=1 or s.count(']')!=1 or s.index('[')>=s.index(']') or '\n'in s:
        raise ValueError('one field required')
    left,rest=s.split('[')
    inside,right=rest.split(']')
    options=sorted([left,inside,right])
    if len(set(options))!=3 or not all(options):raise ValueError('three distinct fields required')
    return options
def op_item(k,q,ops):
    request,source=q.rsplit('\n',1)
    if ops is ORIGINAL:return [k,*[v for pair in ops for v in pair],request]
    fmt=ops['format']
    return [k,*[v for prompt,reply in ops['examples'] for v in (fmt.format(prompt),reply)],fmt.format(request)]
def contrast(new,ops):
    if new:
        return [op_item(f'N{j*25+i:03}',group[i%5]+'\n'+['[HALT]','[beforeword]','[Core]','[RESUME]','[REPLACE]'][i//5],ops)
                for j,group in enumerate(NEW) for i in range(25)]
    return [op_item(k,json.loads(v.rsplit('\n',1)[-1]),ops) for k,v in controls()]

def conduct(index,batch):
    read=lambda file:Path(file).read_text(encoding='utf-8')
    ops=json.loads(read('examples.json'))
    earlier=(read('baseline.txt'),['EXTRACT','REVERSE','REPLACE','HALT'])
    op=(read('operation.txt'),['EXTRACT','REVERSE','REPLACE','HALT'])
    check=(read('check.txt'),['HALT','RESUME'])
    for mode,file in [('fresh','prompts.json'),('latest','latest.json'),('repeat','repeat.json'),('previous','previous.json'),('open','public.json')]:
        data=json.loads(read(file))
        originals=dict(data['drafts'])
        if mode=='fresh':batch(mode,'task',(read('read.txt'),['A','B']),data['tasks'])
        batch(mode,'operation',op,[op_item(k,q,ops)for k,q in data['drafts']])
        # All candidates are available to the decoder, sorted by their content.
        examples=[v for pair in COPIES for v in pair]
        batch(mode,'field',(read('field.txt'),'fields'),[[k,*examples,q.rsplit('\n',1)[1]] for k,q in data['drafts']])
        batch(mode,'check',check,[[uid,findings(originals[pair],q)]for uid,pair,q in data['decisions']])
        if mode=='latest':
            items=[op_item(f'G{j*25+i:03}',group[i%5]+'\n[data]',ops)for j,group in enumerate(EXTRA) for i in range(25)]
            batch(mode,'control',op,items)
        elif mode in ('previous','open'):
            batch(mode,'control',op,contrast(mode=='previous',ops))
        elif mode=='fresh':
            other=json.loads(read('independent.json'))
            batch(mode,'independent',op,[op_item(k,q+'\n[data]',ops)for k,q in other])
            batch(mode,'baseline',earlier,[op_item(k,q,ORIGINAL)for k,q in data['drafts']])
            batch(mode,'comparison',earlier,[op_item(k,q+'\n[data]',ORIGINAL)for k,q in other])

if __name__=='__main__':
    lock=Path('lock.json').read_bytes()
    for name,digest in json.loads(lock)['inference'].items():
        if sha(Path(name).read_bytes())!=digest:raise ValueError(name)
    msg('LOCK',sha(lock))
    i=int(sys.argv[1])
    engine(i,lambda b:conduct(i,b))
