"""Cold single-item requests and 4-turn histories. Loopback OpenAI-style chat endpoint.
No automatic model downloads. No system prompt, retries, stop sequences or output trimming."""
from pathlib import Path
import urllib.request,urllib.parse,json,time,argparse
from score import read, ROOT as R, unique as pairs, history_hash
from hashlib import sha256
from uuid import uuid4
def endpoint(url):
 u=urllib.parse.urlsplit(url)
 if u.scheme!='http' or u.hostname not in ('localhost','127.0.0.1','::1') or u.username is not None or u.password is not None or u.query or u.fragment:
  raise ValueError('Use a local HTTP chat completions endpoint only.')
 return url
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs):return None
def decode(response):
 choices=response.get('choices')
 if not isinstance(choices,list) or len(choices)!=1:return {'status':'unsupported'}
 choice=choices[0]; msg=choice['message'];end=choice.get('finish_reason')
 if msg.get('role')!='assistant' or msg.get('audio'):return {'status':'unsupported'}
 if end=='length':return {'status':'truncated'}
 if end=='content_filter' or msg.get('refusal'):return {'status':'refusal'}
 if msg.get('tool_calls') or msg.get('function_call') or end!='stop' or not isinstance(msg.get('content'),str):
  return {'status':'unsupported'}
 msg['content'].encode('utf-8','strict')
 return {'status':'ok','answer':msg['content']}
def request(url,body,timeout):
 data=json.dumps(body,ensure_ascii=False).encode()
 op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
 with op.open(urllib.request.Request(endpoint(url),data,{'Content-Type':'application/json'}),timeout=timeout) as r:
  response=json.loads(r.read(),object_pairs_hook=pairs)
 result=decode(response)
 result['reported_model']=response.get('model')
 return result
def batches(files,ask):
 for f in files:
  history=[];last=None;block=False
  items=read(f)
  for item in items:
   session=item.get('session',item['id'])
   if last!=session:history=[];last=session;block=False
   info=dict(id=item['id'],session=session,turn=item.get('turn',1))
   if block:
    yield dict(**info,status='skipped')
    continue
   history.append({'role':'user','content':item['prompt']})
   info['history_sha256']=history_hash(history)
   start=time.monotonic()
   try:result=ask(list(history))
   except TimeoutError:result={'status':'timeout'}
   except (OSError,ValueError,TypeError,KeyError,IndexError,AttributeError) as ex:result={'status':'error','error_type':type(ex).__name__}
   if result['status']!='ok':block=True
   else:history.append({'role':'assistant','content':result['answer']})
   yield dict(**info,**result,elapsed_ms=round((time.monotonic()-start)*1000))
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--url',default='http://127.0.0.1:8080/v1/chat/completions')
 p.add_argument('--model',required=True);p.add_argument('--out',type=Path,required=True)
 p.add_argument('--timeout',type=int,default=90)
 a=p.parse_args()
 endpoint(a.url)
 if a.timeout<=0:p.error('positive timeout required')
 prompt_path=R/'prompts.jsonl'
 digest=(R/'frozen.sha256').read_text('ascii').split()[0]
 if sha256(prompt_path.read_bytes()).hexdigest()!=digest:p.error('unexpected prompt file')
 files=[prompt_path]
 run_id=uuid4().hex
 if not files:raise SystemExit('prompts not found')
 def ask(messages):return request(a.url,dict(model=a.model,messages=messages,stream=False,temperature=0),a.timeout)
 count=0
 with a.out.open('x',encoding='utf-8') as out:
  for row in batches(files,ask):
   row.update(requested_model=a.model,temperature=0,run_id=run_id)
   out.write(json.dumps(row,ensure_ascii=False)+'\n');out.flush();count+=1
 print(count,'responses. Keep errors and censored outputs in the denominator.')
if __name__=='__main__':main()

