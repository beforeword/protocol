"""Offline chat driver for a loopback llama.cpp server, with optional HF Jobs entrypoint."""
from pathlib import Path
import base64, concurrent.futures as cf, hashlib, json, zlib, os, shutil, subprocess, sys, time
from urllib import request, error

HERE=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def wire(x):return json.dumps(x,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def msg(*parts):print(*parts,flush=True)
class Local(request.HTTPRedirectHandler):
    def redirect_request(self,*args):return None
def call(path,body=None,timeout=240):
    q=request.Request('http://127.0.0.1:8080/'+path,data=body,headers={'Content-Type':'application/json'})
    with request.build_opener(request.ProxyHandler({}),Local()).open(q,timeout=timeout)as res:
        return json.loads(res.read())
def query(model,system,item):
    uid,prompt=item
    chat=[{'role':'system','content':system}] if system else []
    chat.append({'role':'user','content':prompt})
    try:
        result=call('v1/chat/completions',wire(dict(model=model,temperature=0,max_tokens=80,stream=False,
                        messages=chat,seed=42,cache_prompt=True)))
        choice=result['choices'][0]; raw=choice['message']; usage=result['usage']
        reason=choice.get('finish_reason')
        if result['model']!=model or raw.get('role')!='assistant' or raw.get('tool_calls') or raw.get('refusal'):
            raise ValueError('unexpected completion')
        text=raw.get('content')
        if text is None and reason=='length':text=''
        if not isinstance(text,str):raise ValueError('missing content')
        return [uid,reason,text,usage['prompt_tokens'],usage['completion_tokens']]
    except Exception as exc:
        return [uid,'error',None,0,0,type(exc).__name__,getattr(exc,'code',None)]

def work(m,inputs,systems,slots,index,manifest):
    msg('READY',index,sha(wire(inputs)),sha(wire(manifest)))
    with cf.ThreadPoolExecutor(max_workers=slots)as pool:
        for repeat in (list(map(int,sys.argv[2:])) or [1,2,3]):
            for mode in ['2.7','2.6','2.5','plain']:
                t=time.monotonic()
                for bi in range(0,len(inputs),250):
                    batch=inputs[bi:bi+250]
                    rows=list(pool.map(lambda it:query(m['id'],systems[mode],it),batch))
                    data=wire(rows)
                    compressed=base64.b64encode(zlib.compress(data,9)).decode()
                    key=f'{index}_{repeat}_{mode}_{bi}'
                    msg('BLOCK',key,sha(data),len(compressed),sum(r[1]=='stop' for r in rows),sum(r[1]=='error' for r in rows))
                    for pos in range(0,len(compressed),2500):msg('DATA',key,pos,compressed[pos:pos+2500])
                    if sum(r[1]=='error'for r in rows)>len(rows)//4:raise RuntimeError('backend failed')
                msg('ROUND',index,repeat,mode,round(time.monotonic()-t,3))
    msg('DONE',index)
def main(index):
    sys.path.insert(0,str(HERE))
    from weights import download
    os.environ['LD_LIBRARY_PATH']='/app:/app/lib:'+os.environ.get('LD_LIBRARY_PATH','')
    server='/app/llama-server'
    msg('VERSION',subprocess.run([server,'--version'],capture_output=True,text=True).stderr.strip().splitlines()[0])
    msg('DEVICE',subprocess.check_output(['nvidia-smi','--query-gpu=name','--format=csv,noheader'],text=True).strip())
    manifest=json.loads((HERE/'lock.json').read_bytes())
    for n in ('prompts.json','instruction-2.7.txt','instruction-2.6.txt','instruction-2.5.txt','models.json','weights.py','run.py'):
        if sha((HERE/n).read_bytes())!=manifest['sha256'][n]:raise ValueError('lock: '+n)
    inputs=json.loads((HERE/'prompts.json').read_bytes())
    m=json.loads((HERE/'models.json').read_bytes())[index]
    systems={k:(HERE/f'instruction-{k}.txt').read_text().strip()for k in ['2.5','2.6','2.7']}
    systems['plain']=''
    msg('MODEL',index,m['id'],m['revision'],m['sha256'])
    f=download(m);slots=64
    args=[server,'-m',str(f),'--alias',m['id'],'-np',str(slots),'-c',str(slots*1536),'-ngl','999','--host','127.0.0.1','--port','8080','--jinja','--no-webui']
    with open('runtime.log','wb')as logfile:
        proc=subprocess.Popen(args,stdout=logfile,stderr=logfile)
        try:
            for _ in range(240):
                if proc.poll()!=None:
                    msg('SERVER_ERROR',Path('runtime.log').read_text(errors='replace')[-710:]);raise RuntimeError('startup')
                try:
                    if call('health',timeout=2)['status']=='ok':break
                except (OSError,KeyError):time.sleep(.5)
            else:raise TimeoutError('health')
            work(m,inputs,systems,slots,index,manifest)
        finally:
            proc.terminate()
            try:proc.wait(timeout=8)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
            shutil.rmtree(Path(f).parent)
if __name__=='__main__':main(int(sys.argv[1]))
