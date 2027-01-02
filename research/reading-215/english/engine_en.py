"""Recorded chat experiment. Only prompts and frozen instructions are read by this process."""
from pathlib import Path
import base64, concurrent.futures as cf, hashlib, json, zlib, os, shutil, subprocess, sys, time, threading,http.client
HERE=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def wire(x):return json.dumps(x,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def msg(*parts):print(*parts,flush=True)
local=threading.local()
def call(path,body=None,timeout=210):
    if not hasattr(local,'conn'):local.conn=http.client.HTTPConnection('127.0.0.1',8080,timeout=timeout)
    try:
        local.conn.request('POST' if body else 'GET','/'+path,body,{'Content-Type':'application/json'})
        res=local.conn.getresponse();raw=res.read()
        local.conn.close()
        if path=='health' and res.status==503:raise OSError('loading')
        if res.status!=200:raise ValueError('http '+str(res.status))
        return json.loads(raw)
    except Exception:
        local.conn.close();del local.conn
        raise
def query(model,system,item,budget=56):
    uid,*turns=item
    if any(x is None for x in turns):return [uid,'missing',None,0,0,0,'previous step missing']
    options={}
    if isinstance(system,tuple):
        system,choices=system
        options['grammar']='root ::= '+' | '.join(json.dumps(k,ensure_ascii=False)for k in choices)+'\n'
    chat=[{'role':'system','content':system}]if system else []
    chat.extend(dict(role=['user','assistant'][i%2],content=x)for i,x in enumerate(turns))
    try:
        tm=time.perf_counter()
        result=call('v1/chat/completions',wire(dict(model=model,temperature=0,max_tokens=2 if options else budget,stream=False,
                        messages=chat,seed=42,cache_prompt=True,**options)))
        choice=result['choices'][0];raw=choice['message'];usage=result['usage']
        reason=choice.get('finish_reason')
        if result['model']!=model or raw.get('role')!='assistant' or raw.get('tool_calls') or raw.get('refusal'):
            raise ValueError('unexpected completion')
        # Only the served final content can leave this function. Analysis fields are never stored.
        if reason=='length':return [uid,'length',None,usage['prompt_tokens'],usage['completion_tokens'],0]
        if reason!='stop':raise ValueError('finish')
        text=raw.get('content')
        if text is None and reason=='length':text=''
        if not isinstance(text,str):raise ValueError('missing content')
        return [uid,reason,text,usage['prompt_tokens'],usage['completion_tokens'],round(1000*(time.perf_counter()-tm))]
    except Exception as exc:
        return [uid,'error',None,0,0,0,type(exc).__name__,str(exc)[:36] if isinstance(exc,ValueError) else None]

def engine(index,worker):
    sys.path.insert(0,str(HERE))
    from weights import download
    os.environ['LD_LIBRARY_PATH']='/app:/app/lib:'+os.environ.get('LD_LIBRARY_PATH','')
    server='/app/llama-server'
    msg('VERSION',subprocess.run([server,'--version'],capture_output=True,text=True).stderr.strip().splitlines()[0])
    msg('DEVICE',subprocess.check_output(['nvidia-smi','--query-gpu=name','--format=csv,noheader'],text=True).strip())
    m=json.loads((HERE/'panel.json').read_bytes())[index]
    msg('MODEL',index,m['id'],m['revision'],m['sha256'])
    f=download(m)
    slots=96 if index==6 else 64
    args=[server,'-m',str(f),'--alias',m['id'],'-np',str(slots),'-c',str(slots*1024),'-ngl','999','--host','127.0.0.1','--port','8080','--jinja','--no-webui','--log-disable','-fa','on','--threads-http','64','--cache-ram','0']
    assert index==3
    args+=['--reasoning','on','--reasoning-format','deepseek']
    if index==6:
        args[args.index('--threads-http')+1]='96'
        args+=['--reasoning','off','-b','1024','-ub','256']
    with open('runtime.log','wb')as logfile:
        proc=subprocess.Popen(args,stdout=logfile,stderr=logfile)
        try:
            for _ in range(300):
                if proc.poll()!=None:
                    msg('SERVER_ERROR',Path('runtime.log').read_text(errors='replace')[-410:]);raise RuntimeError('startup')
                try:
                    if call('health',timeout=2)['status']=='ok': break
                except (OSError,KeyError): time.sleep(.5)
            else:raise TimeoutError('health')
            msg('LOADED',index)
            if hasattr(local,'conn'):
                local.conn.close();del local.conn
            warm=query(m['id'],'',['warm','Return the digit 1 only.'],budget=256)
            msg('WARM',warm[1],warm[3:])
            if warm[1] not in ('stop','length'):raise ValueError('bad service')
            start=time.monotonic()
            with cf.ThreadPoolExecutor(max_workers=slots)as pool:
                worker(pool,m['id'])
                msg('DONE',index,round(time.monotonic()-start,3))
        finally:
            proc.terminate()
            try:proc.wait(timeout=8)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
            shutil.rmtree(Path(f).parent)
