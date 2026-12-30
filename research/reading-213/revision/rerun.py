"""Kirill Shebetov · beforeword.xyz · separately recorded proposal-only revision."""
import sys,json
from pathlib import Path as P
sys.path.insert(0,str(P(__file__).resolve().parent))
from project import SYSTEM,EXAMPLES,prompt
from run import engine,sha,msg
def send(batch):
    rows=json.loads(P('lists.json').read_bytes())
    assert len(rows)==6500
    for group in ('prior','new','extra'):
        tasks=[[id,*EXAMPLES,prompt(failed)]for tag,id,failed in rows if tag==group]
        batch('r1',group,(SYSTEM,['HALT','RESUME']),tasks)
if __name__=='__main__':
    raw=P('revision.json').read_bytes()
    for n,h in json.loads(raw).items():assert sha(P(n).read_bytes())==h
    msg('LOCK',sha(raw))
    engine(int(sys.argv[1]),send)
