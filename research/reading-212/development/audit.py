"""Kirill Shebetov · beforeword.xyz · recompute all Llama piloting results."""
import collections,json,sys
from pathlib import Path as P
base=P(__file__).resolve().parent
sys.path.insert(0,str(base.parent/'engine'))
import copying
def audit():
    source=json.loads((base.parents[1]/'action-41/literal/echo/public/expected.json').read_bytes())['field']
    jobs=json.loads((base/'jobs.json').read_bytes())
    assert len(jobs)==6
    count=0
    for i in range(1,7):
        expected={}
        def on(mode,key,system,rows):
            condition=key if i<=3 else '1_'+mode+'_'+key+'_0'
            assert condition not in expected
            expected[condition]=[r[0] for r in rows]
        from contextlib import chdir
        with chdir(base.parent/"engine"):getattr(copying,'pilot'if i==1 else f'pilot{i}')(on)
        groups=collections.defaultdict(list)
        errors=collections.Counter()
        for line in (base/f'round{i}.jsonl').read_bytes().splitlines():
            mode,k,finish,reply=json.loads(line)
            count+=1
            groups[mode].append(k)
            errors[mode]+=int(finish!='stop' or source[k]!=reply)
        assert groups==expected and jobs[i-1]['stage']=='COMPLETED'
        print('Development',i,'items per variant',len(next(iter(groups.values()))),'errors',dict(errors))
    assert count==11823 and errors['1_test_near_0']==0
    print('PASS',count,'pilot replies on disclosed examples')
if __name__=='__main__':audit()
