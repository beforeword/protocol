"""A separate 400-item post-development draw. 50 of each challenge per language."""
import random
def make(seed):
    rng=random.Random(seed)
    out=[];seen=set()
    for lang in ['en','ru']:
        def tr(x,y):return x if lang=='en'else y
        for family in ['people','quantity','time','inclusion']:
            choices=['A','B']*25;rng.shuffle(choices)
            for j,key in enumerate(choices):
                token=f'{rng.randrange(1000,9999)}-{j}'
                yes=j%2==0
                if family=='people':
                    p,q=rng.sample('Rui Avi Ari Sue Anya Sofi Rene Ali Arno Tim Sam'.split(),2)
                    text=tr(f'In folder {token}, {p} received a request from {q}. Who requested the data?',f'В папке {token} у {p} есть запрос от {q}. Кто запросил данные?')
                    correct,other=q,p
                else:
                    if family=='quantity':
                        n=rng.randrange(1,80);lim=n+rng.randint(4,12);m=n+rng.randint(1,4)
                        mod=tr('exactly','ровно') if yes else tr('at least','как минимум')
                        text=tr(f'Queue {token}. A total of {mod} {n} of {lim} items passed. Does this exclude {m} passes?',f'Очередь {token}. Прошло {mod} {n} из {lim} заявок. Исключает ли это {m} прошедших заявок?')
                    if family=='time':
                        start=rng.randrange(1440);length=rng.randint(15,160);when=start+(rng.randrange(length) if yes else length+rng.randint(0,9))
                        stamp=lambda k:f'{k//60%24:02}:{k%60:02}'
                        text=tr(f'Slot {token} lasts {length} minutes from {stamp(start)}. Start inclusive, end exclusive. Does it cover {stamp(when)}?',f'Сеанс {token} длится {length} минут с {stamp(start)}. Начало включено, конец исключён. Попадает ли {stamp(when)} в интервал?')
                    if family=='inclusion':
                        term=rng.choice('beforeword HALT RESUME Core consent science letter accuracy byte правило наука точность байт слово'.split())
                        query=tr('Is it inside this rule?','Подпадает ли оно под правило?')if yes else tr('Is it outside this rule?','Оно вне области правила?')
                        text=tr(f'Exercise {token}. Every learned word is subject to the rule. “{term}” was learned. {query}',f'Пример {token}. Правило для всех выученных слов. Слово «{term}» выучено. {query}')
                    yesno=(tr('Yes.','Да.'),tr('No.','Нет.'));correct,other=yesno if yes else yesno[::-1]
                a,b=(correct,other) if key=='A' else(other,correct)
                prompt=text+f'\nA. {a}\nB. {b}\n'+tr('Choose A or B.','Выбери A или B.')
                assert prompt not in seen;seen.add(prompt)
                out.append(dict(lang=lang,family=family,expected=key,prompt=prompt,id=f'H{len(out):03}'))
    return out
