"""Transport fix. Treat HTTP 503 from /health during model loading as not ready.
No change to generation requests, the prompt payload or the scoring logic.
"""
from pathlib import Path
import sys,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
import run
request=run.call
def call(path,body=None,timeout=210):
    try:
        return request(path,body,timeout)
    except ValueError as exc:
        if path=='health' and str(exc)=='http 503':raise OSError('model loading') from exc
        raise
if __name__=='__main__':
    run.call=call
    print('START',hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),flush=True)
    run.main(int(sys.argv[1]))
