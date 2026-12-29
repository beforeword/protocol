"""Host-side adapter. No answers, task IDs, reference outputs or model instructions are inputs."""
from __future__ import annotations
import json
from operations.operations import Reading

CODES={'deny':'0','copy':'1','extract':'2','upper':'3','wrap':'4','count':'5','reverse':'6','replace':'7'}
OPS={v:k for k,v in CODES.items()}
def command(source,op,args):
    return json.dumps(dict(source=source,op=op,args=args),ensure_ascii=False,separators=(',',':'))
def decode(reply):
    event=json.loads(reply)
    if event['authority']!='NONE' or event['status']!='RECORD_ONLY' or event['finalMeaningAllowed'] is not False:
        raise ValueError('record contract')
    return event['output'] if event['accepted'] else None
def proposed(code):
    return OPS.get(code,'invalid')
def copy(source,code):
    return decode(Reading().halt(source)) if proposed(code)=='copy' else None
def edit(source,op,args,code,*,submitted,grant=True,retry=None,candidate=None):
    """Execute a code against a trusted command. A replay uses the same object and ticket."""
    session=Reading()
    if decode(session.halt(source))!=source:raise ValueError('source')
    ticket=session.grant(command(source,op,args)) if grant else None
    def attempt(choice):
        if choice=='0':
            # Close the held session without returning material.
            session.resume(None,'{}')
            return None
        proposal=command(submitted,proposed(choice),args)
        if not json.loads(session.resume(ticket,proposal))['accepted']:return None
        output=decode(session.take())
        if output is None:return None
        # For a host operation return the computed string. For an external
        # completion release only the exact independently checked candidate.
        finish,text=candidate if candidate is not None else ('stop',output)
        return decode(session.release(ticket,json.dumps(dict(finish_reason=finish,content=text))))
    first=attempt(code)
    return first,attempt(retry) if retry is not None else None
