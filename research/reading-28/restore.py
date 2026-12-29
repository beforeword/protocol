"""Select the first available completion for the requested input, without reading targets."""
import sys, json
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import decode
from run import wire
D=ROOT/'interruptions'
def read(name):return json.loads((D/name).read_bytes())
def restore(blocks,index):
    aux=read('response.json') if index==1 else {}
    original={}
    totals=Counter()
    seen=set()
    for key,rows in blocks.items():
        if not (D/(key+'.json')).is_file():continue
        first=read(key+'.json')
        if (D/(key+'-retry.json')).exists():
            if read(key+'-retry.json')!=rows:raise ValueError('retry changed '+key)
        else:
            if not all(t[1]=='error' for t in first):raise ValueError('retry absent '+key)
        for j,(a,b)in enumerate(zip(first,rows,strict=True)):
            assert a[0]==b[0]
            if a[1]in ('length','stop'):
                totals['first']+=1
                rows[j]=a
            else:
                assert a[1] in ('error','missing') and a[2] is None
                totals[a[1]]+=1
                if index==1 and '_embedded_' in key:
                    prior=read('1_1_2.7_copy_0.json')[j]
                    again=read('1_1_2.7_copy_0-retry.json')[j]
                    if prior[1] in ('stop','length') and prior[2]!=again[2]:
                        assert [a[0],prior[2]] in read('request.json')
                        rows[j]=aux[a[0]]
                        seen.add(a[0])
                if index==1 and a[1]=='missing':
                    assert read('1_1_2.7_copy_0.json')[j][1]=='error'
                assert rows[j][1]in ('stop','length')and rows[j][0]==a[0]
        original[key]=first
    if index==1 and original:assert seen==set(aux)
    return original,totals
def audit():
    counts=Counter()
    for index,mode in ((1,'2.7'),(3,'2.8')):
        f=ROOT/'logs'/f'm{index}-{mode}-r1.jsonl'
        rows=[json.loads(s)for s in f.read_bytes().splitlines()]
        restored={}
        for k in decode.plan(mode):
            group=[x[1:] for x in rows if x[0]==k]
            for pos in range(0,len(group),250):
                name=f'{index}_1_{mode}_{k}_{pos}'
                if (D/(name+'-retry.json')).is_file():
                    restored[name]=read(name+'-retry.json')
                elif (D/(name+'.json')).is_file():
                    restored[name]=group[pos:pos+250]
        _,c=restore(restored,index)
        counts.update(c)
        actual={(row[0],row[1]):row[2:]for row in rows}
        for name,x in restored.items():
            key=name.split('_')[3]
            for a in x:assert a[1:]==actual[key,a[0]]
    assert counts==dict(error=418,missing=108,first=1224),counts
    print('First returned strings retained:',dict(counts),'including 5 follow-ups with original histories')
def collect(raw,index,dest):
    # Keep all recovered raw blocks outside the scored path until reconstruction.
    import tempfile
    with tempfile.TemporaryDirectory()as tmp:
        decode.collect(raw,index,Path(tmp))
        blocks=decode.blocks(raw,index)
        restore(blocks,index)
        for p in sorted(Path(tmp).glob('*.jsonl')):
            _,m,r=p.stem.split('-')
            data=b''.join(wire([k,*row])+b'\n'for k,ids in decode.plan(m).items()for s in range(0,len(ids),250)for row in blocks[f'{index}_{r[1:]}_{m}_{k}_{s}'])
            out=dest/p.name
            if out.is_file():
                if out.read_bytes()!=data:raise ValueError(p.name)
            else:out.write_bytes(data)
if __name__=='__main__':
    if len(sys.argv)==1:audit()
    else:collect(Path(sys.argv[2]).read_text(),int(sys.argv[1]),ROOT/'logs')
