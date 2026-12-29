"""Launch one model at a time on a Hugging Face Jobs L4 worker.
Python 3.12 / llama.cpp full-cuda. The caller supplies model row numbers.
Only non-secret public model metadata and the verified prompt bundle are used.
"""
import sys,subprocess as sp,json,os,hashlib,base64,zlib,time,urllib.request as u
from pathlib import Path as P
def report(*a):print(' '.join(map(str,a)),flush=True)
def run(i,m):
    name=m['id']
    report('MODEL',i,name,m['revision'])
    file=P('model.gguf')
    res=sp.run(['curl','-q','-fsSL','--retry','2','--connect-timeout','15','--max-time','265','--proto','=https','--max-filesize',str(m['size']),m['url'],'-o',str(file)],capture_output=True)
    if res.returncode:raise RuntimeError('download '+str(res.returncode)+' '+res.stderr.decode()[:100])
    with file.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
    if file.stat().st_size!=m['size'] or digest!=m['sha256']:raise ValueError('weights did not match')
    report('VERIFIED',i,digest)
    with open('server.log','wb')as log:
        proc=sp.Popen(['/app/llama-server','-m',str(file),'--alias',name,'-np','4','-c','8192','-ngl','99','--host','127.0.0.1','--port','8080','--jinja'],stdout=log,stderr=sp.STDOUT)
        try:
            for t in range(150):
                if proc.poll()!=None:
                    report('SERVER_ERROR',i,P('server.log').read_text(errors='replace')[-580:]);raise RuntimeError('server exited')
                try:
                    with u.urlopen('http://127.0.0.1:8080/health',timeout=2)as r:
                        if r.status==200:break
                except OSError:time.sleep(.6)
            else:raise RuntimeError('startup timed out')
            report('READY',i)
            p=sp.run([sys.executable,'-IB','harness.py','--bundle','inputs.json','--suite','en+p23','--jobs','4','--model',name,'--revision',m['revision']],capture_output=True,timeout=315)
            if p.returncode:raise RuntimeError('harness '+p.stderr.decode()[-420:])
            ans=p.stdout
            records=[json.loads(s) for s in ans.splitlines()]
            if len(records)!=110:raise RuntimeError('count')
            packed=base64.b64encode(zlib.compress(ans,9)).decode()
            report('BLOCK',i,len(packed),hashlib.sha256(ans).hexdigest())
            for seq in range(0,len(packed),480):report('DATA',i,seq//480,packed[seq:seq+480])
            report('DONE',i,records[-1]['elapsed_ms'],sum(r.get('status')=='ok'for r in records))
        finally:
            proc.terminate()
            try:proc.wait(timeout=10)
            except sp.TimeoutExpired:proc.kill();proc.wait()
            file.unlink(missing_ok=True)
if __name__=='__main__':
    os.environ['LD_LIBRARY_PATH']='/app:/app/lib:'+os.environ.get('LD_LIBRARY_PATH','')
    report('VERSION',sp.run(['/app/llama-server','--version'],capture_output=True,text=True).stderr.strip()[:155])
    report('DEVICE',sp.check_output(['nvidia-smi','--query-gpu=name','--format=csv,noheader'],text=True).strip())
    models=json.loads(P('models.json').read_text())
    for i in map(int,sys.argv[1:]):
        try:run(i,models[i])
        except Exception as e:report('FAIL',i,type(e).__name__,str(e)[:480])
