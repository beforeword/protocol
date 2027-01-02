# One weight load for the Qwen4 chain and disjoint tail of the copy study.
import sys,os
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent/'shapes'),str(here.parent/'follow')]
import pairs,trial,engine
if __name__=='__main__':
    index,first,last=map(int,sys.argv[1:])
    assert index==5 and 0<=first<last<=30
    if os.environ.get('BW_RUN'):
        import transport
        get,put=transport.source,transport.store
    else:
        def get():return Path('lines.json').read_bytes()
        def put(key,b):
            with Path(key).open('xb')as f:f.write(b)
    def combined(idx,worker):
        def both(pool,name):
            trial.chain(name,pool,idx,put)
            worker(pool,name)
        engine.engine(idx,both)
    pairs.engine=combined
    pairs.run(index,get(),put,first,last)
