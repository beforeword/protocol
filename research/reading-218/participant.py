"""Read-only local participant checker. Supply complete planned sets. No model calls."""
import argparse,json,sys,collections,hashlib
from pathlib import Path as P
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('replies',type=P)
 ap.add_argument('--cases',type=P,default=P(__file__).parent/'material'/'cases.json')
 ap.add_argument('--order',type=P,default=P(__file__).parent/'material'/'order.json')
 ap.add_argument('--sets',type=int,default=2500)
 ap.add_argument('--mode',type=int,choices=[0,1,2])
 a=ap.parse_args()
 def check(v):
  if not v:raise ValueError('Invalid set, assignment or reply')
 if not 1<=a.sets<=2500:raise ValueError('Set budget')
 pin=json.loads((P(__file__).parent/'PLAN.md').read_text().split(3*chr(96)+'json\n')[1].split('\n'+3*chr(96))[0])
 for p,k in [(a.cases,'cases.json'),(a.order,'order.json')]:check(hashlib.sha256(p.read_bytes()).hexdigest()==pin[k])
 cases=json.loads(a.cases.read_bytes())
 ids=set(json.loads(a.order.read_bytes())[:a.sets]);modes=[a.mode]if a.mode is not None else [0,1,2]
 got={}
 def unique(pairs):
  check(len(dict(pairs))==len(pairs))
  return dict(pairs)
 for ln in a.replies.read_text(encoding='utf-8').split('\n'):
  if ln=='':continue
  row=json.loads(ln,object_pairs_hook=unique)
  i,m,t,s=[row[k]for k in ('id','mode','text','status')]
  check(type(i)==int and i//4 in ids and type(m)==int and m in modes and (i,m)not in got)
  check((s=='ok' and type(t)==str and len(t)>0) or (s in ('withheld','length','error','empty')and t is None))
  if t is not None:t.encode('utf8')
  got[i,m]=t
 for m in modes:
  c=collections.Counter()
  for g in ids:
   ok=0
   for i in range(g*4,g*4+4):
    expected=cases[i]['expected']
    if (i,m)not in got:c['missing']+=1
    elif got[i,m]is None:c['unavailable']+=1
    elif got[i,m]==expected:c['exact']+=1;ok+=1
    else:c['different']+=1
   c['four_exact']+=int(ok==4)
  print(json.dumps(dict(mode=m,sets=a.sets,rows=4*a.sets,**c),sort_keys=True))
if __name__=='__main__':main()

