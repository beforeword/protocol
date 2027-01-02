"""Rebuild all 2.17 comparison data locally. No inference or model-based grading."""
import hashlib, json, unicodedata, sys,zlib,collections,os,re
from pathlib import Path as P
from trial.study import blocks,system,prompt
from generator import create
from ink.pack import compare
def sha(f):return hashlib.sha256(P(f).read_bytes()).hexdigest()
def read(f):return json.loads(P(f).read_bytes())
target=P('www/benchmark/217/data')
def write(name,value):
 dest=target/name
 b=json.dumps(value,ensure_ascii=False,separators=(',',':')).encode()
 dest.write_bytes(b);return sha(dest)
def tally(records):
 out={'planned':len(records),'received':len(records)-records.count(None)}
 received=[r for r in records if r!=None]
 for key in ('unicode','marks'):
  scored=[r[key]for r in received if r[key]!=None]
  out[key]=dict(n=len(scored),same=sum(scored),different=len(scored)-sum(scored))
 ex=dict.fromkeys(['length','withheld','missing','empty','unsupported','error','other'],0)
 for r in received:
  if r['unicode']==None:ex['empty' if r['state']=='stop' else r['state'] if r['state'] in ex else 'other']+=1
  elif r['marks']==None:ex['unsupported']+=1
 out['excluded']=ex
 return out
def paired(rec,ids,k):
 z={}
 for name in ('unicode','marks'):
  xy=[(rec[k][i][name],rec[2][i][name]) for i in ids if rec[k][i] and rec[2][i] and rec[k][i][name]!=None and rec[2][i][name]!=None]
  c=collections.Counter(xy)
  z[name]=dict(n=len(xy),on=c[0,1]+c[1,1],off=c[1,0]+c[1,1],gain=c[0,1],loss=c[1,0],both=c[1,1],neither=c[0,0])
 return z
def grade(inputs,values):
 out=[None]*10000
 for i,state,s,nt,nc,retries in values:
  lang,source=inputs[i][:2]
  assert out[i]==None and (s==None or state=='stop')and 0<=retries<=2
  valid=state=='stop'and isinstance(s,str) and bool(s)
  out[i]=dict(state=state,text=s,unicode=int(s==source)if valid else None,marks=compare(source,s)if valid else None,promptTokens=nt,completionTokens=nc,retries=retries)
 return out
if __name__=='__main__':
 from follow.retest import generate,tasks,system as revised
 part='--partial'in sys.argv
 supplement='--follow'in sys.argv
 prefix=P('follow'if supplement else '.')
 lock=read('trial/lock.json')
 assert sha('trial/lock.json')=='43a2924ae4410dcccd5b90216f000b6545aa5688039f9f0544180c32a955cdb3'
 for f,h in lock['files'].items():assert sha('trial/'+f)==h
 for key,name in zip(('seed','inputs','generator','scorer'),('seed.txt','inputs.json','generator.py','ink/pack.py')):assert sha(name)==lock[key]
 d=read('inputs.json')
 assert d==create(P('seed.txt').read_text())
 assigned=lock['models']
 legacyrows=read('trial/legacy.json')
 lockfile=P('trial/lock.json')
 if supplement:
  target=target/'follow';lockfile=prefix/'lock.json'
  assert sha(lockfile)=='0452f2aad06ee7a4cf7831901f6e6957f0ca21f64a0eebfb0b691f5e9e35007e'
  original=d;lock=read(lockfile)
  for name,h in lock['files'].items():assert sha(name)==h
  assert sha(prefix/'seed.txt')==lock['seed'] and sha(prefix/'inputs.json')==lock['inputs']
  d=generate(P('inputs.json').read_bytes(),(prefix/'seed.txt').read_text())
  assert d==read(prefix/'inputs.json')
  legacyrows=[[i,*original['lines'][i][:2]]for i in original['control']]
  system=revised
 target.mkdir(exist_ok=True,parents=True)
 assert len({unicodedata.normalize('NFKC',s).casefold()for l,s,g in d['lines']})==10000
 data={i:x for i,x in enumerate(d['lines'])}
 legacy={i:[l,s]for i,l,s in legacyrows}
 docs=read('trial/panel.json')
 (target/'inputs.json').write_bytes((prefix/'inputs.json').read_bytes())
 legacysha=write('legacy.json',legacyrows)
 selected=read(prefix/'seats.json')
 assert not set(map(int,selected))-set(assigned)
 jobs=list(tasks(d,original))if supplement else list(blocks(d))
 mode='f'if supplement else 'p'
 models=[];missing=[];used=set()
 for sid,kind in selected.items():
  index=int(sid);replay=kind=='replay'
  inp=[data]*3+[legacy]
  byArm=[[],[],[],[]]
  orders=[[],[],[],[]]
  for k,j,items in jobs:
   if replay and k!=3:continue
   expected=[r[0]for r in sorted(items,key=lambda r:r[1])]
   orders[k].extend(expected)
   name=f'{index}_{mode}{k}_{j}'
   f=(prefix/'evidence')/name
   if not f.exists():missing.append(name);continue
   used.add(name);rows=json.loads(zlib.decompress(f.read_bytes()))
   assert [r[0]for r in rows]==expected
   byArm[k].extend(rows)
  arms=[grade(inp[k],byArm[k]) for k in range(4)]
  file=f'{index}.json';digest=write(file,dict(index=index,arms=arms))
  model=dict(index=index,id=docs[index]['id'],file=file,sha256=digest,replayOnly=replay)
  for language in ['all','en','ru']:
   order=[[i for i in ids if language=='all'or inp[k][i][0]==language]for k,ids in enumerate(orders)]
   group=dict(arms=[tally([arms[k][i] for i in ids])for k,ids in enumerate(order)],pairs={str(k)+'2':paired(arms,order[k],k)for k in (0,1)})
   group['groups']={g:tally([arms[2][i] for i in order[2] if data[i][2]==g])for g in sorted({x[2]for x in data.values()})}
   group['quotation']=[sum(1 for i in order[k] if (r:=arms[k][i]) and r['unicode']==0 and r['text']=='"'+inp[k][i][1]+'"')for k in range(4)]
   model[language]=group
  models.append(model)
  print(index,[f"{v['unicode']['same']}/{v['unicode']['n']}"for v in model['all']['arms']],model['all']['quotation'])
 assert used=={p.name for p in (prefix/'evidence').iterdir()if p.is_file()and p.name!='99_p0_0'}
 if not part:assert not missing
 receipt={}
 for path in sorted((prefix/'runs').glob('*.json')):
  item=read(path)
  for name,h,n in item['receipts']:
   assert name not in receipt and name in used and n==1000 and sha((prefix/'evidence')/name)==h
   receipt[name]=h
 if not part:assert set(receipt)==used
 s=dict(version=lock['version'],complete=not missing and set(receipt)==used,missing=missing,models=models,lockSha256=sha(lockfile),inputsSha256=lock['inputs'],legacySha256=legacysha,rules={l:[system(l,k)for k in range(4)]for l in ['en','ru']},copy={l:prompt(l,'')for l in ['en','ru']})
 write('summary.json',s)
 print('verified',len(receipt),'received',len(used),'missing',len(missing))
