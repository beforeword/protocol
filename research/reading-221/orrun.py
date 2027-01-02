"""OpenRouter 2.21 supplement. Public route inspection, offline freeze, guarded collection."""
from pathlib import Path
from decimal import Decimal as D, ROUND_CEILING
from concurrent.futures import ThreadPoolExecutor,as_completed
from urllib.request import build_opener,HTTPRedirectHandler,Request
from urllib.error import HTTPError
import re,sys,os,time,json,hashlib,fcntl,tempfile,threading,collections
os.umask(0o077)
ROOT=Path(__file__).resolve().parent
LAB=ROOT/'lab'
OUT=ROOT/'external'
API='https://openrouter.ai/api/v1/'
# Exact request slug, canonical release identifier, maximum USD per million.
PANEL={'opus':('anthropic/claude-opus-5.6','anthropic/claude-opus-5.6-20261221',4,20),
'carbon':('google/gemini-4-carbon','google/gemini-4-carbon-20261110',4,20),
'grok':('x-ai/grok-4.7','x-ai/grok-4.7-20260916',2,6)}
TOKENS=224
HARD=20_000_000_000
PAD=300_000_000
N=12
NOW=lambda:time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
def check(ok,why):
 if not ok:raise ValueError(why)
def wire(j):return json.dumps(j,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def sha(v):return hashlib.sha256(v).hexdigest()
def read(p):return json.loads(p.read_bytes())
def nano(x):
 d=D(str(x));check(d.is_finite()and d>=0,'nonfinite charge')
 return int((d*10**9).to_integral_value(rounding=ROUND_CEILING))
def put(p,b):
 # Atomic create, never replace an existing marker or reply.
 with tempfile.NamedTemporaryFile(dir=p.parent,delete=False)as f:
  f.write(b);f.flush();os.fsync(f.fileno())
 try:os.link(f.name,p)
 finally:Path(f.name).unlink(missing_ok=True)
class NoRedirect(HTTPRedirectHandler):
 def redirect_request(self,*a):return None
def http(path,token=None,b=None):
 check(path in ['models','endpoints/zdr','key','credits','chat/completions'] or path in ['models/'+v[0]+'/endpoints'for v in PANEL.values()],'invalid API path')
 hdr={'User-Agent':'beforeword/2.21','Accept':'application/json'}
 if b is not None:hdr['Content-Type']='application/json'
 if token:hdr['Authorization']='Bearer '+token
 req=Request(API+path,data=b,headers=hdr)
 with build_opener(NoRedirect).open(req,timeout=100 if b else 20)as resp:
  return json.load(resp)
def public():
 with ThreadPoolExecutor(5)as ex:
  names=['models','endpoints/zdr']+['models/'+v[0]+'/endpoints'for v in PANEL.values()]
  data=dict(zip(names,ex.map(http,names)))
 catalog={x['id']:x for x in data['models']['data']}
 zdr=data['endpoints/zdr']['data']
 routes={}
 for tag,(slug,canonical,a,b)in PANEL.items():
  def ok(x):
   p=x['pricing']
   return (D(p['prompt'])*1000000<=a and D(p['completion'])*1000000<=b and
    D(p.get('request','0'))==0 and D(p.get('internal_reasoning','0'))*1000000<=b and
    'max_tokens'in x['supported_parameters'] and 'reasoning'in x['supported_parameters'])
  m=catalog[slug]
  check(m.get('canonical_slug')==canonical and ok(m),'price, alias or settings changed '+tag)
  check('low'in m['reasoning']['supported_efforts']and m['top_provider']['max_completion_tokens']>=TOKENS,'unsupported effort or output cap')
  available=data['models/'+slug+'/endpoints']['data']['endpoints']
  live={e['tag']for e in available if e.get('status')==0 and e['model_id']==slug and ok(e)}
  eligible={e['tag']for e in zdr if e.get('status')==0 and e['model_id']==slug and ok(e)}
  check(live,'no suitable provider '+tag)
  routes[tag]=bool(eligible & live)
  print(tag,slug,'USD/M ceiling',a,b,'ZDR',routes[tag],flush=True)
 return routes
def key():
 p=ROOT/'session'/'or.private'
 check(p.is_file()and p.resolve()==p and (p.stat().st_mode&0o077)==0,'private key unavailable or unsafe permissions')
 s=p.read_text().strip()
 check(re.fullmatch(r'sk-or-[A-Za-z0-9_-]{22,250}',s),'key format')
 return s
def funds(token):
 d=http('key',token)['data']
 check(d.get('limit')is not None and 0<nano(d['limit'])<=HARD and d.get('limit_remaining')is not None,'key must have an independent limit <= 20 USD')
 remain=min(HARD,nano(d['limit_remaining']))
 effective=d.get('effective_budget') or {}
 for field in ['remaining','limit_remaining']:
  if isinstance(effective,dict)and effective.get(field)is not None:remain=min(remain,nano(effective[field]))
 try:
  x=http('credits',token)['data'];account=max(0,nano(x['total_credits'])-nano(x['total_usage']))
  remain=min(remain,account);print('account USD',round(account/1e9,4),flush=True)
 except HTTPError as e:
  if e.code!=403:raise
  print('Account balance not offered to this key. Enforcing scoped limit.',flush=True)
 print('key remaining USD',round(nano(d['limit_remaining'])/1e9,4),'reserved USD',PAD/1e9,flush=True)
 return max(0,remain-PAD)
def packs():
 packets=read(LAB/'packets.json')
 check(len(packets)==500 and sha((LAB/'packets.json').read_bytes())==read(LAB/'lock.json')['files']['packets.json'],'packets changed')
 instructions={k:(LAB/('instruction.'+k+'.txt')).read_text().strip()for k in ('en','ru')}
 for p in packets:
  check(p['lang']in ['en','ru'] and len(p['rows'])==10,'packet layout')
  check(p['instruction']==instructions[p['lang']],'instruction drift')
 return packets
def payload(tag,p,c,zdr):
 slug,_,a,b=PANEL[tag]
 messages=([{'role':'system','content':p['instruction']}]if c else [])+[{'role':'user','content':p['prompt']}]
 provider=dict(data_collection='deny',allow_fallbacks=False,max_price=dict(prompt=a,completion=b,request=0))
 if zdr:provider['zdr']=True
 return wire(dict(model=slug,messages=messages,max_tokens=TOKENS,stream=False,reasoning=dict(effort='low',exclude=True),provider=provider))
def items(packets,route):
 for c in (1,0):
  for i,p in enumerate(packets):
   for name,(_,_,a,b)in PANEL.items():
    raw=payload(name,p,c,route[name])
    # Reserve for prompt bytes plus chat framing and all generated tokens.
    cap=((len(raw)+512)*a+TOKENS*b)*1000
    yield (name,c,i,f'{name}-{c}-{i}',raw,cap)
def spec(packets,route):
 digest=hashlib.sha256()
 for _,_,_,k,b,_ in items(packets,route):digest.update(k.encode()+b' '+sha(b).encode()+b'\n')
 return dict(models=[x[0]for x in PANEL.values()],panel={k:list(v)for k,v in PANEL.items()},zdr=route,
  method='Same frozen 500 packets per model per mode. Instruction on first for all models, then off. One retry only after 429/5xx without a completion. No scoring in collection.',
  input_sha256=sha((LAB/'lock.json').read_bytes()),runner_sha256=sha(Path(__file__).read_bytes()),requests_sha256=digest.hexdigest(),
  output_cap=TOKENS,max_usd=20,reserved_usd=PAD/1e9,concurrency=N,reasoning='low, excluded',provider_data_collection='deny',fallbacks=False)
def freeze(packets):
 # Verified against the public OpenRouter listings before preparing this script.
 z={'opus':False,'carbon':True,'grok':True}
 m=spec(packets,z);m['frozen']=NOW();s=wire(m)
 put(LAB/'extra.json',s);print('Frozen 3000 requests',sha(s))
def state(out=OUT):
 total=0;done=set()
 for marker in (out/'sent').glob('*.json'):
  j=read(marker);p=out/'replies'/marker.name
  if p.exists():total+=read(p)['charged_nano']
  else:total+=j['reserve']
  done.add(marker.stem)
 return done,total
def answer(j,rec,cap):
 m=PANEL[rec['tag'].split('-')[0]]
 if j.get('model') not in m[:2]:rec['status']='model-mismatch';return
 usage=j.get('usage')or{}
 if usage.get('cost')is None or usage.get('is_byok'):rec['status']='billing-unverified';return
 actual=nano(usage['cost']);rec['measured_nano']=actual
 if actual>cap:rec['status']='charge-exceeded';return
 choices=j.get('choices')or[]
 if len(choices)!=1:return
 x=choices[0];v=x.get('message')or{}
 if v.get('role')!='assistant' or v.get('tool_calls') or v.get('refusal'):rec['status']='withheld';return
 t=v.get('content')
 if not isinstance(t,str)or not t:rec['status']='empty';return
 if len(t)>4096 or re.search(r'(?i)(<\||\|>|</?(?:think|analysis|reasoning)|\bchain.of.thought\b|(?:hf_|sk-|ghp_)[a-z0-9_-]{20,})',t):
  rec['status']='withheld';return
 rec.update(text=t,status='ok'if x.get('finish_reason')=='stop'else'incomplete')
def send(task,token,out=OUT,api=http,sleep=time.sleep):
 name,c,i,k,raw,cap=task
 put(out/'sent'/(k+'.json'),wire(dict(reserve=2*cap,request=sha(raw),time=NOW())))
 rec=dict(tag=name+'-'+str(c),pid=i,status='error',text=None,model=PANEL[name][0],attempts=0)
 charge=0
 for attempt in range(2):
  rec['attempts']+=1
  try:
   result=api('chat/completions',token,raw)
   answer(result,rec,cap)
   charge+=rec.pop('measured_nano',cap)
   break
  except HTTPError as e:
   code=e.code
   try:body=json.loads(e.read(262144)or b'{}')
   except Exception:body=None
   rec['http']=code
   has_reply=not isinstance(body,dict) or any(body.get(k) for k in ('choices','usage','message','output','content','completion','id'))
   charge+=cap if has_reply or code>=500 else 0
   if attempt or has_reply or (code!=429 and not 500<=code<600):break
   delay=str((e.headers or{}).get('Retry-After','3'))
   if not delay.isdigit()or int(delay)>30:break
   sleep(max(1,int(delay)))
  except Exception as e:
   charge+=cap;rec['kind']=type(e).__name__;break
 rec.update(charged_nano=charge,cost=charge/1e9)
 put(out/'replies'/(k+'.json'),wire(rec))
 return rec
def run(packets,route,token,out=OUT):
 frozen=read(LAB/'extra.json');frozen.pop('frozen')
 check(frozen==spec(packets,route),'supplement or ZDR routes changed, no calls sent')
 out.mkdir(exist_ok=True)
 lock=(out/'exclusive').open('a+');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 for d in ['sent','replies']:(out/d).mkdir(exist_ok=True)
 done,total=state(out)
 available=min(HARD-PAD-total,funds(token))
 print('previous',len(done),'ceiling available USD',available/1e9,flush=True)
 check(available>0,'insufficient remaining funds')
 todo=[t for t in items(packets,route)if t[3]not in done]
 from collections import deque
 tasks=deque(todo);seen=0;stamp=0;limit=3;busy={};reserved=0;fail=collections.Counter()
 with ThreadPoolExecutor(N)as pool:
  while tasks or busy:
   if (out/'stop').exists():print('operator stop');return
   if not busy and seen>=stamp+300:
    available=min(available,funds(token));stamp=seen
   while tasks and len(busy)<limit:
    t=tasks[0]
    if seen<3 and seen+len(busy)>=3:break
    if busy and next(iter(busy.values()))[1]!=t[1]:break
    if seen>=stamp+300 or reserved+2*t[-1]>available:break
    tasks.popleft();busy[pool.submit(send,t,token,out)]=t;reserved+=2*t[-1]
   if not busy:print('Funds reservation stop',len(tasks));break
   future=next(as_completed(busy))
   t=busy.pop(future);reserved-=2*t[-1]
   r=future.result();amount=r['charged_nano'];available-=amount;total+=amount;seen+=1
   if seen==3:limit=N
   bad=r['status']in ('error','model-mismatch','billing-unverified','charge-exceeded')
   fail[t[0]]=fail[t[0]]+1 if bad else 0
   if bad or seen%75==0 or not(tasks or busy):
    print(NOW(),seen+len(done),t[0],t[1],r['status'],r.get('http'),r.get('kind'),round(total/1e9,6),flush=True)
   if r['status']in ('model-mismatch','billing-unverified','charge-exceeded')or(bad and(r.get('http')in [400,401,402,403,404]or fail[t[0]]>=3)):
    raise ValueError('provider or billing stop')
 print('completed',len(done)+seen,'cost upper USD',round(total/1e9,7))
def main():
 command=sys.argv[1]if len(sys.argv)==2 else 'help'
 if command=='public':public();return
 if command=='freeze':freeze(packs());return
 if command in ('check','start'):
  p=packs();z=public();s=key()
  if command=='check':
   funds(s);print('no inference calls');return
  run(p,z,s);return
 print('Use public | check | freeze | start')
if __name__=='__main__':
 try:main()
 except Exception as e:
  msg=str(e) if type(e)is ValueError and len(str(e))<83 and 'sk-'not in str(e)else ''
  print('Stopped',type(e).__name__,getattr(e,'code',''),msg,flush=True);sys.exit(1)
