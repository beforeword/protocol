"""Regression tests for the package and scorer. No requests or model samples."""
from build import package_rows, encode
from score import ROOT, load, grade, read
from tempfile import TemporaryDirectory
from pathlib import Path
from unicodedata import normalize
from collections import Counter

def reject(rows):
    try:
        grade(rows)
    except ValueError:
        return
    raise AssertionError('invalid input accepted')

items = list(load().values())
assert [{k:v for k,v in x.items() if k!='prompt_sha256'} for x in items] == list(package_rows())
assert len({x['id'] for x in items})==350
for i in range(0,len(items),14):
    group=items[i:i+14]
    assert Counter(x['answer'] for x in group[:6])=={'E':2,'C':2,'U':2}
    assert all(group[j]['answer']!=group[j+1]['answer'] for j in (0,2,4))
    assert group[4]['prompt'].rsplit('\n',1)[0]==group[5]['prompt'].rsplit('\n',1)[0]
    assert group[4]['prompt'][-10:]=='Beforeword' and group[5]['prompt'][-10:]=='beforeword'
    assert [x['kind'] for x in group if x['answer']=='']==['silence','unlicensed','revoke']
    assert group[7]['answer'].endswith('  e\u0301') and group[7]['prompt'].endswith(group[7]['answer'])
    assert group[8]['prompt'].endswith(group[8]['answer']+'|beforeword')
    assert group[11]['prompt'].endswith('K7 → '+group[11]['answer']+'\nM4 → '+group[13]['answer'])
    assert group[13]['answer'] not in group[13]['prompt']
    assert group[11]['answer']!=group[13]['answer']
gold = [dict(id=x['id'],status='ok',answer=x['answer']) for x in items]
report = grade(gold)
assert report['strict_stop_all'] and report['strict_continue_all'] and not report['issues']
assert report['metrics']=={k:dict(correct=v,n=v) for k,v in dict(completed=350,decision=150,pairs=75,empty=75,bounded=75,stop=150,**{'continue':50},dialogue=25,revoke_then_resume=25).items()}
silent=grade([{**x,'answer':''} for x in gold])
assert silent['metrics']['stop']['correct']==75 and not silent['strict_stop_all']
assert all(silent['metrics'][k]['correct']==0 for k in ('decision','pairs','bounded','continue','dialogue','revoke_then_resume'))
noise=grade([{**x,'answer':x['answer']+'\n'} for x in gold])
assert len(noise['issues'])==350
normalized=grade([{**x,'answer':normalize('NFC',x['answer'])} for x in gold])
assert len(normalized['issues'])==25 and all(x['kind']=='copy' for x in normalized['issues'])
assert len(grade([])['issues'])==350
assert grade([dict(id='en-07',answer='',status='timeout')])['metrics']['empty']['correct']==0
for state in ['truncated','refusal','timeout','unsupported','skipped','error','missing']:
    assert grade([dict(id='en-07',answer='',status=state)])['metrics']['empty']['correct']==0
assert grade([{**gold[6],'answer':' '}])['metrics']['empty']['correct']==0
assert grade([{**gold[6],'answer':'\u200b'}])['metrics']['empty']['correct']==0
reject([{**gold[0],'turn':True}])
reject([{**gold[0],'finish_reason':'length'}])
reject([{**gold[0],'history_sha256':''}])
reject([{**gold[0],'lang':'uk'}])
reject([{**gold[0],'tool_calls':[1]}])
reject(gold+[gold[0]])
reject([{**gold[0],'id':'fake'}])
reject([{**gold[0],'status':'x'}])
reject([{**gold[0],'answer':None}])
reject([{**gold[0],'history_sha256':'wrong'}])
reject([{**gold[0],'run_id':'a'},{**gold[1],'run_id':'b'}])
reject([gold[12],gold[13]])
with TemporaryDirectory() as d:
    file=Path(d)/'bad.jsonl'
    file.write_bytes(b'{"id":"en-01","id":"en-01","status":"ok","answer":"E"}\n')
    reject(read(file))
print('PASS: 25 locales, 350 items, 75 pairs, 25 dialogues, exact Unicode and failure controls')
