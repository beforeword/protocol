"""Recover unanswered follow-ups whose earlier completed copy was reissued by mistake."""
from pathlib import Path
import sys,json,base64
sys.path.insert(0,str(Path(__file__).resolve().parent))
import run,start

def work(model,inputs,systems,slots,index,manifest):
    assert index==1
    sessions={s[0]:s for s in inputs['sessions']}
    replies={}
    for group,original in json.loads(sys.argv[2]):
        g=sessions[group]
        row=run.query(model['id'],systems['2.7'],[group,g[1],original,g[3]])
        replies[group]=row
    data=run.wire(replies)
    print('RECOVER',run.sha(data),base64.b64encode(data).decode(),flush=True)
if __name__=='__main__':
    print('HISTORY',run.sha(Path(__file__).read_bytes()),run.sha(sys.argv[2].encode()),flush=True)
    run.call=start.call
    run.work=work
    run.main(int(sys.argv[1]))
