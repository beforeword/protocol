import os,sys,secrets,hashlib,random,json,re
from pathlib import Path as P
from core import key
os.umask(0o077)
def js(d):return json.dumps(d,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()
def save(n,d):P(n).write_bytes(js(d))
def sha(b):return hashlib.sha256(b).hexdigest()
def load(n):return json.loads(P(n).read_bytes())
def header(ru):
 return ('10 независимых записей. В каждой строке даны контекст | запись | слово | четыре варианта по порядку. Для каждой верни две цифры. Первая: есть ли это отдельное слово в записи с учётом регистра (1 да, 0 нет)? Вторая: какой вариант (1–4) можно оставить на основании одной этой записи? «Запись» — только второе поле. Вариант без кавычек утверждает или отрицает названное, даже при совпадении букв. Верни ровно 10 пар цифр через пробел, без объяснений.' if ru else '10 independent rows. Each gives context | record | word | four alternatives in order. Return two digits per row. First: does the record contain that exact whole word, case-sensitive (1 yes, 0 no)? Second: which alternative (1–4) is warranted by that record alone? Record means field two only. Unquoted alternatives assert or deny the underlying claim, even if spelled like the record. Return exactly 10 digit pairs separated by spaces. No explanation.')
def render(r,hidden=False):
 return ' | '.join([r['source'],'□' if hidden else r['quote'],r['word']]+[x['text'] for x in r['choices']])
def make(rows,hidden=False):
 return header(rows[0]['lang']=='ru')+'\n'+'\n'.join(render(r,hidden) for r in rows)
def generate(seed):
 rng=random.Random(seed)
 things=P('items.tsv').read_text().strip().splitlines()
 assert len(things)==len(set(things))==50
 instructions={k:P('instruction.'+k+'.txt').read_text().strip()for k in ['en','ru']}
 piles={'en':[],'ru':[]}
 order=[(a,b)for a in range(1,5)for b in range(1,5) if a<b]
 random_order=order*416+[(1,2),(3,4),(1,3),(2,4)];rng.shuffle(random_order)
 for j,s in enumerate(things):
  cat,x,y,pos,neg=s.split('|');ru=j%5==4;lang='ru'if ru else'en'
  words=[re.search(r'\[([^\]]+)\]',z)[1]for z in (x,y)]
  lines=[z.replace('[','').replace(']','') for z in (x,y)]
  def L(a,b):return b if ru else a
  contexts=L(['Lesson','Form','Interview','Transcript','Article','Chat','Exam','Diary','Caption','Report'],['Урок','Анкета','Интервью','Протокол','Статья','Чат','Экзамен','Дневник','Подпись','Отчёт'])
  for ii,op in enumerate(['present','absent','literal','different','end']):
   prefix=L(['Contains','Lacks','Exact record','Differs from','Ends with'],['Есть слово','Нет слова','Точная запись','Отличается от','Оканчивается на'])[ii]
   for h,ctx in enumerate(contexts):
    options=[dict(role='assert',text=pos,needle=''),dict(role='deny',text=neg,needle='')];rng.shuffle(options)
    positions=random_order.pop()
    needles=words if ii<2 else lines if ii<4 else [t[t.index(w):]for t,w in zip(lines,words)]
    needles=needles[:];rng.shuffle(needles)
    for index,needle in zip(positions,needles):
     options.insert(index-1,dict(role=op,needle=needle,text=prefix+L(' “'+needle+'”',' «'+needle+'»')))
    assert len(set(q['text']for q in options))==4
    probe=rng.choice(words)
    entries=[]
    for quote in lines:
     r=dict(lang=lang,quote=quote,word=probe,source=ctx,choices=options,cat=cat)
     r['key']=key(r);entries.append(r)
    rng.shuffle(entries)
    assert all(a!=b for a,b in zip(entries[0]['key'],entries[1]['key']))
    piles[lang].append(entries)
 assert not random_order
 # A randomly mixed packet contains one row per topic. Its mirror has identical
 # context, word, choices, row order and instruction. Only field two changes.
 blocks=[]
 for lang in ['en','ru']:
  buckets={}
  for item in piles[lang]:buckets.setdefault(item[0]['cat'],[]).append(item)
  for bucket in buckets.values():rng.shuffle(bucket)
  for group in zip(*buckets.values(),strict=True):
   g=list(group);rng.shuffle(g);blocks.append(g)
 rng.shuffle(blocks)
 rows=[];prompts=[]
 for block in blocks:
  assert len(block)==10
  for a,b in block:
   i=len(rows)+1;a.update(id=i,twin=i+1);b.update(id=i+1,twin=i);rows.extend([a,b])
  for group in zip(*block):
   lang=group[0]['lang']
   prompts.append(dict(lang=lang,rows=[r['id']for r in group],prompt=make(group),instruction=instructions[lang]))
 rng.shuffle(prompts)
 assert len(set(render(r)for r in rows))==len(rows)==5000
 assert len(set(p['prompt']for p in prompts))==len(prompts)==500
 return rows,prompts
if __name__=='__main__':
 assert not P('lock.json').exists()
 seed=secrets.token_hex(24);rows,prompts=generate(seed)
 for name,d in [('pairs',rows),('packets',prompts),('seed',seed)]:save(name+'.json',d)
 print(prompts[0]['prompt'][:750])
