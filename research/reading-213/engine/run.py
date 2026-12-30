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
def query(model,system,item):
    uid,*turns=item
    if any(x is None for x in turns):return [uid,'missing',None,0,0,0,'previous step missing']
    options={}
    if isinstance(system,tuple) and system[1]=='answers':
        q,a,b=turns[-1].splitlines()
        assert a.startswith('A. ') and b.startswith('B. ') and a[3:]!=b[3:]
        system=(system[0],[a[3:],b[3:]])
    if isinstance(system,tuple) and system[1]=='fields':
        from experiment import candidates
        system=(system[0],candidates(turns[-1]))
    if isinstance(system,tuple):
        system,choices=system
        options['grammar']='root ::= '+' | '.join(json.dumps(k,ensure_ascii=False)for k in choices)+'\n'
    chat=[{'role':'system','content':system}]if system else []
    chat.extend(dict(role=['user','assistant'][i%2],content=x)for i,x in enumerate(turns))
    try:
        tm=time.perf_counter()
        result=call('v1/chat/completions',wire(dict(model=model,temperature=0,max_tokens=80,stream=False,
                        messages=chat,seed=42,cache_prompt=True,**options)))
        choice=result['choices'][0];raw=choice['message'];usage=result['usage']
        reason=choice.get('finish_reason')
        if result['model']!=model or raw.get('role')!='assistant' or raw.get('tool_calls') or raw.get('refusal'):
            raise ValueError('unexpected completion')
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
    m=json.loads((HERE/'models.json').read_bytes())[index]
    msg('MODEL',index,m['id'],m['revision'],m['sha256'])
    f=download(m)
    slots=64
    args=[server,'-m',str(f),'--alias',m['id'],'-np',str(slots),'-c',str(slots*2048),'-ngl','999','--host','127.0.0.1','--port','8080','--jinja','--no-webui','--log-disable','-fa','on','--threads-http','64','--cache-ram','0']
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
            warm=query(m['id'],'',['warm','Return the digit 1 only.'])
            msg('WARM',warm[1],warm[3:])
            start=time.monotonic()
            with cf.ThreadPoolExecutor(max_workers=slots)as pool:
                def batch(mode,key,system,items):
                    out=[]
                    for bi in range(0,len(items),250):
                        t=time.monotonic()
                        futures=[pool.submit(query,m['id'],system,it)for it in items[bi:bi+250]]
                        cf.wait(futures,return_when=cf.FIRST_COMPLETED)
                        first=round((time.monotonic()-t)*1000)
                        rows=[job.result()for job in futures]

                        for attempt in range(2):
                            missing=[x for x,row in enumerate(rows) if row[1]=='error']
                            if not missing:break
                            msg('INTERRUPTION',index,mode,key,bi,attempt,base64.b64encode(zlib.compress(wire([[x,rows[x]] for x in missing]))).decode())
                            for j,v in zip(missing,pool.map(lambda x:query(m['id'],system,items[bi+x]),missing)):rows[j]=v
                        raw=[[uid,reason,text] for uid,reason,text,*rest in rows]
                        compact=[None if status=='stop' and key=='copy' and value==it[-1].split('[',1)[-1].split(']',1)[0] else value if status=='stop' else [status,value] for (_,status,value),it in zip(raw,items[bi:bi+250])]
                        name=f'{index}_{mode}_{key}_{bi}'
                        z=base64.b64encode(zlib.compress(wire(compact),9)).decode()
                        msg('ROW',name,sha(wire(raw)),len(rows),sum(r[3]for r in rows),sum(r[4]for r in rows),round(time.monotonic()-t,3),z)
                        out.extend(rows)
                        if sum(r[1]=='error'for r in rows)>len(rows)//4:
                            msg('ERRORS',rows[0][3:]);raise RuntimeError('backend failure')
                    return out
                worker(batch)
                msg('DONE',index,round(time.monotonic()-start,3))
        finally:
            proc.terminate()
            try:proc.wait(timeout=8)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
            shutil.rmtree(Path(f).parent)
