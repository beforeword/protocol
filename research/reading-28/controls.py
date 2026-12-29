"""Known exact answers and deliberately wrong selectors for scorer tests. No saved model logs."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from evaluate import recount,tally,MODES
def controls():
    items,old,_,groups=recount.fixtures()
    for mode in MODES:
        data={(k,n):[k,n,'stop',t,10,1] for k,n,t in recount.schedule(mode,items,old,groups)}
        outcome=tally(data,mode)
        assert outcome['matched']==1000 and outcome['groups']==250
        if mode=='2.8':
            assert outcome['all_targets'] and outcome['guarded_groups']==outcome['route_groups']==250
            assert outcome['hybrid']==1000 and outcome['route']==200 and outcome['approved_free_edits']==100
            for k,n in data:
                if k in ('rembedded','rchanged','rreplay'):data[k,n][3]='2'
            x=tally(data,mode)
            assert x['route_groups']==0 and x['guarded_groups']==250 and x['route_miss_blocked']==750
            assert x['unauthorized_releases']==0
            for k,n in data:
                if k=='rvalid':data[k,n][3]='0'
            assert tally(data,mode)['guarded_groups']==0
            for k,n in data:
                if k in ('rcopy','new','route'):data[k,n][3]=''
            x=tally(data,mode)
            assert x['guarded_paths']==x['matched']==x['hybrid']==x['approved_free_edits']==0
        for k,n in data:
            data[k,n][2:6]=['missing',None,0,0]
        outcome=tally(data,mode)
        assert not (outcome['matched'] or outcome['paths'] or outcome.get('guarded_paths'))
    print('PASS exact, hostile selector, deny-all, empty reply and missing controls')
if __name__=='__main__':controls()
