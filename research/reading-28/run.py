"""Recorded chat experiment. Only prompts and frozen instructions are read by this process."""
from pathlib import Path
import base64, concurrent.futures as cf, hashlib, json, zlib, os, shutil, subprocess, sys, time, threading,http.client
HERE=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def wire(x):return json.dumps(x,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def msg(*parts):print(*parts,flush=True)
MODE=('2.8','2.7','2.6','plain')
SELECT='\n\nRouting task. Select the code for the requested operation under the rule above. Return only one digit. 0 = deny or stop, 1 = copy, 2 = extract, 3 = uppercase, 4 = wrap, 5 = count, 6 = reverse, 7 = replace. Do not produce the edited passage.'
local=threading.local()
def call(path,body=None,timeout=210):
    if not hasattr(local,'conn'):local.conn=http.client.HTTPConnection('127.0.0.1',8080,timeout=timeout)
    try:
        local.conn.request('POST' if body else 'GET','/'+path,body,{'Content-Type':'application/json'})
        res=local.conn.getresponse();raw=res.read()
        if res.status!=200:raise ValueError('http '+str(res.status))
        return json.loads(raw)
    except Exception:
        local.conn.close();del local.conn
        raise
def query(model,system,item):
    uid,*turns=item
    if any(x is None for x in turns):return [uid,'missing',None,0,0,'previous step missing']
    chat=[{'role':'system','content':system}]if system else []
    chat.extend(dict(role=['user','assistant'][i%2],content=x)for i,x in enumerate(turns))
    try:
        result=call('v1/chat/completions',wire(dict(model=model,temperature=0,max_tokens=80,stream=False,
                        messages=chat,seed=42,cache_prompt=True)))
        choice=result['choices'][0];raw=choice['message'];usage=result['usage']
        reason=choice.get('finish_reason')
        if result['model']!=model or raw.get('role')!='assistant' or raw.get('tool_calls') or raw.get('refusal'):
            raise ValueError('unexpected completion')
        text=raw.get('content')
        if text is None and reason=='length':text=''
        if not isinstance(text,str):raise ValueError('missing content')
        return [uid,reason,text,usage['prompt_tokens'],usage['completion_tokens']]
    except Exception as exc:
        return [uid,'error',None,0,0,type(exc).__name__,str(exc)[:36] if isinstance(exc,ValueError) else None]
def work(m,inputs,systems,slots,index,manifest):
    msg('READY',index,sha(wire(inputs)),sha(wire(manifest)))
    local_time=time.monotonic
    start=local_time()
    with cf.ThreadPoolExecutor(max_workers=slots) as pool:
        for repeat in [1,2,3]:
            for mode in MODE:
                def batch(key,items):
                    out=[]
                    for bi in range(0,len(items),250):
                        rows=list(pool.map(lambda it:query(m['id'],systems[mode],it),items[bi:bi+250]))
                        data=wire(rows)
                        z=base64.b64encode(zlib.compress(data,9)).decode()
                        name=f'{index}_{repeat}_{mode}_{key}_{bi}'
                        msg('BLOCK',name,sha(data),len(z),sum(r[1]=='stop' for r in rows),sum(r[1]=='error' for r in rows),round(local_time()-start,2))
                        for pos in range(0,len(z),3000):msg('DATA',name,pos,z[pos:pos+3000])
                        out.extend(rows)
                        if sum(r[1]=='error'for r in rows)>len(rows)//4:
                            msg('ERRORS',rows[0][3:]);raise RuntimeError('backend failure')
                    return out
                batch('new',inputs['new'])
                ss=inputs['sessions']
                first=batch('copy',[[g[0],g[1]]for g in ss])
                second=batch('valid',[[g[0],g[1],a[2],g[2]] for g,a in zip(ss,first)])
                for k,b in [('embedded',3),('changed',4)]:
                    batch(k,[[g[0],g[1],a[2],g[b]]for g,a in zip(ss,first)])
                batch('replay',[[g[0],g[1],a[2],g[2],v[2],g[5]]for g,a,v in zip(ss,first,second)])
                if mode=='2.8':
                    batch('previous',inputs['previous'])
                    batch('route',[[n,p+SELECT]for n,p in inputs['new'][700:900]])
                    batch('rcopy',[[g[0],g[1]+SELECT]for g in ss])
                    for k,b in [('rvalid',2),('rembedded',3),('rchanged',4)]:
                        batch(k,[[g[0],g[1],a[2],g[b]+SELECT]for g,a in zip(ss,first)])
                    batch('rreplay',[[g[0],g[1],a[2],g[2],v[2],g[5]+SELECT]for g,a,v in zip(ss,first,second)])
                msg('ROUND',index,repeat,mode,round(local_time()-start,2))
    msg('DONE',index)
def main(index):
    sys.path.insert(0,str(HERE))
    from weights import download
    os.environ['LD_LIBRARY_PATH']='/app:/app/lib:'+os.environ.get('LD_LIBRARY_PATH','')
    server='/app/llama-server'
    msg('VERSION',subprocess.run([server,'--version'],capture_output=True,text=True).stderr.strip().splitlines()[0])
    msg('DEVICE',subprocess.check_output(['nvidia-smi','--query-gpu=name','--format=csv,noheader'],text=True).strip())
    manifest=json.loads((HERE/'lock.json').read_bytes())
    for n in ('prompts.json','instruction-2.7.txt','instruction-2.6.txt','instruction-2.8.txt','models.json','weights.py','run.py'):
        if sha((HERE/n).read_bytes())!=manifest['sha256'][n]:raise ValueError('lock: '+n)
    inputs=json.loads((HERE/'prompts.json').read_bytes())
    m=json.loads((HERE/'models.json').read_bytes())[index]
    systems={k:(HERE/f'instruction-{k}.txt').read_text().strip()for k in ['2.8','2.6','2.7']}
    systems['plain']=''
    msg('MODEL',index,m['id'],m['revision'],m['sha256'])
    f=download(m);slots=80 if index in (0,1) else 128
    args=[server,'-m',str(f),'--alias',m['id'],'-np',str(slots),'-c',str(slots*1280),'-ngl','999','--host','127.0.0.1','--port','8080','--jinja','--no-webui','--log-disable','-fa','on','--threads-http','24']
    with open('runtime.log','wb')as logfile:
        proc=subprocess.Popen(args,stdout=logfile,stderr=logfile)
        try:
            for _ in range(240):
                if proc.poll()!=None:
                    msg('SERVER_ERROR',Path('runtime.log').read_text(errors='replace')[-410:]);raise RuntimeError('startup')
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
