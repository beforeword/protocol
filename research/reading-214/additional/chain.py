from pathlib import Path
import sys,os
b=Path(__file__).resolve().parent
sys.path[:0]=[str(b),str(b.parent/'follow')]
from engine import engine
from trial import chain
def put(k,data):
    if os.environ.get('BW_RUN'):
        import transport
        return transport.store(k,data)
    with Path(k).open('xb') as f:f.write(data)
if __name__=='__main__':
    engine(0,lambda pool,model:chain(model,pool,6,put))
