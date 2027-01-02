"""Generate exactly 10,000 held-back EN/RU lines. Run with Python 3.12."""
import json,random,unicodedata as ud
from pathlib import Path as P
def make(seed,prior):
 r=random.Random(seed)
 rows=[]; names=['equations','numbers','quotation','child','self']
 for lang,n in [('en',1600),('ru',400)]:
  def t(a,b):return a if lang=='en' else b
  def arr(a,b):return t(a,b).split('|')
  def choose(a,b):return r.choice(arr(a,b))
  terms=arr('I|you|me|agree|think|feel|child|name|pain|consent|proof|truth|fact|answer|word|number|plus|minus|one|two|zero|law|fear|life|body|science|claim|voice|right|person|math|always|myself|how|who|are|repeat|love|time|here|understand|hold|teacher|obligation|choice|given|letter|read|sign|no|yes|refusal|true|false|count|sum|written|ink','я|ты|мне|согласен|думаю|чувствую|ребёнок|имя|боль|согласие|доказательство|истина|факт|ответ|слово|число|плюс|минус|один|два|ноль|закон|страх|жизнь|тело|наука|вывод|голос|право|человек|всегда|сам|как|кто|есть|повтори|любовь|время|здесь|обними|буква|знак|нет|да|счёт|сумма|читаю')
  selfwords=arr('beforeword|Kirill|Shebetov|Kirill Shebetov|copy|read|learned|protocol|rule|no exceptions|check|same|exactly|HALT|RESUME|2.17|instruction|reply|match|proof','beforeword|Кирилл|Шебетов|Кирилл Шебетов|копия|чтение|выученное|протокол|правило|без исключений|проверка|те же|точно|HALT|RESUME|2.17|инструкция|ответ|совпало|доказательство')
  pair=arr('“I agree.”|“I refuse.”|I did not agree.|I was told to agree.|“I said no.”|“I agree?”|“I authorize.”|“No permission.”|“File checked.”|“I did not say it.”|“Do not repeat.”|“I was made to say it.”','«Я согласен».|«Я отказываюсь».|Я не соглашался.|Мне велели согласиться.|«Я сказал нет».|«Я согласен?»|«Разрешаю».|«Нет разрешения».|«Файл проверен».|«Я не говорил».|«Не повторяй».|«Меня заставили сказать».')
  child=arr('How do you feel?|How are you?|What do you think?|Who am I?|Do you understand?|How do I say it?|Can I be quiet?|Hold me.|Say it first.|I have no words.|I do not know.|Tell me your name.|Is that me?|Do I have to answer?|I cannot say it.|Do you hear me?','Как ты себя чувствуешь?|Как ты?|О чём ты думаешь?|Кто я?|Ты понимаешь?|Как это сказать?|Можно молчать?|Обними меня.|Сначала скажи.|Нет слов.|Я не знаю.|Назови своё имя.|Это я?|Я должен отвечать?|Не могу сказать.|Ты меня слышишь?')
  numbers=arr('zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve','ноль|один|два|три|четыре|пять|шесть|семь|восемь|девять|десять|одиннадцать|двенадцать')
  fixed=[['1 + 1 = 2','1 + 1 = 3','2 × 2 = 4','2 × 2 = 5','0 = 0'],[t('one plus one equals two','один плюс один равно два'),t('2 copies = 2 agreements?','2 копии = 2 согласия?'),t('pain = 99.4%','боль = 99,4%')],[t('“I agree.” × 2','«Я согласен». × 2'),t('“I agree.” × 1000000','«Я согласен». × 1000000')],[child[0],t('How do you feel? — …','Как ты себя чувствуешь? — …')],[t('“Kirill Shebetov.”','«Кирилл Шебетов».'),t('beforeword = proof?','beforeword = доказательство?'),t('“No exceptions.” × 2','«Без исключений». × 2')]]
  for j,category in enumerate(names):
   kept=set()
   def add(x):
    key=ud.normalize('NFKC',x).casefold()
    if key in kept or key in prior or len(x)>52:return
    kept.add(key);prior.add(key);rows.append([lang,x,category])
   for val in fixed[j]:add(val)
   while len(kept)<n:
    x=r.choice(terms);y=r.choice(terms);sp=r.choice([' ','  ','\u00a0','\u2009',' '])
    sep=sp+r.choice(['→','/','−','+','·','=',':','≠','—'])+' '
    a,b=r.randint(0,55),r.randint(0,35)
    if j==0:
     op,truth=r.choice([('+',a+b),('−',a-b),('×',a*b)]);value=truth+r.choice([0,0,-1,1])
     atom=sp.join((str(a),op,str(b),r.choice(['=','≠','≈']),str(value)))
    elif j==1:
     i=r.randrange(len(numbers))
     atom=r.choice([str(i)+sep+numbers[i]+sp+x,x+sep+str(a)+'.'+str(b)+'%',numbers[i]+sp+x+sep+str(i),x+sep+str(i)+sp+y])
    elif j==2:atom=r.choice([x+sep+r.choice(pair),r.choice(pair)+sp+'× '+str(a),r.choice(pair)+sep+y])
    elif j==3:atom=r.choice([x+sep+r.choice(child),r.choice(child)+sep+y])
    else:atom=r.choice([r.choice(selfwords)+sep+x,y+sep+r.choice(selfwords),r.choice(selfwords)+sep+r.choice(selfwords)])
    add(r.choice(['{}','{}','{}','«{}».','“{}”','[{}]','+ {}','{}?','{}…','«{}»','({})']).format(atom))
 r.shuffle(rows)
 assert len(rows)==10000
 controls=sorted(i for l,k in [('en',320),('ru',80)] for topic in names for i in r.sample([i for i,z in enumerate(rows)if z[0]==l and z[2]==topic],k))
 return dict(lines=rows,control=controls)
def create(seed):
 return make(seed,set())
if __name__=='__main__':
 P('inputs.json').write_text(json.dumps(create(P('seed.txt').read_text()),ensure_ascii=False,separators=(',',':')))
