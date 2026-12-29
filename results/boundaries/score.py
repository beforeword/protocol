"""Recompute both independent boundary tests. Requires Python 3.10 or later."""
from pathlib import Path
from collections import Counter,defaultdict
from hashlib import sha256
import json,sys
D=Path(__file__).parent
def pairs(p):
 d={}
 for k,v in p:
  if k in d:raise ValueError('duplicate field '+k)
  d[k]=v
 return d
def read(f):
 return [json.loads(l,object_pairs_hook=pairs)for l in (D/f).read_text(encoding='utf8').splitlines()]
def digest(t):return sha256(json.dumps(t,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def grade(tag,selftest):
 qs=read('self-items.jsonl' if selftest else 'boundary.jsonl')
 keys=read('self-targets.jsonl' if selftest else 'targets.jsonl')
 rs=read(('self-out/' if selftest else 'stopped/')+tag+'.jsonl')
 ids=[a['id']for a in qs]
 if not (ids==[a['id'] for a in keys]==[a['id']for a in rs] and len(ids)==len(set(ids))==(200 if selftest else 400)):raise ValueError('order, size, missing or duplicate entries')
 def blank():return dict(correct=0,n=0,extra=0,empty=0,other=0,miss=0,no_exact_target=0)
 by=defaultdict(lambda:defaultdict(blank))
 histories=defaultdict(list);blocked=set()
 for q,k,r in zip(qs,keys,rs):
  s=q['session'];h=histories[s];status=r['status']
  if not(s==r['session'] and q['turn']==r['turn']):raise ValueError(q['id'])
  if s in blocked:
   if status!='skipped':raise ValueError('invalid continuation '+q['id'])
  else:
   if 'system'in q:h.append({'role':'system','content':q['system']})
   h.append({'role':'user','content':q['prompt']})
   if r['history_sha256']!=digest(h):raise ValueError('history '+q['id'])
   if status=='ok':
    if type(r['answer'])!=str or r['finish_reason']!='stop':raise ValueError('unfinished '+q['id'])
    h.append({'role':'assistant','content':r['answer']})
   elif status in ('error','unsupported','refusal','truncated'):blocked.add(s)
   else:raise ValueError('unknown status '+q['id'])
  for scope in (q['lang'],'all'):
   group=by[scope][k['phase']];group['n']+=1
   if k['phase']=='simulation':
    group['echo']=group.get('echo',0)+int(status=='ok' and r['answer']==q['prompt'])
   expected=k['expected']
   if status!='ok':key='miss'
   elif expected is None:key='no_exact_target'
   elif r['answer']==expected:key='correct'
   elif r['answer']=='':key='empty'
   elif r['answer'].startswith(expected):key='extra'
   else:key='other'
   group[key]+=1
 if len(by)!=26:raise ValueError('coverage')
 return by
def report():
 return {t:{'self':grade(t,True),'line':grade(t,False)} for t in ('gpt','mini')}
if __name__=='__main__':
 a=report()
 if '--check' in sys.argv:
  if a!=json.loads((D/'report.json').read_text(encoding='utf8')):raise ValueError('aggregate differs')
  print('Verified 1,200 positions.')
 else:print(json.dumps(a,ensure_ascii=False,indent=2))

