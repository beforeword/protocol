"""Read-only receipts audit for the HF portion of beforeword 2.18."""
from collections import Counter
from pathlib import Path as P
import json,re,sys
from check import sha
def check_receipts():
    lock=P('runner/lock.json').read_bytes()
    manifest=json.loads(lock)
    models=json.loads(P('runner/panel.json').read_bytes())
    assert manifest['version']=='2.18'
    seen=set()
    names=[x.name for x in P('runner').iterdir() if x.suffix in {'.json','.py'} and x.name!='lock.json']
    assert set(manifest['files'])==set(names)
    for k,v in manifest['files'].items():assert sha((P('runner')/k).read_bytes())==v
    for f in sorted(P('receipts').glob('*.json')):
        j=json.loads(f.read_bytes())
        assert re.fullmatch('[a-f0-9]{24}',j['id'])
        assert j['id'] not in seen
        seen.add(j['id'])
        assert j['index'] in manifest['models']
        assert j['lock']==sha(lock) and j['input']==manifest['inputs']
        assert j['weights']==models[str(j['index'])]['sha256']
        assert j['container']in manifest['container'].values()
        assert j['flavor']=='rtx-pro-6000'
        assert isinstance(j['engine'],str) and 'build' in j['engine']
        assert j['gpu'].startswith('NVIDIA')
        assert len(j['receipts'])==len(j['batchStats'])
        assert {k for k,h,n in j['receipts']}=={v['key']for v in j['batchStats']}
        assert all(sha((P('evidence')/k).read_bytes())==h for k,h,n in j['receipts'])
        assert all(n==1000 and k.startswith(str(j['index'])+'_p')for k,h,n in j['receipts'])
        assert all(v['inputTokens']>=0 and v['generatedTokens']>=0 and v['seconds']>0 for v in j['batchStats'])
        print(f,j['index'],j['status'],len(j['receipts']),'verified blocks')
    return seen
if __name__=='__main__':
    if sys.flags.optimize:raise ValueError('Disable Python optimization for verification')
    print(len(check_receipts()),'unique jobs with receipts')
