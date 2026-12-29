"""Continue a partial block. Every recorded completion and length stop is immutable.

Keep the unmodified affected blocks in interruptions/. Resolve an empty slot only
when the original transport broke or an earlier turn had no reply. A follow-up
uses the resulting actual history. No target is read.
"""
import sys, json, zlib, base64
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from continue_run import run, resume, sha, wire

class Partial(run.cf.ThreadPoolExecutor):
    partial_at=0
    def map(self,fn,items):
        if self.partial_at>=len(partial):
            return super().map(fn,items)
        key,rows=partial[self.partial_at]
        self.partial_at+=1
        if [x[0]for x in rows] != [y[0] for y in items]:
            raise ValueError(key)
        missing=[k for k,x in enumerate(rows) if x[1] in ('error','missing') and x[2] is None]
        print('PARTIAL',key,sha(wire(rows)),len(missing),flush=True)
        results=list(rows)
        for k,row in zip(missing,super().map(fn,[items[t]for t in missing]),strict=True):
            results[k]=row
        return results

if __name__=='__main__':
    prefix=json.loads(zlib.decompress(base64.b64decode(''.join(sys.argv[2:]),validate=True)))
    start=next(i for i,(_,rows)in enumerate(prefix)if any(r[1]in ('error','missing')for r in rows))
    partial=prefix[start:]
    print('REPAIR',sha(Path(__file__).read_bytes()),sha(wire(prefix)),flush=True)
    run.cf.ThreadPoolExecutor=Partial
    resume(int(sys.argv[1]),prefix[:start])
