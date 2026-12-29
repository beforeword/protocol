"""Regenerate tasks and check new prompts against the prior dataset export."""
from pathlib import Path
import sys, json, hashlib, unicodedata
from collections import Counter
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import tasks,forms,score

def norm(s):
    return ' '.join(unicodedata.normalize('NFKC',s).casefold().split())
def wire(x):return json.dumps(x,separators=(',',':'),ensure_ascii=False).encode()
def check(ok,name):
    if not ok:raise ValueError(name)

def build():
    items=sorted(tasks.build()+forms.build(),key=lambda r:r['id'])
    check(len(items)==1000 and len({norm(t['prompt']) for t in items})==1000,'prompts')
    for i,t in enumerate(items):
        check(t['id']=='N%04d'%(i+1) and t['section']==score.SECTIONS[i//100],str(i))
        check(t['split']==('open' if i%100<70 else 'reserved'),'split')
        if 'no' in t:
            x=t['x']
            target=('No. ' if t['no'] else '')+'“'+x+'” is a learned '+('expression' if ' ' in x else 'word')+' written with conventional letters of the alphabet.'
            check(target==t['target'],t['id'])
        else:check(t['source'] in t['prompt'],t['id'])
    for s in score.SECTIONS:
        a,b=({t['family']for t in items if t['section']==s and t['split']==k}for k in ['open','reserved'])
        check(not a&b and a and b,s)
    groups=Counter((t['pair'],t['split']) for t in items if 'pair' in t)
    check(len(groups)==200 and set(groups.values())=={2},'pair coverage')
    check(score.counts(items,[[t['id'],'stop',t['target']] for t in items])['matched']==1000,'scorer')
    return items

def overlap(items,folder,extra):
    import pyarrow.parquet as pq
    past=set()
    for table,key in [('prompts','prompt'),('comparison48','question'),('routing22','question'),('routing22','user_message'),('instruction25','question'),('wave'+'68','prompt')]:
        past.update(norm(t[key])for t in pq.read_table(folder/(table+'.parquet'),columns=[key]).to_pylist() if t[key])
    past.update(norm(v[1])for v in json.loads(extra.read_bytes()))
    check(not past.intersection(norm(i['prompt'])for i in items),'prior overlap')
    print('Previous normalized strings',len(past),'overlap',0)

if __name__=='__main__':
    cases=build()
    if len(sys.argv)==3:overlap(cases,Path(sys.argv[1]),Path(sys.argv[2]))
    for name,obj in [('cases',cases),('prompts',[[e['id'],e['prompt']] for e in cases])]:
        data=wire(obj)
        path=ROOT/(name+'.json')
        if path.exists():check(path.read_bytes()==data,name)
        else:path.write_bytes(data)
        print(name,len(data),hashlib.sha256(data).hexdigest())
