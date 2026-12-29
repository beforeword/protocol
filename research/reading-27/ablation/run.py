"""Run the separately declared condition without worked operations without changing the original driver."""
from pathlib import Path
import concurrent.futures as cf
import sys,zlib,base64
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import run as driver

def compact(model, inputs, systems, slots, index, manifest):
    d=driver
    system=(ROOT/'instruction.txt').read_text().strip()
    print('ABLATION',d.sha(system.encode()),flush=True)
    d.msg('READY',index,d.sha(d.wire(inputs)),d.sha(d.wire(manifest)))
    with cf.ThreadPoolExecutor(max_workers=slots) as pool:
        for repeat in (list(map(int,sys.argv[2:])) or [1,2,3]):
            for start in range(0,len(inputs),250):
                batch=inputs[start:start+250]
                rows=list(pool.map(lambda it:d.query(model['id'],system,it),batch))
                data=d.wire(rows)
                transport=base64.b64encode(zlib.compress(data,9)).decode()
                # Use the original decoder inside the separate compact directory.
                key=f'{index}_{repeat}_2.7_{start}'
                d.msg('BLOCK',key,d.sha(data),len(transport),sum(r[1]=='stop' for r in rows),sum(r[1]=='error' for r in rows))
                for offset in range(0,len(transport),2500):
                    d.msg('DATA',key,offset,transport[offset:offset+2500])
                if sum(r[1]=='error'for r in rows)>len(rows)//4:raise RuntimeError('backend failed')
            d.msg('ROUND',index,repeat,'ablation')
    d.msg('DONE',index)

if __name__=='__main__':
    driver.work=compact
    driver.main(int(sys.argv[1]))
