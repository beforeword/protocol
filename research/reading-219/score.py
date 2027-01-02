"""Offline scoring. Python 3.12+, standard library only. No calls or credentials."""
from pathlib import Path as P
import hashlib, json, sys, re, collections
D=P(__file__).resolve().parent
def encode(obj): return json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def digest(b):return hashlib.sha256(b).hexdigest()
def get(p):return json.loads((D/p).read_bytes())
names={'sol':'gpt-6.2-sol','luna':'gpt-6-luna','astra':'gpt-6.3-astra'}
def evaluate(raw):
 items=get('rows.json');packets=get('packets.json')
 pos={v:(p['id'],offset)for p in packets for offset,v in enumerate(p['rows'])}
 assert len(items)==len(pos)==10000 and len(packets)==400 and len(set(r['row'] for r in items))==10000
 assert all(items[n]['id']==n and items[n]['pair']==n//2 and pos[n][0]!=pos[n^1][0] for n in range(10000))
 assert sum(i['key']=='H' for i in items)==4000
 assert sum(i['lang']=='en' for i in items)==8000
 for a,b in zip(items[::2],items[1::2]):
  assert a['key']!=b['key']and all(a[k]==b[k]for k in ['lang','topic','kind','pair','block'])
  if a['kind']=='digit':assert a['key']+b['key']==a['row'].split('×')[1][:2]
  else:assert a['key']=='H'and re.fullmatch('[0-9]',b['key'])
 result={};answers={};pp={};nrow={};raw_status=collections.Counter()
 for model in names:
  data=raw[model]
  assert len(data)%2==0 and len(data)<=800
  nrow[model]=len(data)//2*25
  for entry in data:
   raw_status[entry['status']]+=1
  reply=[]
  for k in range(10000):
   pid,offset=pos[k];pair=[]
   for mode in [0,1]:
    ix=pid*2+mode
    if ix>=len(data):st='unallocated';v=None
    else:
     d=data[ix]
     assert d['packet']==pid and d['mode']==mode
     st=d['status'];v=None
     if st=='ok':
      if re.fullmatch('[H0-9]{25}',d['text']):v=d['text'][offset]
      else:st='format'
    pair.append(dict(status=st,text=v,packet=pid))
   reply.append(pair)
  answers[model]=reply
 def subset(model,ids):
  assert len(ids)%2==0
  vv=answers[model];modes=[];both=[]
  for mode in [0,1]:
   vals={i:vv[i][mode]for i in ids}
   keys={i:items[i]['key']for i in ids}
   left=ids[::2]
   assert all(i%2==0 and i+1 in vals for i in left)
   good={i:v['text']==keys[i]for i,v in vals.items()if v['status']=='ok'}
   seen={i:good[i] and good[i+1]for i in left if i in good and i+1 in good}
   both.append(seen)
   fmt={v['packet']for v in vals.values()if v['status']=='format'}
   missing={v['packet']for v in vals.values()if v['status']not in ('ok','format')}
   miss=sum(keys[i]=='H'and not good[i]for i in good)
   false=sum(vals[i]['text']=='H'and not good[i]for i in good)
   wrong=sum(not good[i]for i in good)-miss-false
   modes.append(dict(pairs=len(left),matchedPairs=sum(seen.values()),coveredPairs=len(seen),positions=len(ids),matched=sum(good.values()),covered=len(good),falseH=false,missedH=miss,wrongDigit=wrong,invalidPackets=len(fmt),unavailablePackets=len(missing),formatPositions=sum(v['status']=='format'for v in vals.values()),unavailablePositions=sum(v['status']not in ('ok','format')for v in vals.values())))
  common=set(both[0])&set(both[1]);gains=sum(not both[0][i]and both[1][i]for i in common);losses=sum(both[0][i]and not both[1][i]for i in common)
  return dict(name=names[model],planned=10000,allocated=len(ids),modes=modes,gains=gains,losses=losses,commonPairs=len(common))
 result['models']={m:subset(m,list(range(n)))for m,n in nrow.items()}
 result['common']={m:subset(m,list(range(min(nrow.values()))))for m in names}
 for field in ('topic','lang','kind'):
  result[field]={m:{k:subset(m,[n for n in range(nrow[m])if items[n][field]==k])for k in sorted(set(t[field]for t in items))}for m in names}
 totals=[e for m in names for e in raw[m]if e['status']!='missing']
 result['requests']=len(totals)
 result['estimatedNanoUSD']=sum(e['accounted']for e in totals)
 result['rawStatus']=dict(raw_status)
 return result,answers
def verify():
 from crosscheck import test
 test()
 lock=get('lock.json');f=get('freeze.json');assert f['lock']==digest((D/'lock.json').read_bytes())
 for name,h in lock['files'].items():
  if name!='run.py':assert h==digest((D/name).read_bytes()),name
 raw=get('responses.json')
 prompts=get('prompts.json');packets=get('packets.json');rows=get('rows.json')
 from design import build
 assert build(get('seed.json'))==(rows,packets)
 seen=set()
 for c in lock['contracts']:
  model=c['model'];index=c['packet'];mode=c['mode'];p=packets[index];l=int(p['lang']=='ru')
  body=dict(model=names[model],input=prompts['prompts'][l]+'\n'+'\n'.join(rows[i]['row']for i in p['rows']),
            reasoning={'effort':'none'if model=='luna'else'low'},store=False,service_tier='default',max_output_tokens=96 if model=='luna'else 320)
  if mode:body['instructions']=prompts['instructions'][l]
  assert digest(encode(body))==c['sha256']
  ip,op=lock['ratesNanoUSD'][model]
  assert c['reserve']==(len(encode(body))+512)*ip+body['max_output_tokens']*op
  ix=index*2+mode
  if ix>=len(raw[model]):continue
  assert (model,ix)not in seen;seen.add((model,ix))
  r=raw[model][ix]
  if r['status']=='missing':continue
  assert r['sha256']==c['sha256']and r['model'].startswith(names[model])
  assert r['startedUTC']>=f['timeUTC']
  assert r['accounted']<=c['reserve']
  if 'input'in r:assert r['accounted']==r['input']*ip+r['output']*op
  else:assert r['accounted']==c['reserve']
 assert sum(len(v)for v in raw.values())==len(seen)
 result,answers=evaluate(raw)
 am=get('allocation.json');boundary=get('boundary.json')
 assert am['lock']==f['lock']and am['oldCap']==lock['capNanoUSD']==7500000000 and am['absoluteCap']==9250000000
 assert all(a['startedUTC']>=am['timeUTC']for a in raw['astra']if a['status']!='missing')
 assert result['estimatedNanoUSD']<=am['absoluteCap']
 assert boundary['initialAstraRows']==(boundary['calls']-1600)*25//2
 orig={**raw,'astra':raw['astra'][:boundary['calls']-1600]}
 original,_=evaluate(orig)
 assert original['estimatedNanoUSD']==boundary['ledger']<=am['oldCap']
 assert original==get('initial.json')
 reserve=sum(c['reserve']for c in lock['contracts'][boundary['calls']:boundary['calls']+40])
 assert boundary['ledger']+reserve>am['oldCap']or boundary['calls']==2400
 if (D/'checksums.json').exists():
  for k,v in get('checksums.json').items():assert digest((D/k).read_bytes())==v,k
 assert result==get('summary.json')
 for m,u in result['models'].items():
  print(m,u['allocated'],'pairs matched/covered',[(v['matchedPairs'],v['coveredPairs'])for v in u['modes']],'gains/losses',u['gains'],u['losses'])
 print('Verified on local files.',result['requests'],'requests. Budget ledger',result['estimatedNanoUSD']/1e9)
if __name__=='__main__':verify()
