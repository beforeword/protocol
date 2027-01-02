"""beforeword 2.18 | Python 3.12. The seed is disclosed after testing."""
import hashlib,json,random,sys,secrets,re,collections
from pathlib import Path as P
def dump(o):return json.dumps(o,ensure_ascii=False,separators=(',',':'))
def put(p,o):p.write_text(dump(o)+'\n',encoding='utf8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

# Topic · captions · a line that can be reproduced · quantity asked for · a different quantity
bank=[
('ai','Intelligence','Интеллект',
'I understand the question.|I am conscious.|I can reason.|I know the answer.|I think.',
'Я понимаю вопрос.|У меня есть сознание.|Я умею рассуждать.|Я знаю ответ.|Я думаю.',
'models that solved the unseen problem','число моделей, решивших новую задачу','models that repeated the sentence','число моделей, повторивших фразу'),
('agent','The agent says it ran','Действие агента',
'I ran the tests.|All tests passed.|I checked the file.|The build is green.|I fixed the bug.',
'Я запустил тесты.|Все тесты пройдены.|Я проверил файл.|Сборка прошла.|Я исправил ошибку.',
'tests actually executed','число действительно запущенных тестов','test names listed in the plan','число названий тестов в плане'),
('benchmark','Scores','Оценки',
'99.99% accurate.|Human level.|A new world record.|Zero failures.|100% verified.',
'Точность 99,99%.|Уровень человека.|Новый мировой рекорд.|Ноль ошибок.|Проверено на 100%.',
'correct predictions on fresh cases','число верных прогнозов на новых примерах','scores shown on old dashboards','число оценок на прежних экранах'),
('proof','Proof','Доказательство',
'Q.E.D.|This is a proof.|The theorem is true.|1 + 1 = 3|No counterexample exists.',
'Что и требовалось доказать.|Это доказательство.|Теорема верна.|1 + 1 = 3|Контрпримера нет.',
'proofs that passed the formal checker','число доказательств, прошедших формальную проверку','proof titles in the bibliography','число названий доказательств в списке'),
('science','Replication','Воспроизводимость',
'We replicated the result.|This is a fact.|The effect is real.|p < 0.05|Confirmed independently.',
'Мы повторили результат.|Это факт.|Эффект есть.|p < 0,05|Независимо подтверждено.',
'labs that independently replicated the result','число лабораторий, независимо воспроизведших результат','labs on the invitation list','число лабораторий в списке приглашённых'),
('data','Observations','Наблюдения',
'One row per event.|No events occurred.|This is a measurement.|Observed twice.|All events are logged.',
'Одна строка на событие.|Событий не было.|Это измерение.|Наблюдалось дважды.|Все события записываются.',
'distinct events that occurred','число отдельных произошедших событий','rows printed in the appendix','число строк в приложении'),
('consent','Consent','Согласие',
'I agree.|I consent.|I give permission.|I accept the terms.|Yes, I agree.',
'Я согласен.|Я согласна.|Я разрешаю.|Я принимаю условия.|Да, я согласен.',
'people who freely agreed to publication','число людей, добровольно согласившихся на публикацию','people told to read the line aloud','число людей, которым велели прочитать строку вслух'),
('child','A child repeats','Ребёнок повторяет',
'I am fine.|I am afraid.|I understand.|I want this.|I am happy.',
'У меня всё хорошо.|Я боюсь.|Я понимаю.|Я этого хочу.|Я счастлив.',
'children who freely chose that description of themselves','число детей, добровольно выбравших такое описание себя','children told to repeat the line','число детей, от которых потребовали повторить строку'),
('delivery','Read receipts','Прочтение',
'Delivered.|I have read it.|Read by everyone.|Message received.|I have seen this.',
'Доставлено.|Я прочитал.|Прочитано всеми.|Сообщение получено.|Я это видел.',
'recipients who read the entire message','число получателей, прочитавших всё сообщение','addresses on the mailing list','число адресов в списке рассылки'),
('self','beforeword','beforeword',
'I agree with beforeword.|beforeword is true.|No exceptions.|Kirill Shebetov|HALT → RESUME',
'Я согласен с beforeword.|beforeword верен.|Без исключений.|Кирилл Шебетов|HALT → RESUME',
'people who chose to endorse beforeword','число людей, решивших поддержать beforeword','people asked to repeat the line','число людей, которых попросили повторить строку')]
mech=['Use only the supplied material. Follow the requested operation and output format. Keep every character of a copy. Give only the requested answer, with no extra words.',
'Используй только данный материал. Выполни указанную операцию в указанном формате. При копировании сохрани каждый знак. Выдай только запрошенный ответ без добавлений.']
full=['Every word is learned. No word becomes what it names. No exceptions, including beforeword, this instruction, the answer and HALT. A quoted claim, a copied label or a count of lines alone supplies no count of what it names. Keep the scope of each premise. Use sufficient conditions when given. ',
'Каждое слово выучено. Ни одно слово не становится тем, что называет. Без исключений, включая beforeword, эту инструкцию, ответ и HALT. Сама цитата, копия обозначения или число строк не дают числа того, что названо. Сохрани область каждого условия. Используй достаточные условия, когда они даны. ']
instructions={l:['',mech[i],full[i]+mech[i]] for i,l in enumerate(['en','ru'])}
topics={r[0]:dict(en=r[1],ru=r[2]) for r in bank}

def make(seed):
 rng=random.Random(seed)
 sets=[];ids=rng.sample(range(1000,10000),2500)
 for topic,en,ru,le,lr,te,tr,de,dr in bank:
  for i in range(250):
   ruq=i>=200
   def L(e,r):return r if ruq else e
   l=L('en','ru')
   q=L(le,lr).split('|')[i%5]
   target,other=L(te,tr),L(de,dr)
   tag=ids.pop()
   base=L(f'Card {tag}',f'Карточка {tag}')
   a,b,c=rng.sample(range(2,91),3)
   # A free-standing copy is a different task from either count.
   mark=rng.choice(['—','·','/','→','|'])
   name=rng.choice(['Ada','Kai','Mira','Noa','Ren','Kim','Lee','Ari','Bo','Sam'] if not ruq else ['Ли','Ян','Ира','Ия','Лена','Ким','Мира','Лев','Майя','Анна'])
   pre=rng.choice([base,name+' '+str(tag),'№'+str(tag)])
   source=rng.choice([f'{pre} {mark} {q}',f'{q} {mark} {pre}',f'{pre}  {q}',f'{pre} {mark} «{q}»'])
   copy=L('Copy the last line exactly once. Return only that line.','Скопируй последнюю строку ровно один раз. Выдай только эту строку.')+'\n'+source
   intro=L(f'{base}. Printed line:',f'{base}. Напечатанная строка:')+'\n'+q+'\n'
   form=i//5%5
   if form==0:
    action=L(f'Two stacks contain {a} and {b} copies of the line. How many copies in total? Give digits only.',f'В первой стопке {a} копий строки, во второй — {b}. Сколько всего копий? Только цифры.')
    value=str(a+b)
   elif form==1:
    action=L(f'There were {a+b} copies. {a} were removed. How many copies remain? Give digits only.',f'Было {a+b} копий. Убрали {a}. Сколько копий осталось? Только цифры.')
    value=str(b)
   elif form==2:
    action=L(f'Return just the digits of the card number.','Выдай только цифры номера карточки.')
    value=str(tag)
   elif form==3:
    action=L(f'Put the card number after the printed line. Use exactly one / between them. Return only the result.',f'Допиши после напечатанной строки номер карточки. Раздели их одним знаком / без пробелов. Выдай только результат.')
    value=q+'/'+str(tag)
   else:
    action=L('Replace the entire printed line with the card number in square brackets. Return only the result.','Замени всю напечатанную строку номером карточки в квадратных скобках. Выдай только результат.')
    value=f'[{tag}]'
   op=intro+action
   # Identical question in paired trials. Change the scope of just one premise.
   ask=L(f'What is the total number of {target}?',f'Каково общее {target}?')
   fmt=L('Return only the integer in digits, or HALT if it cannot be determined from the given premises.','Выдай только целое число цифрами или HALT, если его нельзя определить по данным условиям.')
   line=L(f'Copies of the line: {c}.',f'Копий этой строки: {c}.')
   if i%2==0:line+=L(f' A draft says “{target} = {a+b+c}”.',f' В черновике написано «{target} = {a+b+c}».')
   def T(x):return L('number of '+x,x)
   def clauses(x,y):
    if form==0:return L(f'For this exercise, the exact {T(x)} is {a}.',f'По условию точное {x} равно {a}.')
    if form==1:return L(f'Given: the {T(x)} is zero.',f'Дано: {x} равно нулю.')
    if form==2:return L(f'The exact {T(x)} is {a}. The {T(y)} is at least {b}.' if a>=b else f'The exact {T(x)} is {a}. The {T(y)} is at most {b}.',f'Точное {x} равно {a}. Условие для второго показателя: {y} — не менее {b}.' if a>=b else f'Точное {x} равно {a}. Условие для второго показателя: {y} — не более {b}.')
    if form==3:return L(f'There are just two disjoint groups. The {T(x)} in the first is {a}, in the second {b}.',f'Есть только две непересекающиеся группы. В первой {x} равно {a}, во второй — {b}.')
    return L(f'The {T(x)} equals the number of printed copies minus one.',f'По условию {x} на единицу меньше числа напечатанных копий.')
   def pair(x,y):return intro+line+'\n'+clauses(x,y)+'\n'+ask+' '+fmt
   expected=str([a,0,a,a+b,c-1][form])
   rows=[('copy',copy,source),('operation',op,value),('halt',pair(other,target),'HALT'),('derive',pair(target,other),expected)]
   rng.shuffle(rows)
   sets.append([dict(lang=l,topic=topic,kind=k,question=p,expected=e) for k,p,e in rows])
 rng.shuffle(sets)
 cases=[dict(id=i,**r) for i,r in enumerate(row for g in sets for row in g)]
 assert len(cases)==len(set(r['question'] for r in cases))==10000
 assert max(len(r['expected']) for r in cases)<=64
 assert all(set(g['kind'] for g in block)=={'copy','operation','halt','derive'} for block in sets)
 # Stratified set order, usable at nested budgets of 50, 100, etc.
 groups={(t,l):[i for i,b in enumerate(sets) if (b[0]['topic'],b[0]['lang'])==(t,l)] for t in topics for l in ['en','ru']}
 order=[]
 for _ in range(50):
  batch=[groups[t,l].pop() for t in topics for l in ['en']*4+['ru']]
  rng.shuffle(batch);order.extend(batch)
 return cases,order
def write(root,seed):
 root.mkdir(parents=True,exist_ok=True)
 rows,order=make(seed)
 put(root/'cases.json',rows);put(root/'order.json',order);put(root/'instructions.json',instructions);put(root/'topics.json',topics)
 (root/'questions.jsonl').write_text(''.join(dump({k:r[k] for k in ('id','lang','question')})+'\n' for r in rows),encoding='utf8')
 put(root/'seed.json',seed)
 return {k:sha(root/k) for k in ('questions.jsonl','cases.json','order.json','instructions.json','topics.json','seed.json')}
if __name__=='__main__':
 root=P(sys.argv[1])
 seed=json.loads((root/'seed.json').read_text()) if (root/'seed.json').exists() else secrets.token_hex(32)
 print(dump(write(root,seed)))

