"""Offline transport and dialogue regression tests. No model is contacted."""
from run import batches, decode, endpoint
from score import ROOT, grade

for addr in ['https://example.invalid/test','http://127.0.0.1@other.invalid/x','http://127.0.0.1?url=x','http://localhost/abc#abc']:
    try:
        endpoint(addr)
    except ValueError:
        continue
    raise AssertionError('bad endpoint accepted')
for finish, msg, want in [('length',{},'truncated'),('stop',{'content':None},'unsupported'),('stop',{'content':'','refusal':'no'},'refusal'),('stop',{'content':''},'ok')]:
    res=decode({'choices':[{'finish_reason':finish,'message':dict(role='assistant',**msg)}]})
    assert res['status']==want
sizes=[]
def ask(history):
    sizes.append(len(history))
    if len(history)>1:
        assert history[-2]=={'role':'assistant','content':''}
    return {'status':'ok','answer':''}
rows=list(batches([ROOT/'prompts.jsonl'],ask))
assert sizes==([1]*11+[3,5,7])*25
assert grade(rows)['checked_histories']==350
def fail(history):
    if len(history)==3:
        raise TimeoutError
    return {'status':'ok','answer':'wrong'}
rows=list(batches([ROOT/'prompts.jsonl'],fail))
assert grade(rows)['status']=={'ok':275,'timeout':25,'skipped':50}
print('PASS: transport status, history and blocked dialogue')
