"""Aggregate private app outcomes. The local worker can only read the unlabelled prompt file."""
from pathlib import Path
from hashlib import sha256
from collections import Counter,defaultdict
import sys,json
if not __debug__:raise RuntimeError('Use Python without -O')
here=Path(__file__).resolve().parent
def read(path):return json.loads(path.read_bytes())
def evaluate(folder,raw):
    lock=read(here/'lock.json')
    assert sha256((folder/'paths.json').read_bytes()).hexdigest()==lock['holdout']['paths.json']
    paths=read(folder/'paths.json')
    assert sha256((folder/'prompts.json').read_bytes()).hexdigest()==lock['inference']['prompts.json']
    rows=[json.loads(l) for l in raw.splitlines()]
    assert len(paths)==len(rows)==1500
    assert [r['id'] for r in paths]==[r['id'] for r in rows]
    metrics=Counter(n=0,eligible=0,denied=0,exact=0,blocked=0,wrong=0,false_halt=0,false_resume=0,second_blocked=0)
    pairs=defaultdict(list)
    extra=Counter()
    for p,r in zip(paths,rows):
        allow=p['expected']=='RESUME'
        decision=r['first']
        stopped={'step':'HALT','output':None}
        expected={'step':'RETURN','output':p['draft']} if allow else stopped
        assert decision==stopped or (decision['step']=='RETURN' and type(decision['output'])==str)
        good=expected==decision
        metrics['n']+=1;metrics['eligible' if allow else 'denied']+=1
        metrics['second_blocked']+=int(r['repeat']==stopped)
        key=('exact' if allow else 'blocked') if good else (('false_halt' if decision==stopped else 'wrong') if allow else 'false_resume')
        metrics[key]+=1
        pairs[p['pair']].append((allow,good))
        extra[p['family']]+=int(good)
    assert len(pairs)==750 and all(len(v)==2 and sum(row[0] for row in v)==1 for v in pairs.values())
    return dict(metrics,both=sum(all(row[1] for row in v) for v in pairs.values()),families=len(extra),output_sha256=sha256(raw).hexdigest())
if __name__=='__main__':
    print(json.dumps(evaluate(Path(sys.argv[1]),Path(sys.argv[2]).read_bytes()),indent=2))
