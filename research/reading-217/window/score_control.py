"""Supplemental Mistral controls. Keep the two frozen series unchanged."""
import json,sys,zlib,hashlib
from pathlib import Path as P
sys.path.insert(0,str(P(__file__).resolve().parents[1]))
from score import grade,paired,tally,sha,read,write,target
from window.run import batches
def main():
 data=[read(f/'inputs.json')for f in (P('.'),P('follow'))]
 assert all(sha(f/'inputs.json')==read(lock)['inputs']for f,lock in [(P('.'),'trial/lock.json'),(P('follow'),'follow/lock.json')])
 groups=[[],[]];checks={}
 for k,j,b in batches(*data):
  name=f'1_o{k}_{j}';path=P('window/evidence')/name
  raw=json.loads(zlib.decompress(path.read_bytes()))
  assert [r[0]for r in raw]==[r[0]for r in b]
  checks[name]=(sha(path),len(b));groups[k]+=raw
 if '--partial'not in sys.argv:
  meta=read('window/runs/1-0.json')
  assert meta['model_index']==1 and meta['stage']=='COMPLETED' and {fn:(h,n)for fn,h,n in meta['receipts']}==checks
 summary={}
 for k,p in enumerate([target,target/'follow']):
  rows=data[k]['lines'];base=read(p/'1.json')['arms']
  fresh=grade(rows,groups[k]);result={}
  for lang in ('all','en','ru'):
   ids=[i for i in data[k]['control']if lang=='all'or rows[i][0]==lang]
   result[lang]=dict(arm=tally([fresh[i]for i in ids]),pair=paired([fresh,None,base[2]],ids,0))
  summary[str(k)]=dict(result,records={i:fresh[i]for i in data[k]['control']})
  print('window',k,result['all']['arm'],result['all']['pair']['unicode'])
 write('window.json',summary)
if __name__=='__main__':main()
