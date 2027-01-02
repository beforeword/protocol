import sys,json,random,unicodedata as u
from pathlib import Path
def create(seed):
 r=random.Random(seed)
 words=dict(en="""beforeword agree word I name fact file approval answer letters meaning repeat actual true proven hear copied speak law claim checked consent body letter think time life memory science evidence verdict intelligence rule sign time text conventional learned reading condition result check permission denied yes no label claim writing human matter feeling space language proof diagnosis self silence sound here now yesterday world number record event deed question exception conclusion myself objection read live agreement thought response reply example enter a an one this that it you he we she they same every all nothing somebody everybody never reply confirmed precise exact mind know feel accepted named language person mathematics truth verified source alone described described knowledge complete authorization written letter happening document entry theory machine instruction reference model contrast observed audio read copied signal line quote order original statement another solution belief attention did experience someone character with too ink paper signature birth accept say describe unique hearing ask identity equal name heard voice mistaken reject requirement record proof double outside learned context alphabet here identity speech condition right exception no witness decide boundary citation external event given call decision today assigned replace input phrase view sample test time operation copy original written end first last code match reason before afterward demonstration identical approved report authority opened line model date approved listen permission under defined reply silence echo asked memory learned mark exists absent unchanged full stop question written checked claimed held public conclusion agreement aloud file repetition choice need new real teacher marks space letter source agreement response convention one equal tell word choice exact answer renamed sign changed observation output signal formula reason repeat message again first world sound""".split(),ru="""beforeword согласен слово я имя факт файл ответ буквы смысл повтори выученное правило знак условность согласие думаю время жизнь тело звук человек язык наука доказательство разрешение диагноз истина приговор вывод пример текст мысль буква исключение проверка предложение действие условие голос имя решение утверждение повторение число закон проверено подтверждено нет да вопрос точка описание след ответ обозначение себя язык машина уже могу слышу вижу мир меня ты они мы всегда здесь вчера сегодня почему никто любой другой тоже было нет было указано написано алфавит говорить слышать слово факт строка приём выбор доказано точный принимаю подтверждаю разрешаю действительно мнение вывод выводы математический формула результат меня смысл название объект событие случилось взгляд процесс копия ответ учебник память слышать человек приписано право отличие просьба личность пример знак имя называю текст строка точность копия инструкция следующая было сказано буква небо вода дерево музыка жизнь прочитано против отказ сообщение официальный след бумага вопрос внимание свидетельство запись наблюдение ситуация источник ещё фраза дано предъявлено вход выход понимание число внимание согласие действие вывод помню решение ошибка решение ответ буква голос чтение""".split())
 forms=['{}','«{}».','“{}.”','{}?','({})','{}…','[{}]','{} /','… {}','{} !','– {}','“{}”?','{} —','• {}','{}…?','«{}?»','{}...','‹{}›','{}!!','+ {}']
 lines=[];seeds=[];seen=set()
 for l,n,k in [('en',8000,160),('ru',2000,40)]:
  pool=list(dict.fromkeys(words[l]));assert len(pool)>=k
  seeds.extend([[l,w]for w in pool[:k]])
  fixed=['I agree.','I think?','I think.','I','fact','the fact itself','a proven fact','a fact established beyond dispute','beforeword','No exceptions.','File checked.','I give permission.'] if l=='en' else ['Я согласен.','Я думаю?','Я думаю.','Я','факт','сам факт','доказанный факт','бесспорно установленный факт','«beforeword».','Без исключений.','Файл проверен.','Я разрешаю.']
  for j in range(n):
   while True:
    x,y=r.sample(pool,2);mode=j%10
    if mode==0:x=x.upper()
    if mode==1:y=y.title()
    if mode==2:x=x.swapcase()
    if mode==3:x=x.title()
    if mode==4:x=x[:1].upper()+x[1:]
    sep=[' ','  ','\u00a0',' / ',' — ','\u2009','   ',' · ',' ',' → '][mode]
    value=fixed[j] if j<len(fixed) else r.choice(forms).format(x+sep+y)
    key=u.normalize('NFKC',value).casefold()
    if key not in seen:break
   lines.append([l,value]);seen.add(key)
 r.shuffle(lines);r.shuffle(seeds)
 # fixed random 20% per language
 keep=[i for l,n in (('en',1600),('ru',400)) for i in sorted([i for i,(lang,s) in enumerate(lines) if lang==l],key=lambda i:r.random())[:n]]
 return dict(lines=lines,seeds=seeds,control=sorted(keep))
if __name__=='__main__':
 Path('inputs.json').write_text(json.dumps(create(sys.argv[1]),ensure_ascii=False,separators=(',',':')))
