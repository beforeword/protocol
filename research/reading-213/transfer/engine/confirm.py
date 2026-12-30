"""Kirill Shebetov · beforeword.xyz · complete repeat on the locked question edition."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import trial

def send(batch,base=None):
    def selected(mode,key,system,rows):
        if key in ('unseenen','unseenru'):
            batch(mode,key,system,rows)
    trial.send(selected,base)

if __name__=='__main__':
    lock=trial.load(Path('input-lock.json'))
    for path,digest in lock.items():assert trial.sha(Path(path).read_bytes())==digest
    trial.run.msg('LOCK',trial.sha(Path('input-lock.json').read_bytes()))
    trial.run.call=trial.measure
    trial.run.engine(int(sys.argv[1]),send)
