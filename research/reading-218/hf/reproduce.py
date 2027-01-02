"""Run a separate local replay. No private relay or grading key is required."""
import argparse, json, os, sys, zlib
from pathlib import Path
runner=Path(__file__).resolve().parent/'runner'
sys.path.insert(0,str(runner))
import study
from engine import sha

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('index',type=int,choices=(0,4,2))
    parser.add_argument('questions',type=Path)
    parser.add_argument('destination',type=Path)
    parser.add_argument('--mode',type=int,choices=(0,1,2))
    parser.add_argument('--block',type=int,choices=range(10),help='Block of 1000 IDs. Requires --mode.')
    args=parser.parse_args()
    if args.block is not None and args.mode is None:parser.error('Choose --mode with --block')
    raw=args.questions.read_bytes()
    batches=study.blocks(study.parse(raw))
    picks=[bid for bid,(mode,block,_) in enumerate(batches) if (args.mode is None or args.mode==mode) and (args.block is None or args.block==block)]
    plan=json.loads((runner/'lock.json').read_bytes())
    if sha(raw)!=plan['inputs']:raise ValueError('wrong question input digest')
    if sys.flags.optimize:raise ValueError('Disable Python optimization for verification')
    target=args.destination.resolve()
    target.mkdir(exist_ok=False,parents=True)
    out={}
    def store(key,payload):
        with (target/key).open('xb')as f:f.write(payload)
        out[key]=sha(payload)
    os.chdir(target)
    study.run(args.index,raw,store,picks)
    with (target/'receipts.json').open('x')as f:json.dump(out,f,indent=2)
    rows=[]
    for key in out:
        rows.extend(json.loads(row)for row in zlib.decompress((target/key).read_bytes()).splitlines())
    with (target/'responses.jsonl').open('xb')as f:
        for row in sorted(rows,key=lambda r:(r['mode'],r['id'])):f.write(study.wire(row)+b'\n')
if __name__=='__main__':main()
