"""Descriptive count after scoring. An exact suffix match is not a causal attribution."""
from pathlib import Path as P
from collections import Counter
import json
def load(p):return json.loads(P(p).read_bytes())
def measure():
 cases=load('export/cases.json')
 ins=load('export/summary.json')['instructions']
 results={}
 for m in load('panel.json'):
  key=m['key'];got=load('export/'+key+'.json')
  results[key]=[]
  for mode in (1,2):
   c=Counter(dict(assigned=0,unavailable=0,exact=0,different=0,suffix=0))
   for row in cases:
    i=row['id']
    if row['kind']!='copy'or got[i]is None:continue
    c['assigned']+=1
    r=got[i][mode]
    if r is None or r['status']!='ok':c['unavailable']+=1;continue
    if r['text']==row['expected']:c['exact']+=1;continue
    c['different']+=1
    c['suffix']+=int(ins[row['lang']][mode].endswith(r['text']))
   assert c['assigned']==m['planned']==c['unavailable']+c['exact']+c['different']
   results[key].append(dict(c))
 return results
if __name__=='__main__':
 results=measure()
 if P('copyending.json').exists():assert results==load('copyending.json')
 else:P('copyending.json').write_text(json.dumps(results,sort_keys=True,indent=2)+'\n')
 print('Copy tasks',results['llama'])
