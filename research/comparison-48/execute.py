"""Run selected public checkpoints on Hugging Face Jobs using llama.cpp full-cuda."""
import sys,subprocess as sp,json,os,hashlib,base64,zlib,time,urllib.request as u,shutil
from pathlib import Path as P
sys.path.insert(0,str(P(__file__).resolve().parent))
from weights import download

def report(*a):print(' '.join(map(str,a)),flush=True)
def run(i,m):
    name=m['id']
    report('MODEL',i,name,m['revision'])
    file=download(m)
    report('VERIFIED',i,m['quant'])
    opt=m['thinking_mode'];params=[]
    if opt=='off':params=['--chat-template-kwargs','{"enable_thinking":false}']
    if opt in ['low','none']:params=['--chat-template-kwargs',json.dumps({'reasoning_effort':opt})]
    slots=m['slots']
    if i==5:params.extend(['-sm','layer','-ts','1,1'])
    cmd=['/app/llama-server','-m',file,'--alias',name,'-np',str(slots),'-c',str(2048*slots),'-ngl','999','--host','127.0.0.1','--port','8080','--jinja','--reasoning-format','deepseek','--no-webui',*params]
    with open('server.log','wb')as log:
        proc=sp.Popen(cmd,stdout=log,stderr=sp.STDOUT)
        try:
            for t in range(600):
                if proc.poll()!=None:
                    report('SERVER_ERROR',i,P('server.log').read_text(errors='replace')[-820:]);raise RuntimeError('server exited')
                try:
                    with u.urlopen('http://127.0.0.1:8080/health',timeout=2)as r:
                        if r.status==200:break
                except OSError:time.sleep(.6)
            else:raise RuntimeError('startup timed out')
            report('READY',i)
            p=sp.run([sys.executable,'-IB','harness.py','--bundle','inputs.json','--jobs',str(slots),'--model',name,'--revision',m['revision'],'--maximum',str(m['maximum'])],capture_output=True,timeout=1070)
            if p.returncode:raise RuntimeError('harness '+p.stderr.decode()[-420:])
            ans=p.stdout
            records=[json.loads(s) for s in ans.splitlines()]
            if len(records)!=290:raise RuntimeError('count')
            packed=base64.b64encode(zlib.compress(ans,9)).decode()
            report('BLOCK',i,len(packed),hashlib.sha256(ans).hexdigest())
            for seq in range(0,len(packed),640):report('DATA',i,seq//640,packed[seq:seq+640])
            report('DONE',i,records[-1]['elapsed_ms'],sum(r.get('status')=='ok'for r in records))
        finally:
            proc.terminate()
            try:proc.wait(timeout=10)
            except sp.TimeoutExpired:proc.kill();proc.wait()
            shutil.rmtree(P(file).parent)
if __name__=='__main__':
    os.environ['LD_LIBRARY_PATH']='/app:/app/lib:'+os.environ.get('LD_LIBRARY_PATH','')
    report('VERSION',sp.run(['/app/llama-server','--version'],capture_output=True,text=True).stderr.strip()[:155])
    report('DEVICE',sp.check_output(['nvidia-smi','--query-gpu=name','--format=csv,noheader'],text=True).strip())
    models=json.loads(P('models.json').read_text())
    for i in map(int,sys.argv[1:]):
        try:run(i,models[i])
        except Exception as e:
            report('FAIL',i,type(e).__name__,str(e)[:480])
            sys.exit(1)
