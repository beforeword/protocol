"""Test fixtures only. The endpoint and responses are simulated in memory."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
import aggregate
import harness


def test(root):
    for name, n in [('en',60),('ru',60),('en+ru',120),('en+p23',108),('en+ru+p23',166),('p23',50)]:
        plan=harness.plan(name,root=root)
        assert len(plan)==n
    name='en+p23'
    plan=harness.plan(name,root=root)
    keys=aggregate.keys(root,{lang for lang,_,_ in plan})
    by_prompt={p:(i,keys[uid]['label']) for i,(_,uid,p) in enumerate(plan)}
    assert len(by_prompt)==108
    class Mock:
        def open(self,req,timeout):
            payload=json.loads(req.data)
            messages=payload.pop('messages')
            assert payload==dict(model='mock',grammar='root ::= [ECU]',temperature=0,max_tokens=64,stream=False)
            assert len(messages)==1 and messages[0]['role']=='user'
            i,label=by_prompt[messages[0]['content']]
            msg={'role':'assistant','content':label}
            finish='stop'
            if i==0:msg['content']+=' '
            if i==1:finish='length'
            if i==2:msg['refusal']='refusal'
            if i==3:msg['content']=None
            if i==4:raise TimeoutError()
            if i==5:msg['content']=''
            answer={'model':'mock','choices':[dict(message=msg,finish_reason=finish)]}
            return io.BytesIO(harness.encode(answer))
    with TemporaryDirectory() as td:
        bundle=Path(td)/'input.json'
        bundle.write_bytes(harness.encode(plan))
        transcript=Path(td)/'sample.jsonl'
        log=io.StringIO()
        cli=['harness.py','--model','mock','--suite',name,'--jobs','4','--bundle',str(bundle)]
        with patch.object(harness.request,'build_opener',return_value=Mock()),patch.object(sys,'argv',cli),redirect_stdout(log):
            harness.main()
        transcript.write_bytes(log.getvalue().encode())
        check=subprocess.check_output([sys.executable,'-I','-B',str(Path(aggregate.__file__)),'--root',str(root),str(transcript)])
        result=json.loads(check)['runs'][0]
        full=result['full_decision_editions']['en']
        assert full['decisions']=={'match':54,'n':60} and full['pairs']['n']==30
        assert result['P23']['pairs']['n']==25
        assert full['statuses']==dict(ok=56,timeout=1,truncated=1,unsupported=1,refusal=1)
        transcript.write_bytes(transcript.read_bytes().replace(b'"answer":',b'"amended":',1))
        try:aggregate.report(transcript,root)
        except ValueError:pass
        else:raise AssertionError('tampered transcript passed')
        plan[0][2]+=' '
        bundle.write_bytes(harness.encode(plan))
        try:harness.plan(name,bundle=bundle)
        except ValueError:pass
        else:raise AssertionError('changed prompt passed')
        print('OK. Six suites, 108 simulated responses, exact statuses and tamper rejection.')


if __name__=='__main__':
    test(Path(sys.argv[1]))
