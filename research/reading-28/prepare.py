import json,sys,hashlib,unicodedata
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import tasks,forms,sessions
def norm(v):return ' '.join(unicodedata.normalize('NFKC',v).casefold().split())
def wire(d):return json.dumps(d,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()
def build():
    f=forms.build()
    new=f[:500]+tasks.build()+f[500:]
    for n,x in enumerate(new,1):x['id']=f'Q{n:04}'
    assert len(new)==len(set(norm(x['prompt'])for x in new))==1000
    for i,key in enumerate('mind world science identity evidence report authority halt resume self'.split()):
        block=new[100*i:100*i+100]
        assert all(t['section']==key for t in block),key
        assert Counter(t['split'] for t in block)==dict(open=70,reserved=30)
        assert not set(t['family']for t in block if t['split']=='open')&set(t['family']for t in block if t['split']=='reserved')
    assert Counter(Counter(t['pair']for t in new if 'pair'in t).values())=={2:200}
    return new
def save(n,obj):
    path=ROOT/n
    data=wire(obj)
    if path.exists():assert path.read_bytes()==data,n
    else:path.write_bytes(data)
if __name__=='__main__':
    a=build()
    s=sessions.build()
    past=json.loads((ROOT.parent/'reading-27/cases.json').read_bytes())
    assert not set(norm(x['prompt'])for x in a)&set(norm(x['prompt'])for x in past)
    assert not set(t['source'] for t in s)&set(t['source'] for t in a+past if 'source'in t)
    save('cases.json',a);save('scenarios.json',s)
    save('prompts.json',dict(new=[[x['id'],x['prompt']]for x in a],previous=[[x['id'],x['prompt']]for x in past],sessions=sessions.payload(s)))
    print('1000 unique tasks, 250 sources and 1000 paths')
