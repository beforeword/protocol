"""Python 3.10+. Checks all structural rows offline. Optional --inputs folder with wave53.json ... wave67.json."""
from pathlib import Path
import argparse,json,hashlib,itertools
from collections import Counter
here=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--inputs',type=Path)
arg=parser.parse_args()
def load(path):
 with open(path,encoding='utf-8') as f:
  for line in f:yield json.loads(line)
total=0;seen=set()
def need(cond):
 if not cond:raise ValueError('Mismatch at row '+str(total+1))
def h(s):return hashlib.sha256(s.encode()).hexdigest()
for x,y in itertools.zip_longest(load(here/'fragments.jsonl'),load(here/'signs.jsonl')):
 need(x and y)
 k=total%1000
 need(x['index']==y['index']==k and x['wave']==y['wave']==53+total//1000)
 need(x['fragment_sha256']==y['sha256'] and x['locale']==y['locale'])
 need(y['sha256'] not in seen);seen.add(y['sha256'])
 need(y['sha256']!=y['reverseSHA256'])
 seq=y['widths']
 need(x['code_points']==y['scalars']==len(seq))
 need(x['utf8_bytes']==y['bytes']==sum(map(int,seq)))
 need(y['utf16']==len(seq)+seq.count('4'))
 histogram=Counter()
 last=-1
 for scalar,n in y['sortedCounts']:
  need(scalar>last and n>0)
  histogram[str(len(chr(scalar).encode()))]+=n;last=scalar
 need(histogram==Counter(seq) and y['distinct']==len(y['sortedCounts']))
 if arg.inputs:
  if not k:
   rows=json.loads((arg.inputs/('wave'+str(x['wave'])+'.json')).read_text(encoding='utf-8'));need(len(rows)==1000)
  s=rows[k]['text']
  need(h(s)==y['sha256'] and h(s[::-1])==y['reverseSHA256'])
  need(seq==''.join(str(len(i.encode())) for i in s))
  need(sorted([ord(c),n] for c,n in Counter(s).items())==y['sortedCounts'])
 total+=1
need(total==15000)
print(total,'structural checks passed','with source texts' if arg.inputs else 'without source texts')
