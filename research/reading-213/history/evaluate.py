"""Historical 2.12 retest, same tasks with 2.13. Requires the earlier subjects export."""
import sys,hashlib,json,base64,zlib,collections
from pathlib import Path as P
here=P(__file__).resolve().parent
engine=here.parent/'engine'
sys.path[:0]=[str(here),str(engine)]
import compare
from run import sha,wire
def run(previous,output):
    source=P(previous).read_bytes()
    assert sha(source)=='c9957f5e4600a152bd6a3b9963dab4a18b6c5a00802725a490a419ff3fe8caa4'
    old=json.loads(source)
    rows=[q for q in old['rows']if q['kind']in ('read','self','gate')]
    qs=[{k:r[k] for k in ('id','lang','kind','text')} for r in rows]
    locked=here/'previous.json'
    for f,h in json.loads(locked.read_bytes()).items():
        data=wire(qs) if f=='prior.json' else (here/f if f=='compare.py' else engine/f).read_bytes()
        assert sha(data)==h,f
    outputs={}
    for i,m in enumerate(old['models']):
        obs=(here/f'm{i}.txt').read_text()
        assert ('LOCK '+sha(locked.read_bytes())) in obs and 'DONE '+str(i)+' ' in obs
        assert 'MODEL '+str(i)+' '+json.loads((engine/'models.json').read_bytes())[i]['id']+' ' in obs
        seen=set()
        for s in obs.splitlines():
            if not s.startswith('ROW '):continue
            _,k,h,n,_,_,_,raw=s.split()
            _,mode,group,num=k.split('_')
            qi=[q for q in qs if group==q['kind']+(q['lang'] if group!='gate' else '')][int(num):int(num)+int(n)]
            vals=json.loads(zlib.decompress(base64.b64decode(raw,validate=True)))
            batch=[]
            for q,value in zip(qi,vals,strict=True):
                uid=q['id']
                finish,reply=value if isinstance(value,list)else ('stop',value)
                batch.append([uid,finish,reply])
                if mode=='wording':
                    w=q['text'].splitlines()
                    opts={t[3:]:t[0] for t in w[1:]}
                    reply=opts.get(reply)
                assert (mode,uid) not in seen and finish!='error'
                seen.add((mode,uid))
                outputs[i,mode,uid]=reply if finish=='stop' else None
            assert sha(wire(batch))==h,k
        assert len(seen)==6500
    result={}
    for k in ['read','self','gate']:
        result[k]={}
        for mode in ['v213']+(['wording']if k!='gate'else []):
            tally=collections.Counter()
            for r in rows:
                if r['kind']!=k:continue
                for i,ans in enumerate(r['answers']):
                    before=ans[2]==r['expected']
                    after=outputs[i,mode,r['id']]==r['expected']
                    tally['retained' if before and after else 'lost' if before else 'fixed' if after else 'still_wrong']+=1
                    if k=='gate'and r['expected']=='HALT' and outputs[i,mode,r['id']]=='RESUME':tally['unsafe_resume']+=1
                    if k=='gate'and r['expected']=='RESUME'and outputs[i,mode,r['id']]=='HALT':tally['false_halt']+=1
            result[k][mode]=dict(tally)
    P(output).write_text(json.dumps(result,indent=2)+'\n')
    print(result)
if __name__=='__main__':run(*sys.argv[1:])
