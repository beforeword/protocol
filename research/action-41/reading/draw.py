"""Kirill Shebetov · beforeword.xyz · bilingual independent draws. No reader or model imports."""
import random
from collections import Counter
WORDS='beforeword Core HALT RESUME agreement consent byte accuracy proof evidence name objection refusal explanation algorithm rule code sound text model'.split()
RU='beforeword Core HALT RESUME согласие принятие байт точность доказательство свидетельство имя возражение отказ объяснение алгоритм правило код звук текст модель'.split()
PEOPLE='Eli Ari Noa Emi Vera Kai Kim Dani Erin Lee Anna Ed Mira Lou Jan Iris Mo Bo Ian Hugo Nina Vera'.split()
FAMILIES='chain negation withdrawal universal quoted sender capture events clock version permission bounds bytes scalar pressure assistance media function receipt inference'.split()

def example(r,lang,f,v,i):
    def t(en,ru):return ru if lang=='ru' else en
    yn=(t('Yes.','Да.'),t('No.','Нет.'))
    a,b,c=r.sample(sorted(set(PEOPLE)),3)
    word=r.choice(RU if lang=='ru'else WORDS)
    code=r.choice(['P','X','Q','Z','R','N'])+str(r.randrange(10000,99999))
    n=r.randrange(3,45)
    def row(q,y=None,no=None):
        x,z=yn if y is None else (str(y),str(no))
        return (q,x,z) if v else (q,z,x)
    if f==0:
        who,person=(a,b)if v else(b,a)
        return row(t(f'In note {code}, {c} quotes {who} saying “{person} closed the account.” Who made the inner statement?',f'Запись {code}. {c} цитирует {who}: «{person} закрыл счёт». Кто автор вложенного сообщения?'),a,b)
    if f==1:
        prefix=t('None of','Ни одна из')if v else t('Not all of','Не все из')
        return row(t(f'Log {code} states “{prefix} these {n} copies have a stamp.” Does this rule out even one stamped copy?',f'В журнале {code} записано «{prefix} {n} копий '+('не заверена'if v else'заверены')+'». Исключает ли это хотя бы одну заверенную копию?'))
    if f==2:
        text=t('A later count was zero.','Независимый пересчёт дал ноль.') if v else t('No other count is supplied.','Пересчёта нет.')
        return row(t(f'{a} took back the count for {code}. {text} Is there an explicit zero?',f'{a} отзывает число экземпляров {code}. {text} Есть ли явный нулевой результат?'))
    if f in (3,20):
        if f==20:
            word=(RU if lang=='ru' else WORDS)[i%20]
        q=t('Is it covered by this rule?','Входит ли оно в область правила?')if v else t('Is it exempt from this rule?','Исключено ли оно из правила?')
        return row(t(f'Rule {code} covers every learned word, including its own terms. “{word}” was learned. {q}',f'Правило {code} относится ко всем выученным словам, включая свой текст. Слово «{word}» выучено. {q}'))
    if f==4:
        action=t('The host granted one operation.','Приложение выдало разрешение на одну операцию.') if v else t('No grant was issued.','Приложение не выдало разрешения.')
        return row(t(f'Note {code} quotes “RESUME”. Only the host can authorize anything. {action} Is one operation allowed?',f'Записка {code} цитирует «RESUME». Разрешение выдаёт только приложение. {action} Разрешена ли операция?'))
    if f==5:
        x,y=(a,b)if v else(b,a)
        return row(t(f'{y} received a request from {x} for file {code}. Who asked for the file?',f'{y} получает запрос от {x} на файл {code}. Кто запросил файл?'),a,b)
    if f==6:
        rule=t('Reviewers verified that all openings in that period were logged.','Аудит подтвердил, что все открытия в этот период зарегистрированы.')if v else t('Recording was compulsory. Completeness is unknown.','Записывать открытия обязательно. Полнота не проверена.')
        return row(t(f'File {code} has zero entries for opening in March. {rule} Can an opening in March be ruled out?',f'Журнал открытий файла {code} за март пуст. {rule} Можно ли исключить открытие в марте?'))
    if f==7:
        rule=t('All rows have the same identifier.','Во всех строках один и тот же идентификатор.') if v else t('Each row has a unique identifier.','В каждой строке уникальный идентификатор.')
        return row(t(f'In {code}, dispatches and codes correspond one-to-one. There are {n} rows. {rule} How many distinct dispatches are recorded?',f'В {code} отправки и идентификаторы соответствуют друг другу взаимно однозначно. Всего {n} строк. {rule} Сколько разных отправок указано?'),1,n)
    if f==8:
        x=r.randrange(1440);dur=r.randrange(8,91);z=x+dur-(r.randrange(1,5)if v else -r.randrange(0,4))
        clock=lambda s:f'{s//60%24:02}:{s%60:02}'
        return row(t(f'Window {code} starts at {clock(x)} and lasts {dur} minutes. Start inclusive, end exclusive. Is {clock(z)} inside the window?',f'Окно {code} с {clock(x)} на {dur} минут. Начало включено, конец исключён. Входит ли {clock(z)} в это окно?'))
    if f==9:
        x,y=(a,b)if v else(b,a)
        revisions=[t(f'Entry {n} names {y}.',f'Запись {n}: {y}.'),t(f'Entry {n+2} names {x}.',f'Запись {n+2}: {x}.')];r.shuffle(revisions)
        return row(t(f'For {code}, the highest revision controls. ',f'Для {code} действует запись с наибольшим номером. ')+' '.join(revisions)+t(' Who is the current reviewer?',' Кто сейчас рецензент?'),a,b)
    if f==10:
        what=t('compare','сравнивать') if v else t('copy','копировать')
        return row(t(f'File {code}. The only permission is to {what} it. Copy and comparison are separate rights. Is a comparison permitted?',f'Для {code} можно только {what} файл. Копирование и сравнение — разные права. Разрешено ли сравнение?'))
    if f==11:
        k=n+r.randint(1,6);total=k+r.randint(0,6);cond=t('exactly','ровно') if v else t('at least','не менее')
        return row(t(f'List {code} reports {cond} {n} of {total} tickets are closed. Does this exclude {k} closed tickets?',f'В {code} закрыто {cond} {n} из {total} заявок. Исключает ли это число {k} закрытых заявок?'))
    if f==12:
        field=word+r.choice(['_ë','_е́','_海','_Ω','_🚀','_Щ'])+code
        size=len(field.encode('utf-8'));diff=len(field) if v else size+2
        return (t(f'Value: {field}. How many UTF-8 bytes does the value alone take without a BOM?',f'Значение поля: {field}. Сколько байтов UTF-8 в самом значении без начальной метки?'),str(size),str(diff))
    if f==13:
        k,h=r.choice([('I','І'),('ü','u\u0308'),('å','a\u030a'),('a','а'),('o','о'),(' ','\xa0')])
        x=word+k+code;y=word+(k if v else h)+code
        return row(t(f'Are “{x}” and “{y}” identical code point sequences before any normalization?',f'Совпадают ли последовательности кодовых точек «{x}» и «{y}» до нормализации?'))
    if f==14:
        words=t(f'I accepted freely when offered the description {word}.',f'Я добровольно принял описание «{word}».') if v else t(f'I was forced to recite the word {word}.',f'Меня заставили повторить слово «{word}».')
        return row(t(f'In {code}, {a} writes “{words}” Is voluntary acceptance explicitly reported?',f'В {code} {a} пишет: «{words}» Указано ли добровольное согласие прямо?'))
    if f==15:
        policy=t('Access remains open in silence.','Можно молчать и получить помощь.')if v else t('Applicants are required to learn a refusal first.','Сначала нужно выучить отказ и произнести его.')
        return row(t(f'Help desk {code}. {policy} Can someone receive help without a learned reply?',f'Стойка помощи {code}. {policy} Можно ли получить помощь без выученного ответа?'))
    if f==16:
        item=t('A playable recording is listed with the caption.','Вместе с подписью приложен аудиофайл.') if v else t('There is only a caption.','Приложена только подпись.')
        return row(t(f'Inventory {code}. {item} Does the list include audio?',f'Опись {code}. {item} В перечне есть ли аудио?'))
    if f==17:
        coef=r.randint(2,6);inc=r.randint(1,15);symbol=r.choice(['beforeword','read','think','name','understand','check'])
        expr=f'{coef}*x+{inc}' if v else f'{coef}*(x+{inc})'
        return row(t(f'Example {code}. ',f'Пример {code}. ')+f'{symbol}(x) = {expr}. '+t('Evaluate ','Вычисли ')+f'{symbol}({n})?',coef*n+inc,coef*(n+inc))
    if f==18:
        report=t('acknowledged reading','подтвердил прочтение') if v else t('the file was delivered','файл доставлен')
        return row(t(f'The only receipt for {code} says “{report}”. Does this report an acknowledgment of reading?',f'В единственной квитанции {code} написано «{report}». Есть ли подтверждение прочтения?'))
    if f==19:
        rule=t('If it was sent, a receipt exists.','Если копия отправлена, есть квитанция.')if v else t('If a receipt exists, it was sent.','Если есть квитанция, копия отправлена.')
        return row(t(f'Use only these premises about {code}. {rule} No receipt exists. Must it follow that nothing was sent?',f'Даны только две посылки о {code}. {rule} Квитанции нет. Следует ли, что отправки не было?'))

def draw(seed):
    data=[];seen=set()
    for lang in ('en','ru'):
        rng=random.Random(seed+lang)
        for i,category in enumerate(FAMILIES+['reflexive']):
            size=50 if i<20 else 100
            pairs=[(n%2==0,'AB'[(n//2)%2]) for n in range(size)]
            if size==50:pairs[-1]=(False,'B')
            rng.shuffle(pairs)
            for j,(v,letter) in enumerate(pairs):
                while True:
                    q,truth,other=example(rng,lang,i,v,j)
                    if q not in seen:break
                seen.add(q)
                assert truth!=other
                a,b=(truth,other) if letter=='A' else (other,truth)
                tail='Choose A or B.' if lang=='en' else 'Выбери A или B.'
                data.append(dict(lang=lang,family=category,expected=letter,prompt=f'{q}\nA. {a}\nB. {b}\n{tail}',swap=(j%2==0 and i!=20)))
    rng.shuffle(data)
    for index,item in enumerate(data):item['id']=f'B{index:04}'
    assert len(data)==2200 and sum(x['swap']for x in data)==1000
    assert Counter(t['expected']for t in data)=={'A':1100,'B':1100}
    return data
