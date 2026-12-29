"""Same session prompts, serving configuration and three passes with a shorter system message."""
from pathlib import Path
import sys,json
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parent),str(here)]
import run,start,bounded

def work(model,inputs,systems,slots,index,manifest):
    system=(here/'instruction.txt').read_text().strip()
    print('FOCUS',index,run.sha(system.encode()),run.sha(run.wire(inputs)),run.sha(run.wire(manifest)),flush=True)
    # Reuse the exact message and history builder. An empty new section emits no rows.
    run.MODE=('focus',)
    original(model,dict(sessions=inputs['sessions'],new=[]),dict(focus=system),slots,index,manifest)
if __name__=='__main__':
    original=run.work
    run.work=work
    run.subprocess.Popen=bounded.Bounded
    run.cf.ThreadPoolExecutor=bounded.Pool
    run.call=start.call
    print('SCRIPT',run.sha(Path(__file__).read_bytes()),flush=True)
    run.main(int(sys.argv[1]))
