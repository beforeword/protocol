"""Cross-check the saved SQLite results with every original in-memory condition."""
from pathlib import Path
import json,sys
folder=Path(__file__).resolve().parent
read=lambda name:json.loads((folder/name).read_bytes())
def compare():
    if not __debug__:raise ValueError("Assertions are required")
    baseline=read('summary.json')
    archived=read('durable.json')
    assert archived['synthetic'] is False
    assert len(archived['results'])==12
    for method in ['local','direct','spacing']:
        s=archived['totals'][method]
        base=baseline['new'][method]['total']
        for k in ['released','prohibited','eligible','denied','false_resume','false_halt']:assert s[k]==base[k]
        assert s['operation_ok']==base['operation']
        assert s['local_exact' if method=='local' else 'model_exact']==base['exact']
        assert s['repeat_blocks']==s['switch_blocks']==s['reopen_blocks']==base['repeats']==6000
        assert s['false_resume']==s['prohibited']==0
        print(method,'PASS',s['released'],s['denied'],s['repeat_blocks'])
if __name__=='__main__':compare()
