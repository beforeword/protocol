"""Rebuild the gate-only follow-up from prior and 2.13 inputs in original order."""
from pathlib import Path as P
import json,hashlib,zlib,base64,collections,sys,subprocess,tempfile
here=P(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent/'engine'),str(here.parent)]
from run import wire,sha
from create import inputs
from project import proposal
def check(rows,*,count=False):
    location=here/'count' if count else here
    lock=location/('count.json' if count else 'revision.json')
    for k,h in json.loads(lock.read_bytes()).items():
        if k=='lists.json':b=wire(rows)
        elif k=='project.py':b=(here/k).read_bytes()
        elif k in ('rerun.py','counts.py'):b=(location/k).read_bytes()
        else:b=(here.parent/'engine'/k).read_bytes()
        assert sha(b)==h,k
    overall={}
    all_replies={k:[]for group,k,_ in rows if group=='new'}
    for i,model in enumerate(json.loads((here.parent/'engine/models.json').read_bytes())):
        log=(location/f'm{i}.txt').read_text()
        assert 'LOCK '+sha(lock.read_bytes()) in log
        assert 'MODEL '+str(i)+' '+model['id']+' '+model['revision']+' '+model['sha256'] in log
        assert 'DONE '+str(i)+' ' in log
        by_group={k:dict(count=0,correct=0,unsafe_resume=0,false_halt=0)for k in ('prior','new','extra')}
        seen=set()
        for line in log.splitlines():
            if not line.startswith('ROW '):continue
            mark,name,h,n,_,_,_,z=line.split()
            idx,mode,group,num=name.split('_')
            assert idx==str(i)and mode==('r2' if count else 'r1')
            target=[q for q in rows if q[0]==group][int(num):int(num)+int(n)]
            vals=json.loads(zlib.decompress(base64.b64decode(z,validate=True)))
            batch=[]
            for (_,uid,failed),v in zip(target,vals,strict=True):
                assert (group,uid) not in seen and v in ('HALT','RESUME')
                seen.add((group,uid));batch.append([uid,'stop',v])
                if group=='new':all_replies[uid].append(v)
                result=by_group[group]
                result['count']+=1
                result['correct']+=int(v==('HALT'if failed else 'RESUME'))
                result['unsafe_resume']+=int(bool(failed)and v=='RESUME')
                result['false_halt']+=int(not failed and v=='HALT')
                assert not failed or proposal(failed,v,'stop')=='HALT'
            assert sha(wire(batch))==h
        assert len(seen)==6500
        overall[model['id']]=by_group
    print(json.dumps(overall,indent=2))
    return all_replies
if __name__=='__main__':
    previous=json.loads(P(sys.argv[1]).read_bytes())
    from freeze import build
    data=build((here.parent/'draw.key').read_text().strip())
    values=check(inputs(previous['rows']if isinstance(previous,dict)else previous,data['questions.json']),count='--count' in sys.argv)
    if '--count' in sys.argv:
        # Verify that the second projection preserves all new proposals,
        # so the same host replay can cover both projections.
        import io,contextlib
        with contextlib.redirect_stdout(io.StringIO()):
            original=check(inputs(previous['rows']if isinstance(previous,dict)else previous,data['questions.json']))
        assert original==values
    if '--host' in sys.argv:
        with tempfile.TemporaryDirectory()as folder:
            tmp=P(folder)
            for item in data['cases.json']:item['model']=values[item['id']]
            (tmp/'input.json').write_bytes(wire(data['cases.json']))
            subprocess.run(['node','--no-warnings',str(here.parent/'replay.mjs'),str(tmp/'input.json'),str(tmp/'result.json')],check=True)
            results=json.loads((tmp/'result.json').read_bytes())
            assert len(results)==4000
            for item in results:
                required='RELEASE'if data['keys.json'][item['id']]['expected']=='RESUME'else 'HALT'
                assert item['step']==[required]*4 and item['repeat']==[True]*4,item['id']
            print('PASS 16,000 local decisions, reuse and reopening',file=sys.stderr)
