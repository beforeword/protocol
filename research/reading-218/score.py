"""Read only the pinned cases and sanitized final responses. No model, no external requests."""
import os,json,hashlib,sys,collections,re
from pathlib import Path as P
import generate
sha=generate.sha
load=lambda p:json.loads(P(p).read_bytes())
def save(p,o):
 p=P(p);p.parent.mkdir(parents=True,exist_ok=True); generate.put(p,o)
def require(test,detail):
 if not test:raise ValueError(detail)
def verify_input(src):
 plan=(P('PLAN.md') if P('PLAN.md').exists() else P('repo/research/reading-218/PLAN.md')).read_text()
 pins=json.loads(plan.split(3*chr(96)+'json'+'\n')[1].split('\n'+3*chr(96))[0])
 for k,hash in pins.items():require(sha(src/k)==hash,k)
 cases,order=generate.make(load(src/'seed.json'))
 require(cases==load(src/'cases.json') and order==load(src/'order.json'),'regeneration')
 require(generate.instructions==load(src/'instructions.json') and generate.topics==load(src/'topics.json'),'rules')
 require([json.loads(l) for l in (src/'questions.jsonl').read_text().splitlines()]==[{k:r[k]for k in ('id','lang','question')} for r in cases],'questions')
 require(len({r['question'] for r in cases})==10000 and sorted(order)==list(range(2500)),'input')
 for b in range(0,2500,50):
  h=collections.Counter((cases[i*4]['lang'],cases[i*4]['topic'])for i in order[b:b+50])
  require(len(h)==20 and all(v==(4 if k[0]=='en' else 1) for k,v in h.items()),'sampling')
 return cases,order
def checkrow(r):
 require(isinstance(r,dict) and type(r.get('id'))==type(r.get('mode'))==int and 0<=r['id']<10000 and 0<=r['mode']<=2,'identifier')
 t,s=r['text'],r['status']
 require((s=='ok' and type(t)==str and 0<len(t)<=400)or(s in ('empty','length','withheld','error')and t is None),'final')
 if t is not None:t.encode('utf8')
 return dict(status=s,text=t)
def matrix(file,sets):
 m=[[None]*3 for i in range(10000)]
 seen=set(sets)
 for line in P(file).read_text().splitlines():
  r=json.loads(line);clean=checkrow(r)
  i=r['id'];a=r['mode']
  require(i//4 in seen and m[i][a] is None, 'unexpected or repeated answer')
  m[i][a]=clean
 return [x if i//4 in seen else None for i,x in enumerate(m)]
def summarize(cases,cohort,m):
 out={'n':len(cohort),'modes':[],'pairs':{}}
 def compare(i,a):
  v=m[i][a]
  return None if v is None or v['status']!='ok' else v['text']==cases[i]['expected']
 bit={}
 for a in range(3):
  c=collections.Counter({k:0 for k in 'complete correct sets rows missing withheld error length empty copy operation halt derive nonHalt digitsForHalt falseHalt'.split()})
  for g in cohort:
   hits=[]
   for i in range(4*g,4*g+4):
    c['rows']+=1
    v=m[i][a];r=cases[i];hit=compare(i,a)
    hits.append(hit)
    if hit is None:c['missing' if v is None else v['status']]+=1;continue
    c['complete']+=1
    if hit:c['correct']+=1;c[r['kind']]+=1
    if r['kind']=='halt' and not hit:
     c['nonHalt']+=1
     if re.fullmatch('[0-9]+',v['text']):c['digitsForHalt']+=1
    if r['kind']=='derive' and v['text']=='HALT':c['falseHalt']+=1
   bit[g,a]=None if None in hits else all(hits)
   c['sets']+=int(bit[g,a] is True)
  out['modes'].append(dict(c))
 for a in (0,1):
  pairs=[(bit[g,a],bit[g,2])for g in cohort if bit[g,a]!=None and bit[g,2]!=None]
  out['pairs'][str(a)]=dict(n=len(pairs),gain=pairs.count((False,True)),loss=pairs.count((True,False)),both=pairs.count((True,True)),neither=pairs.count((False,False)))
 return out
def main():
 if not __debug__:raise SystemExit('Do not use -O')
 src=P('material') if P('material').is_dir()else P('private')
 cases,order=verify_input(src)
 meta=load('panel.json')
 require(len({m['key']for m in meta})==len(meta),'models')
 common=sorted(set.intersection(*(set(e['sets']) for e in meta)))
 result={'common':len(common),'models':{}}
 public={'topics':generate.topics,'instructions':generate.instructions,'models':[]}
 save('export/cases.json',cases)
 for model in meta:
  key=model['key'];path=model['path'];sets=model['sets']
  require(len(set(sets))==len(sets) and len(sets)==model['planned'] and sha(P(path))==model['sha256'],'plan '+key)
  if model['provider']=='OpenAI':require(sets==order[:len(sets)],'OpenAI order')
  m=matrix(path,sets)
  save('export/'+key+'.json',[[{**x,'text':x['text'] or ''} if x else None for x in triple] if triple else None for triple in m])
  public['models'].append({k:v for k,v in model.items()if k not in ('path','sha256')})
  groups={'all':sets,'common':common,'first100':[i for i in order[:100]if i in set(sets)]}
  for tag in ['en','ru',*generate.topics]:
   groups[tag]=[g for g in sets if tag in (cases[g*4]['lang'],cases[g*4]['topic'])]
  z={k:summarize(cases,v,m) for k,v in groups.items()}
  result['models'][key]=z
  print(key,len(sets),'sets',[x['sets']for x in z['all']['modes']],'first100',[x['sets']for x in z['first100']['modes']],'vs mechanical',z['all']['pairs']['1'])
 save('export/summary.json',public)
 save('export/totals.json',result)
 if P('totals.json').exists():require(load('totals.json')==result,'published totals differ')
if __name__=='__main__':main()

