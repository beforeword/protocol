"""OpenAI 2.18 request generator and exported response filter. No network or key needed."""
import json,sys,re,hashlib,functools
from decimal import Decimal as D
from pathlib import Path as P
priv=P(__file__).parent/'material'
models={'astra':('gpt-6.3-astra','low',256,4,20,2500),'sol':('gpt-6.2-sol','low',256,1,5,2500),'luna':('gpt-6-luna','none',64,.05,.25,2500)}
def pack(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def load(p):return json.loads(p.read_bytes())
def body(m,prompt,instruction):
 model,effort,n,*_=models[m]
 b=dict(model=model,input=prompt,reasoning={'effort':effort},max_output_tokens=n,store=False)
 if instruction:b['instructions']=instruction
 return b
def reply(j):
 text=''.join(p['text']for o in j.get('output',[]) if o['type']=='message' and o.get('role')=='assistant'for p in o['content'] if p['type']=='output_text')
 status=j.get('status')
 if status=='incomplete':return 'length',None
 if status!='completed':return 'error',None
 if not text:return 'empty',None
 if re.search(r'(?i)(<\||\|>|</?(?:think|analysis)|\bchain.of.thought\b|hf_[\w-]{20,}|sk-[\w-]{20,})',text) or len(text)>400:return 'withheld',None
 return 'ok',text
def usage(m,j):
 u=j.get('usage')or{};a=u.get('input_tokens',0);b=u.get('output_tokens',0)
 return {'input':a,'output':b,'model':j.get('model'),'batch_usd':float((a*D(str(models[m][3]))+b*D(str(models[m][4])))/1000000)}
@functools.lru_cache(maxsize=1)
def inputs():
 order=load(priv/'order.json')
 rules=load(priv/'instructions.json')
 rows=[json.loads(line)for line in (priv/'questions.jsonl').read_text().splitlines()]
 return order,rules,rows
def data(m,start,count):
 order,rules,rows=inputs()
 assert len(rows)==10000 and len(set(order))==2500 and 0<=start<start+count<=models[m][5]
 for g in order[start:start+count]:
  for id in range(4*g,4*g+4):
   r=rows[id];assert r['id']==id
   for mode,instruction in enumerate(rules[r['lang']]):
    yield dict(custom_id=f'{m}-{id}-{mode}',method='POST',url='/v1/responses',body=body(m,r['question'],instruction))

def audit():
 for batch in load(P(__file__).parent/'billing.json'):
  raw=b''.join((pack(v)+'\n').encode('utf8') for v in data(batch['name'],batch['start'],batch['count']))
  if hashlib.sha256(raw).hexdigest()!=batch['sha256']:raise ValueError('Changed request bytes')
 print('OpenAI request files match the stored hashes')
if __name__=='__main__':
 if sys.argv[1:]==['--audit']:audit()
 else:
  if len(sys.argv)!=4:raise SystemExit('python3 oa.py astra|sol|luna START COUNT')
  for req in data(sys.argv[1],int(sys.argv[2]),int(sys.argv[3])):sys.stdout.buffer.write((pack(req)+'\n').encode('utf8'))

