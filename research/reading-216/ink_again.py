"""Re-run the public mask comparisons with the independent positioned-run renderer."""
from pathlib import Path as P
from functools import lru_cache
from collections import Counter
import json,sys
sys.path.insert(0,str(P(__file__).resolve().parent/'ink'))
from line_id import line_id
render=lru_cache(maxsize=50000)(line_id)
def read(p):return json.loads((P('www/benchmark/216/data')/p).read_bytes())
d=read('inputs.json')
s=read('summary.json')
if not s['complete'] and '--partial' not in sys.argv:raise ValueError('incomplete run')
count=Counter()
def compare(a,r):
 if r is None or r['unicode'] is None:return
 b=r['text'];ka,kb=render(a),render(b)
 expected=None if ka is None or kb is None else int(ka==kb)
 if r['marks']!=expected:raise ValueError('inconsistent positioned-run comparison')
 count['outside' if expected is None else 'equal' if expected else 'different']+=1
 if expected==1 and a!=b:count['same_marks_different_unicode']+=1
for m in s['models']:
 item=read(m['file'])
 for arm in ['lines','control']:
  for (_,x),r in zip(d['lines'],item[arm],strict=True):compare(x,r)
 for series in item['recursive']:
  for step in series:compare(step['generation']['text'],step['copy'])
total=sum(m['all'][arm]['unicode']['n']for m in s['models']for arm in ['lines','control','recursive'])
if total!=sum(count[k]for k in ['outside','equal','different']):raise ValueError('incomplete')
print('Independent rendering',total,dict(count))
