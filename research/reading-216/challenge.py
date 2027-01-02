"""Build the literal panel replay inside a prepared CUDA image with llama-server in /app.
No launch without a model index and --run. This command downloads large checkpoints.
"""
import argparse,json,sys
from pathlib import Path
parser=argparse.ArgumentParser()
parser.add_argument('index',type=int,choices=(0,1,2,4,5))
parser.add_argument('--run',action='store_true')
parser.add_argument('--out',type=Path)
args=parser.parse_args()
model=json.load(open('trial/panel.json'))[args.index]
print(model['id'],model['size'],'bytes of weights, up to 13,600 study requests')
if args.run:
 if args.out is None:parser.error('Set --out to a NEW directory for your run.')
 if not Path('/app/llama-server').is_file():parser.error('Prepare llama-server in the study image before starting.')
 args.out.mkdir(parents=True,exist_ok=False)
 from trial.study import run
 def save(name,blob):
  with (args.out/name).open('xb')as f:f.write(blob)
 run(args.index,Path('inputs.json').read_bytes(),save)
