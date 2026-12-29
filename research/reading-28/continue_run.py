"""Resume after a transport interruption. Preserve each returned block, including length stops.

The coordinator takes a contiguous prefix of verified blocks from the same run.
No reference text or answer file is passed to a model. Reuse the original requests,
local server settings, generation order, histories and block format. Use one
connection per HTTP transaction and provide one HTTP worker for each server slot.
"""
import sys, hashlib, json, zlib, base64
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import run,start
from run import wire,sha

def resume(index, prefix):
    original = run.subprocess.Popen
    class Server(original):
        def __init__(self, args, *a, **kw):
            if isinstance(args,list) and '--threads-http' in args:
                args = list(args)
                args[args.index('--threads-http')+1] = args[args.index('-np')+1]
            super().__init__(args,*a,**kw)
    def call(url,body=None,timeout=210):
        try:
            return start.call(url,body,timeout)
        finally:
            if hasattr(run.local,'conn'):
                run.local.conn.close()
                del run.local.conn
    class Continue(run.cf.ThreadPoolExecutor):
        at=0
        def map(self,fn,items):
            if self.at>=len(prefix):
                return super().map(fn,items)
            key,rows=prefix[self.at]
            self.at+=1
            if [x[0] for x in rows] != [y[0] for y in items]:
                raise ValueError(key)
            print('REUSED',key,sha(wire(rows)),flush=True)
            return rows
    run.subprocess.Popen=Server
    run.cf.ThreadPoolExecutor=Continue
    run.call=call
    print('START',sha(Path(start.__file__).read_bytes()),flush=True)
    print('CONTINUE',sha(Path(__file__).read_bytes()),len(prefix),sha(wire(prefix)),flush=True)
    run.main(index)
if __name__=='__main__':
    resume(int(sys.argv[1]),json.loads(zlib.decompress(base64.b64decode(''.join(sys.argv[2:]),validate=True))))
