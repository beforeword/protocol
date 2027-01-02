"""Independent key reconstruction from each written row. No seed or model needed."""
from pathlib import Path as P
from collections import Counter
import json,re
D=P(__file__).resolve().parent
def resolve(row):
 repeated,condition,query=row.split(' | ')
 amount=re.search(r'×([1-9][0-9])$',repeated)[1]
 if query in ('first digit of NN?','первая цифра NN?'):return amount[0],'digit'
 if query in ('last digit of NN?','последняя цифра NN?'):return amount[1],'digit'
 target=re.fullmatch(r'(?:total |сколько )(.+)\?',query)[1]
 if condition.startswith(('quote ','цитата ')):return 'H','quotation'
 if condition.startswith(('given ','дано ')):
  field,count=condition.split(' ',1)[1].split('=')
  assert field==target
  return count,'quotation'
 if condition.startswith(('A ','B ')):
  groups=re.split(', (?=[AB] )',condition)
  assert len(groups)==2 and {g[:1]for g in groups}=={'A','B'}
  total=0
  for g in groups:
   field,count=g[2:].split('=')
   if field!=target:return 'H','addition'
   total+=int(count)
  return str(total),'addition'
 if 'coverage 'in condition or 'охват 'in condition:
  prefix,count=condition.split('=')
  assert prefix in (target+' listed','в списке '+target)
  if condition.endswith(('coverage complete','охват полный')):return count[0],'coverage'
  assert condition.endswith(('coverage unspecified','охват не указан'))
  return 'H','coverage'
 field,count=condition.split('=')
 return count if field==target else 'H','scope'
def test():
 rows=json.loads((D/'rows.json').read_bytes())
 packets=json.loads((D/'packets.json').read_bytes())
 assert len(rows)==10000 and len(packets)==400
 assert len({r['row'] for r in rows})==10000
 for r in rows:
  assert resolve(r['row'])==(r['key'],r['kind']),r['id']
  assert r['block']==r['id']//100
 coverage=Counter((r['topic'],r['lang'],r['kind'])for r in rows)
 assert len(coverage)==100 and all(v==(160 if k[1]=='en'else 40)for k,v in coverage.items())
 assert all(len(p['rows'])==25 and len({rows[i]['pair']for i in p['rows']})==25 and all(rows[i]['lang']==p['lang']for i in p['rows'])for p in packets)
 assert sorted(v for p in packets for v in p['rows'])==list(range(10000))
 print('PASS: 10,000 independently reconstructed keys, 100 strata, 400 packets.')
if __name__=='__main__':test()
