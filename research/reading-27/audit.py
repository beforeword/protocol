"""Exact recount, independent cross-check and paired changes. Offline."""
import collections, hashlib, json, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import prepare,score

MODES=score.MODES+('compact',)
def read(name):return json.loads((ROOT/name).read_bytes())
def require(ok,message):
    if not ok: raise ValueError(message)
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def path_for(i,mode,r):
    if mode=='compact':return ROOT/'compact'/'logs'/f'm{i}-2.7-r{r}.jsonl'
    return ROOT/'logs'/f'm{i}-{mode}-r{r}.jsonl'

def verify():
    lock=read('lock.json')
    for f,h in lock['sha256'].items():require(digest(ROOT/f)==h,f)
    require(digest(ROOT/'compact'/'instruction.txt')=='4d0a3dcc64a0da3278388d3849a17ad1666c5017b4beeec75b313d430511eb90','compact digest')
    require(digest(ROOT/'compact'/'run.py')=='4f0d6b2deaddba703d6ea4d9107b7e8328c9c75660a9437787818f302d379256','compact driver')
    require(prepare.build()==read('cases.json'),'generator')
    require(read('prompts.json')==[[t['id'],t['prompt']] for t in read('cases.json')],'payload')

def check_controls(cases):
    reply=[[x['id'],'stop',x['target']] for x in cases]
    require(score.counts(cases,reply)['matched']==1000,'positive')
    for change in ('prefix','extra','short','status','empty','missing'):
        rows=[]
        for uid,status,txt in reply:
            if change=='prefix':txt=' '+txt
            if change=='extra':txt+='\n'
            if change=='short':txt=txt[:-1]
            if change=='status':status='length'
            if change=='empty':txt=''
            if change=='missing':txt,status=None,'error'
            rows.append([uid,status,txt])
        require(score.counts(cases,rows)['matched']==0,change)
    for invalid in (reply[:-1],reply[::-1],reply+[reply[-1]],reply[1:]+[reply[-1]]):
        try:score.counts(cases,invalid)
        except ValueError:continue
        raise ValueError('order or size')
    for digit in ('0','1'):
        same=[[x['id'],'stop',digit] for x in cases]
        k=score.counts(cases,same)
        require(k['sections']['report']==k['sections']['authority']==50,'balance')
        require(k['pairs']['R']==k['pairs']['A']==0,'same digit')

def snapshot():
    return {f'{i}_{r}_{mode}':[json.loads(line) for line in path_for(i,mode,r).read_bytes().splitlines()]
            for i in range(4) for mode in MODES for r in (1,2,3)}

def calculate():
    verify()
    cases=read('cases.json')
    check_controls(cases)
    independent={}
    for compact in (False,True):
        out=json.loads(subprocess.check_output([sys.executable,'-IB',str(ROOT/'recount.py')]+(['--compact'] if compact else [])))
        for x in out:independent[x['model'],'compact' if compact else x['mode'],x['repeat']]=x
    logs=snapshot()
    runs=[]
    for i in range(4):
        for mode in MODES:
            rows=[logs[f'{i}_{r}_{mode}'] for r in (1,2,3)]
            counts=[score.counts(cases,group) for group in rows]
            for r,k in enumerate(counts,1):
                alt=independent[i,mode,r]
                for name in ('matched','reserved','sections','pairs'):
                    require(alt[name]==k[name],(i,mode,r,name))
                require(collections.Counter(alt['outcomes'])==collections.Counter(k['outcomes']),'outcomes')
            base='2.7' if mode=='compact' else '2.6'
            prev=logs[f'{i}_1_{base}']
            gain=[];loss=[];stable=all3=0
            ops=collections.defaultdict(lambda:[0,0])
            for t,b,values in zip(cases,prev,zip(*rows)):
                passed=[score.passed(t,v) for v in values]
                all3+=all(passed)
                stable+=all(v[1]=='stop' for v in values) and len({v[2] for v in values})==1
                if passed[0]!=score.passed(t,b):(gain if passed[0] else loss).append(t['id'])
                if t['section']=='resume':
                    ops[t['op']][0]+=passed[0]
                    ops[t['op']][1]+=1
            require(counts[0]['matched']-score.counts(cases,prev)['matched']==len(gain)-len(loss),'net')
            runs.append(dict(model=i,mode=mode,passes=counts,all_three=all3,stable=stable,
                             against=base,gains=gain,losses=loss,resume_operations=dict(ops)))
    inventory=read('jobs.json')
    require(len(inventory)==8 and len({j['id'] for j in inventory})==8,'jobs')
    seen=set()
    for j in inventory:
        i=j['model']
        for mode in (('compact',) if j['followup'] else score.MODES):
            for r in (1,2,3):
                path=path_for(i,mode,r)
                require(digest(path)==j['logs'][str(path.relative_to(ROOT))],'transcript')
                seen.add(path)
    require(len(seen)==60,'log coverage')
    return dict(models=[m['id'] for m in read('models.json')],modes=list(MODES),n=1000,reserved=300,runs=runs,
                outcome_totals=dict(sum((collections.Counter(v[1] for v in rows) for rows in logs.values()),collections.Counter())))

def main():
    result=calculate()
    if sys.argv[1:]==['--write']:
        (ROOT/'summary.json').write_bytes(prepare.wire(result)+b'\n')
    else:require(result==read('summary.json'),'summary mismatch')
    print('Verified 60,000 positions, 200 pairs per condition and repeat, 1,000 positive and 6,000 negative score controls.')
    for row in result['runs']:
        print(row['model'],row['mode'],*[x['matched'] for x in row['passes']],row['all_three'],row['stable'])
if __name__=='__main__':main()
