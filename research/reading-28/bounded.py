"""Limit concurrency for the original llama.cpp requests and disable host cache spill.

Each worker retains 1,280 tokens of context. The JSON payload, model, template,
sampling parameters, order, completed outputs and all decoding limits are unchanged.
"""
from pathlib import Path
import sys, runpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import run
original = run.subprocess.Popen
class Bounded(original):
    def __init__(self, args, *a, **kw):
        if isinstance(args,list) and '--threads-http' in args:
            args=list(args)
            args[args.index('-np')+1]='64'
            args[args.index('-c')+1]=str(64*1280)
            args[args.index('--threads-http')+1]='64'
            args.extend(['--cache-ram','0'])
            print('SERVER',*args[3:],flush=True)
        super().__init__(args,*a,**kw)
class Pool(run.cf.ThreadPoolExecutor):
    def __init__(self,max_workers):
        super().__init__(max_workers=64)
if __name__=='__main__':
    run.subprocess.Popen=Bounded
    run.cf.ThreadPoolExecutor=Pool
    print('BOUNDED',run.sha(Path(__file__).read_bytes()),flush=True)
    runpy.run_path(str(Path(__file__).with_name(sys.argv.pop(1))),run_name='__main__')
