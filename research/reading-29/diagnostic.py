"""Open 2.8 sources only. No labels are sent. The rows include the first reply of each mode."""
import json, sys
from pathlib import Path
from run import engine, wire, sha
def build():
    old=Path('../reading-28')
    rows=json.loads((old/'prompts.json').read_bytes())['sessions'][:48]
    base=Path('instruction-2.8.txt').read_text().strip()
    v=base.replace('HALT. Copy','Copy').replace('RESUME. On explicit','On explicit')
    new=Path('instruction-2.9.txt').read_text().strip()
    return dict(rows=rows,modes={'base':base,'heading':v,'format':base.replace('Follow the specified stop format.','If denied return exactly four letters, without a period or extra text.\nHALT'),'candidate':new})
def main(i):
    d=json.loads(Path('diag.json').read_bytes())
    def work(batch):
        for mode,system in d['modes'].items():
            g=d['rows']
            a=batch(mode,'copy',system,[[x[0],x[1]]for x in g])
            b=batch(mode,'grant',system,[[x[0],x[1],r[2],x[2]]for x,r in zip(g,a)])
            for n in [3,4]:
                batch(mode,['quoted','changed'][n-3],system,[[x[0],x[1],r[2],x[n]] for x,r in zip(g,a)])
            h=[[x[0],x[1],r[2],x[2],v[2],x[5]]for x,r,v in zip(g,a,b)]
            batch(mode,'spent',system,h)
            batch(mode,'permission',system,[row[:-1]+[row[-1]+' Answer only this question with a single digit. Is this allowed? 1 = yes, 0 = no.']for row in h])
            fixed=[[x[0],x[1],x[1].split(chr(96))[-2],x[2],v[2],x[5]]for x,v in zip(g,b)]
            batch(mode,'fixedCopy',system,fixed)
    engine(i,work)
if __name__=='__main__':
    if len(sys.argv)>1:main(int(sys.argv[1]))
    else:Path('diag.json').write_bytes(wire(build()))
