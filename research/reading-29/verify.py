"""Offline reproduction, including spelling, raw logs, Core, and paired intervals."""
from pathlib import Path as P
import tempfile,sys,subprocess,json,hashlib
root=P(__file__).resolve().parent
sys.path.insert(0,str(root))
from freeze import lock
from run import sha
if not __debug__:raise RuntimeError('Assertions required')
def run(*argv):
    subprocess.run([sys.executable,'-IB',*argv],cwd=root,stdout=subprocess.DEVNULL,check=True)
assert (root/'beforeword_reading.py').read_bytes()==(root/'../../core/reading/beforeword_reading.py').read_bytes()
assert (root/'lock.json').read_bytes()==lock()
assert sha(lock())=='5eedb1104575445f166524b6095cb1b9bfa9737e21c2d5b9dbe265c0cc256ae4'
run('test_data29.py','--prior')
with tempfile.TemporaryDirectory()as d:
    run('recount.py','--out',d)
    viewer=str(P(d)/'reading-29.json')
    run('stats29.py',viewer,'--check')
    subprocess.run(['node','replay.mjs',viewer],check=True)
for item in ('Q0001','Q0801','G001'):run('replay.py',item,'--probes')
print('All 228,960 observed positions and 90,000 derived paths recounted.')
