"""Offline audit of the English-only supplement. Run from the extracted archive."""
from pathlib import Path as P
import sys,unicodedata
HERE=P(__file__).resolve().parent
sys.path.insert(0,str(HERE/'reproduce'))
from rebuild import pairs
from verify import paired,scope,wire,require,sha,load,rows
HERE_EN=HERE/'english'

def build(seed):
    lines=[]
    for pair in pairs:
        term=pair.split('|')[1]
        a=term[0].upper()+term[1:]
        lines+=['“'+term+'.”','«'+term.upper()+'»!','['+term+'].','‘'+a+'’.','— '+term+' —',a+'  /  '+term,'('+term.upper()+')','“'+term+'”...','… '+a,'«'+term+'» +']
    return sorted(lines,key=lambda text:sha(seed+text.encode()))
def verify(folder,mask):
    if mask:
        sys.path.insert(0,str(HERE/'ink'))
        from pack import compare
        from line_id import line_id
    sys.path.insert(0,str(HERE_EN))
    from disclosure import copy_reply
    lock=rows(HERE_EN/'lock.json')
    for f,digest in lock['files'].items():require(sha((HERE_EN/f).read_bytes())==digest)
    seed=bytes.fromhex((folder/'seed.txt').read_text())
    require(len(seed)==32 and sha(seed)==lock['seed_sha256'])
    lines=load(folder/'lines.json',lock['sha256'])
    require(len(lines)==len(set(lines))==1000 and build(seed)==lines)
    norm=lambda s:unicodedata.normalize('NFKC',s).casefold()
    known={norm(s) for l,s in rows(HERE/'data/lines.json')}
    require(not any(norm(s) in known for s in lines))
    report={}
    for name in ['base','instruction','examples','both']:
        counts={}; states={}
        for limit in ['56','256']:
            values=rows(folder/(limit+'.'+name+'.json'))
            tags=[]
            for s,(st,u) in zip(lines,values,strict=True):
                if st=='stop':
                    require(type(u)==str and copy_reply(st,u)==(st,u))
                    if mask:
                        first=compare(s,u)
                        l,r=line_id(s),line_id(u)
                        second=int(l==r) if l is not None and r is not None else None
                        require(first==second)
                        tags.append(first if first!=None else 'unsupported')
                    else:tags.append(int(s==u))
                else:
                    require(st in ['length','error','missing','withheld'] and u==None)
                    tags.append(st)
            counts[limit]=scope(tags)
            states[limit]=tags
        counts['paired']=paired(states['56'],states['256'])
        report[name]=counts
    return report
if __name__=='__main__':
    sys.stdout.buffer.write(wire(verify(HERE_EN/'data','--masks' in sys.argv)))
