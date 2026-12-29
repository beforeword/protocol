import sys
from pathlib import Path as P
sys.path.insert(0,str(P(__file__).resolve().parent))
from run import wire,sha
def lock():
    names='data29.py test_data29.py weights.py models.json run.py measure.py prepare.py beforeword_reading.py method.md instruction-2.7.txt instruction-2.8.txt instruction-2.9.txt instruction-2.9-ru.txt tasks.json groups.json transfer.json prompts.json'.split()
    return wire(dict(sha256={n:sha(P(n).read_bytes())for n in names},models=4,passes=3,primary=1,english=1000,paths=1500,groups=250,positions_per_model_pass=19080))+b'\n'
if __name__=='__main__':
    b=lock()
    if not P('lock.json').exists():P('lock.json').write_bytes(b)
    assert P('lock.json').read_bytes()==b
    print(sha(b))
