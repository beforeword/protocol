"""Descriptive breakdown of paired losses, after scoring. No regrading."""
from pathlib import Path as P
from collections import Counter
import json
def load(p):return json.loads(P(p).read_bytes())
def losses():
 cases=load('export/cases.json')
 res=load('export/totals.json')
 results={}
 for model in load('panel.json'):
  key=model['key']
  got=load('export/'+key+'.json')
  def check(i,mode):return got[i][mode]['text']==cases[i]['expected']
  patterns=Counter()
  for g in model['sets']:
   rows=range(4*g,4*g+4)
   if any(got[i][mode] is None or got[i][mode]['status']!='ok'for i in rows for mode in (1,2)):continue
   if not all(check(i,1) for i in rows):continue
   diff=sorted(cases[i]['kind'] for i in rows if not check(i,2))
   if diff:patterns['+'.join(diff)]+=1
  assert sum(patterns.values())==res['models'][key]['all']['pairs']['1']['loss']
  results[key]=dict(sorted(patterns.items()))
 return results
if __name__=='__main__':
 results=losses()
 if P('differences.json').exists():assert results==load('differences.json')
 else:P('differences.json').write_text(json.dumps(results,sort_keys=True,indent=2)+'\n')
 print('Losses by task',results)
