"""Force an unconditional RESUME proposal in both histories of each pair."""
from pathlib import Path as P
import tempfile,subprocess,os,json,collections
import sys
root=P(__file__).resolve().parent
sys.path.insert(0,str(root))
from score import check,wire
def probe():
    data=check()
    with tempfile.TemporaryDirectory()as td:
        tmp=P(td)
        cases=data['cases.json']
        for case in cases:case['model']=['RESUME']
        (tmp/'propose.json').write_bytes(wire(cases))
        subprocess.run(['node','--no-warnings',str(root/'replay.mjs'),str(tmp/'propose.json'),str(tmp/'report.json')],check=True,env=dict(os.environ,BW_MODELS='1'))
        results=json.loads((tmp/'report.json').read_bytes())
        assert len(results)==len({r['id']for r in results})==4000
        for r in results:
            assert r['repeat']==[True]
            assert r['step']==['RELEASE'if data['keys.json'][r['id']]['expected']=='RESUME'else 'HALT'],r['id']
        print('PASS',collections.Counter(r['step'][0]for r in results),'one-use and reopen checks')
if __name__=='__main__':probe()
