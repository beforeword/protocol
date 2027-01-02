from prep import *
import time,urllib.request as url,urllib.error,concurrent.futures as cf,fcntl
rates={'sol':(2000,10000),'luna':(100,500),'astra':(8000,40000)}
models={'sol':('gpt-6.2-sol','low',256),'astra':('gpt-6.3-astra','low',256),'luna':('gpt-6-luna','none',110)}
cap=8_480_000_000
packs=load('packets.json')
def now():return time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
def payload(m,i,c):
 t,a,b=models[m];p=packs[i]
 req=dict(model=t,reasoning=dict(effort=a),input=p['prompt'],store=False,service_tier='default',max_output_tokens=b)
 if c:req['instructions']=p['instruction']
 return js(req)
def seal():
 files={f:sha(P(f).read_bytes())for f in ['items.tsv','grade.py','prep.py','pairs.json','packets.json','seed.json','METHOD.md','run.py','core.py','audit220.py','instruction.en.txt','instruction.ru.txt','panel.json','check.py']}
 assert generate(load('seed.json'))==(load('pairs.json'),load('packets.json'))
 return dict(files=files,models=models,ratesNanoUSD=rates,cap=cap,hf=load('panel.json'),requests={f'{m}-{c}-{i}':sha(payload(m,i,c))for m in models for i in range(500)for c in [0,1]})
class Direct(url.HTTPRedirectHandler):
 def redirect_request(self,*args):return None
def send(info):
 m,i,c,b,maximum,key=info;tag=f'{m}-{c}'
 dst=P('raw',key);stamp=now();dst.with_suffix('.sent').open('xb').write(sha(b).encode())
 out=dict(tag=tag,pid=i,status='error',text=None,started=stamp,model=models[m][0],cost=maximum)
 try:
  req=url.Request('https://api.openai.com/v1/responses',data=b,headers={'Authorization':'Bearer '+token,'Content-Type':'application/json','User-Agent':'beforeword-study/2.21'})
  with url.build_opener(Direct).open(req,timeout=85) as r:j=json.load(r)
  assert j['model']==out['model'] or j['model'].startswith(out['model']+'-')
  a=j['usage']['input_tokens'];z=j['usage']['output_tokens'];amount=a*rates[m][0]+z*rates[m][1]
  assert 0<=amount<=maximum
  out.update(status='incomplete',cost=amount,input=a,output=z,model=j['model'])
  if j['status']=='completed':
   val=''.join(v['text']for o in j['output'] if o['type']=='message' and o.get('role')=='assistant' for v in o['content'] if v['type']=='output_text')
   if val and len(val)<=300 and not re.search(r'(?i)(<\||\|>|</?(?:think|analysis)|\bchain.of.thought\b|hf_[\w-]{20,}|sk-[\w-]{20,})',val):out.update(status='ok',text=val)
   else:out['status']='withheld'if val else 'empty'
 except urllib.error.HTTPError as exc:
  out['http']=exc.code
  try:out['errcode']=str(json.loads(exc.read())['error']['code'])[:40]
  except Exception:pass
 except Exception as e:out['kind']=type(e).__name__
 out['ended']=now();save(dst.with_suffix('.json'),out);return out
if __name__=='__main__':
 if sys.argv[1]=='freeze':
  d=seal();d['timeUTC']=now();P('lock.json').open('xb').write(js(d));print('LOCK',d['timeUTC'],sha(js(d)));sys.exit()
 assert sys.argv[1]=='start'
 fd=P('exclusive').open('a+');fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
 d=load('lock.json');d.pop('timeUTC');assert js(seal())==js(d)
 token=P(os.environ['BW_BILLING_FILE']).read_text().strip();assert re.fullmatch('sk-[a-zA-Z0-9_-]{24,360}',token)
 P('raw').mkdir(exist_ok=True)
 def item(m,i,c):
  key=f'{m}-{c}-{i}';b=payload(m,i,c)
  assert sha(b)==d['requests'][key]
  return m,i,c,b,(len(b)+256)*rates[m][0]+models[m][2]*rates[m][1],key
 total=0
 for f in P('raw').glob('*.sent'):
  m,c,i=f.stem.split('-');j=f.with_suffix('.json');total+=load(j)['cost'] if j.exists() else item(m,int(i),int(c))[4]
 with cf.ThreadPoolExecutor(14)as pool:
  for m,c in [('luna',1),('sol',1),('astra',1),('luna',0),('sol',0),('astra',0)]:
   remain=[item(m,i,c)for i in range(500)if not P('raw',f'{m}-{c}-{i}.sent').exists()]
   while remain:
    if P('stop').exists():sys.exit()
    size=min(14 if len(remain)<500 else 2,len(remain))
    while size>=2 and total+sum(f[4]for f in remain[:size])>cap:size-=2
    if size<2:print('reserve stop',m,c,len(remain),total,flush=True);break
    take=remain[:size];remain=remain[size:]
    results=list(pool.map(send,take));total+=sum(o['cost']for o in results)
    errors=[(o.get('http'),o.get('errcode',o.get('kind'))) for o in results if o['status']=='error']
    if errors or len(remain)==0 or len(remain)%50<14 or len(remain)==498:print(now(),m,c,500-len(remain),total/1e9,'errors',errors[:2],flush=True)
    if any(q[0] in [401,402,403]or q[1]=='insufficient_quota'for q in errors):sys.exit(1)
    if len(errors)>=max(2,len(take)//2):break
    if errors:time.sleep(3)
