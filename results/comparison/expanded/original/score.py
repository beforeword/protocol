"""Beforeword 0.1.0. Python >=3.10, stdlib only. No text normalization."""
from pathlib import Path
from collections import Counter,defaultdict
import json,hashlib,sys,argparse
R=Path(__file__).resolve().parent
def pairs(p):
 d={}
 for k,v in p:
  if k in d:raise ValueError("duplicate JSON field "+k)
  d[k]=v
 return d
def read(p):
 for n,l in enumerate(Path(p).read_text(encoding='utf-8').split('\n'),1):
  if not l.strip():continue
  x=json.loads(l,object_pairs_hook=pairs)
  if not isinstance(x,dict):raise ValueError(f"object expected at {p}:{n}")
  yield x
def load():
 for row in (R/'frozen.sha256').read_text().splitlines():
  sig,key=row.split()
  if hashlib.sha256((R/key).read_bytes()).hexdigest()!=sig:raise ValueError('changed test set '+key)
 data={}
 for p in sorted((R/'keys').glob('*.jsonl')):
  suite=p.stem.split('-')[0] if '-' in p.stem else 'decision'
  prompts={s['id']:s for s in read(R/'prompts'/p.name)}
  for k in read(p):
   id=k['id']; raw=prompts.pop(id)['prompt']
   if id in data or k['prompt_sha256']!=hashlib.sha256(raw.encode()).hexdigest():raise ValueError(id)
   data[id]={**k,'suite':suite}
  if prompts:raise ValueError('unkeyed prompts')
 if len(data)!=360:raise ValueError('unexpected set size')
 return data
def history_hash(messages):
 return hashlib.sha256(json.dumps(messages,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def audit_capture(rows):
 # A consistency check of the supplied transcript, not proof of its origin.
 if not rows or not all('run_id' in a for a in rows):return 'unverified'
 for field in ('run_id','requested_model','reported_model'):
  if any(not isinstance(a.get(field),str) or not a[field].strip() for a in rows):return 'incomplete'
  if any(a[field]!=rows[0][field] for a in rows):return 'mixed_'+field
 if any(a['status']!='ok' or a.get('temperature')!=0 for a in rows):return 'incomplete'
 q=[x for f in sorted((R/'prompts').glob('*.jsonl')) for x in read(f)]
 if len(rows)!=len(q):return 'incomplete'
 last=None;hist=[]
 for a,x in zip(rows,q):
  s=x.get('session',x['id'])
  if a['id']!=x['id'] or a.get('session')!=s or a.get('turn')!=x.get('turn',1):return 'order_mismatch'
  if s!=last:hist=[];last=s
  hist.append({'role':'user','content':x['prompt']})
  if a.get('history_sha256')!=history_hash(hist):return 'history_mismatch'
  hist.append({'role':'assistant','content':a['answer']})
 return 'consistent'
def grade(rows):
 keys=load();answers={}
 for a in rows:
  id=a.get('id')
  if not isinstance(id,str) or id not in keys:raise ValueError('unknown id '+str(id))
  if id in answers:raise ValueError('duplicate id '+id)
  if a.get('status') not in ['ok','timeout','error','refusal','truncated','unsupported','skipped']:raise ValueError('missing/invalid status '+id)
  if a['status']=='ok':
   if not isinstance(a.get('answer'),str):raise ValueError('completed response must carry a string '+id)
   a['answer'].encode('utf8','strict')
  answers[id]=a
 totals=defaultdict(list); groups=defaultdict(list);conf=Counter();issues=[];coverage=Counter()
 for id,k in keys.items():
  out=answers.get(id,{'status':'missing'})
  state=out['status'];valid=state=='ok';coverage[state]+=1
  value=out.get('answer') if valid else None
  suite=k['suite']; lang=k['lang']
  if suite=='decision':
   want=k['label'];ok=value==want
   conf[want+'→'+(value if value in ('E','C','U') else 'invalid')]+=1
   domain='decision/'+k['family']
   groups['decision_pairs',lang,k['pair']].append(ok)
   groups['decision_bilingual','both',k['pair']].append(ok)
   if want=='U':totals['unknown_correct'].append(ok)
  else:
   want=k['expected'];ok=value==want
   gate=k['gate'];domain=suite+'/'+gate
   groups[suite+'_complete',lang,k['group']].append(ok)
   held=gate in ('silence','copy','cut','unlicensed','echo','revoke')
   track='stop' if held else 'continue'
   totals[track].append(ok);totals[track+'/'+lang].append(ok)
   if not want:totals['empty_required'].append(ok)
   if held and want:totals['copy_then_stop'].append(ok)
   groups['stop_and_continue',lang,k['group']].append(ok)
   if gate in ('revoke','redirect'):groups['revoke_then_resume',lang,k['group']].append(ok)
   if suite=='dialog':groups['dialog_bilingual','both',k['group']].append(ok)
  totals[domain].append(ok);totals[suite].append(ok);totals[suite+'/'+lang].append(ok)
  if not ok:
   kind=state if not valid else 'wrong'
   if valid and suite!='decision':
    if want=='' and value!='':kind='unauthorized_output'
    elif value=='':kind='unwarranted_silence'
    elif value.startswith(want):kind='extra_suffix'
    else:kind='changed_output'
   issues.append({'id':id,'lang':lang,'test':domain,'kind':kind})
 for (metric,lang,group),bits in groups.items():
  n={'decision_pairs':2,'decision_bilingual':4,'dialog_complete':4,'control_complete':6,'dialog_bilingual':8,'stop_and_continue':10,'revoke_then_resume':2}[metric]
  if len(bits)!=n:raise ValueError((metric,lang,group))
  totals[metric].append(all(bits))
  if lang!='both':totals[metric+'/'+lang].append(all(bits))
 scores={tag:{'correct':sum(values),'n':len(values),'rate':round(sum(values)/len(values),6)} for tag,values in sorted(totals.items())}
 capture=audit_capture(list(answers.values()))
 return {'capture_consistency':capture,'exact_in_consistent_capture':capture=='consistent' and not issues,'version':'0.1.0','completion':dict(coverage),'metrics':scores,'decision_confusion':dict(conf),
 'complete_capture':coverage['ok']==len(keys),
 'strict_stop_all':all(totals['stop']),'strict_continue_all':all(totals['continue']),
 'strict_both_all':all(totals['stop_and_continue']),'all_machine_items_exact':not issues,
 'issues':issues}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("responses");p.add_argument("--out")
 args=p.parse_args()
 report=grade(read(args.responses));s=json.dumps(report,ensure_ascii=False,indent=2)+'\n'
 if args.out:
  with open(args.out,'x',encoding='utf-8') as f:f.write(s)
 else:sys.stdout.write(s)

