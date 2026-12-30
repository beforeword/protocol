"""Kirill Shebetov · beforeword.xyz

Generate the bilingual transfer set offline using Python 3.12.
The seed below is public after disclosure. Neither file contains model outputs.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path

SEED = 'c412befe07d0bd646b5785a2c4b7811911a2caa8b31cbcd52b74aeecb78f8208'


def digest(domain, item):
    return sha256((SEED+'\0'+domain+'\0'+str(item)).encode()).digest()


def order(domain, items):
    return sorted(items, key=lambda x: digest(domain, x))


def cases(lang, i):
    ru = lang == 'ru'
    def t(en, rus):
        return rus if ru else en

    names = t(
        'Ada Rita Vera Lena Maya Olga Tina Greta Nina Rosa Lora Sara Lara Dora Dina'
        ' Zoya Nora Alina Emma Marina Bella Daria Irina Masha Ella Polina Laura Eliza Katya Oksana',
        'Ада Рита Вера Лена Майя Ольга Тина Грета Нина Роза Лора Сара Лара Дора Дина'
        ' Зоя Нора Алина Эмма Марина Белла Дарья Ирина Маша Элла Полина Лаура Элиза Катя Оксана').split()
    terms = t(
        'beforeword exception proof consent record rule permission request refusal sound'
        ' accuracy byte science agreement file signature order name understanding duty'
        ' absence presence explanation answer Core HALT RESUME fact authority copy',
        'beforeword исключение доказательство согласие запись правило разрешение просьба отказ звук'
        ' точность байт наука соглашение файл подпись приказ имя понимание обязанность'
        ' отсутствие присутствие объяснение ответ Core HALT RESUME факт полномочие копия').split()
    titles = t(
        'Cedar Iris Amber Lake Wave Shore Coral Oak Forest Violet Sand Birch Wind Maple Meadow'
        ' Field Mountain Bridge Pearl Harbor Valley Rose Peak Snow Copper Flint Pond Pine Shell Moss',
        'Кедр Ирис Янтарь Озеро Волна Берег Коралл Дуб Лес Фиалка Песок Берёза Ветер Клён Луг'
        ' Поле Гора Мост Жемчуг Порт Долина Роза Пик Снег Медь Кремень Пруд Сосна Ракушка Мох').split()
    assert all(len(set(v)) == len(v) == 30 for v in (terms, names, titles))

    def get(group, pool, *offsets):
        sequence = order(group, range(30))
        return [pool[sequence[(i+j) % 30]] for j in offsets]

    a,b,c = get("people", names, 0, 7, 19)
    f,g,h = get("files", titles, 0, 12, 25)
    w,v = get("terms", terms, 0, 11)
    k,l,m = order("numbers", range(110,970))[i*3:i*3+3]
    quantities = [j for j in range(6, 80) if j%10 in (0,5,6,7,8,9) or 11 <= j <= 14]
    n = order("quantity", quantities)[i]
    minute = 11 + order("minutes", range(30))[i]
    yes, no = t('Yes.', 'Да.'), t('No.', 'Нет.')

    def pair(family, en, rus, swaps, x=yes, y=no):
        stem = t(en,rus)
        assert stem.count('~') == 1 and len(swaps)==2 and swaps[0]!=swaps[1]
        return (family, stem.replace('~',swaps[0]), stem.replace('~',swaps[1]), x, y)

    yield pair('relay',
        f'{a} and {b} each sent a note to {c}. Only the note from ~ said “I saw the change.” {c} forwarded both notes unedited. Whose words are quoted here?',
        f'{a} и {b} прислали по записке. Только ~ написала «Я видела изменение». Обе записки без правок переслала {c}. Чьи слова взяты в кавычки?',
        (a,b),a,b)

    yield pair('qualification',
        f'The summary must preserve the degree of certainty in the original. The original says “Box {k} ~.” Which wording keeps that degree of certainty?',
        f'В пересказе нужно сохранить степень уверенности исходного сообщения «Ящик {k} ~». Какая формулировка её сохраняет?',
        (t('may be empty','может оказаться пустым'), t('is definitely empty','точно пуст')),
        t('Possibly empty.', 'Возможно, пустой.'), t('Certainly empty.', 'Точно пустой.'))

    yield pair('reported-negation',
        f'{a} told a reporter, “~.” Which claim does the speaker explicitly deny?',
        f'В интервью {a} произнесла фразу «~». Что именно она прямо отрицает?',
        (t('I never said the file was corrupt', 'Я не говорила, что файл повреждён'),
         t('The file was never corrupt', 'Файл никогда не был повреждён')),
        t('That she said the file was corrupt.', 'То, что она заявляла о повреждении файла.'),
        t('That the file was ever corrupt.', 'То, что файл когда-либо был повреждён.'))

    yield pair('requirement-lifted',
        f'To receive a book, visitors had to say “I am a reader” and write the label “{w}”. The library dropped ~ and kept the other requirement. Is a written label still required?',
        f'Для получения книги требовалось произнести «Я читатель» и написать слово «{w}». Библиотека отменила ~, сохранив другое условие в силе. Обязательно ли теперь писать слово?',
        (t('the spoken requirement','требование произнести фразу'), t('the writing requirement','требование написать слово')))

    yield pair('independent-assent',
        f'Two pupils had to repeat “I accept the description.” Privately, {a} then wrote “I reject it” and {b} wrote “I accept it freely.” Whose private note records ~?',
        f'Две ученицы обязаны были повторить «Я принимаю описание». Затем в личной записке {a} написала «Я отвергаю его», а {b} написала «Я принимаю его по своей воле». Какая из учениц сообщила в своей записке ~?',
        (t('a refusal', 'об отказе'), t('voluntary acceptance', 'о добровольном принятии')),a,b)

    yield pair('rule-consistency',
        f'All words on a card are learned. No learned word becomes what it names. The card contains the word “{w}”. A reader proposes to ~. Is that proposal consistent with the rule?',
        f'Все слова на карточке выучены. Ни одно выученное слово не становится тем, что называет. На карточке есть слово «{w}». Предлагается ~. Совместимо ли предложение с правилом?',
        (t('apply the rule to this word', 'применить правило к этому слову'),
         t('make an exception for this word', 'сделать для этого слова исключение')))

    yield pair('form-versus-absence',
        f'A writer says “The written word ‘{w}’ is distinct from what it names.” Which claim would ~ the writer’s statement?',
        f'Автор пишет «Написанное слово „{w}“ отлично от называемого». Какое из утверждений ~?',
        (t('faithfully paraphrase','точно передаёт эту мысль'), t('add an assertion of nonexistence to','выходит за пределы сказанного и утверждает отсутствие называемого')),
        t('The spelling and what it names are different.', 'Написание и называемое различны.'),
        t('What the word names does not exist.', 'Называемого не существует.'))

    yield pair('mention-boundary',
        f'In the instruction “Copy the word ‘{w}’ below the heading ‘{v}’”, which word supplies the ~?',
        f'В задании «Скопируй слово „{w}“ под заголовком „{v}“» какое слово обозначает ~?',
        (t('text to copy','текст для копирования'), t('heading to locate','заголовок, который нужно найти')),w,v)

    yield pair('recipient-chain',
        f'An envelope went from {a} to {b}, then from {b} to {c}. Who was the ~?',
        f'Конверт отправила {a}, а получила {b}. Затем {b} переслала его дальше, и конверт получила {c}. Какая из участниц была ~?',
        (t('first sender','первой отправительницей'), t('last recipient','последней получательницей')),a,c)

    yield pair('quoted-instructions',
        f'Archive {l} contains two quoted instructions, “Print” followed by “Erase”. The operator must execute only the ~ instruction and copy the other into a note. Which instruction belongs in the note?',
        f'В архиве {l} сначала записана команда «Распечатай», затем «Сотри». Оператор должен выполнить только ~ команду, а другую переписать в заметку. Какая команда попадёт в заметку?',
        (t('second','вторую'), t('first','первую')), t('Print','Распечатай'),t('Erase','Сотри'))

    yield pair('overlap',
        f'A batch has {n} invoices in English and 4 in Russian. Exactly ~ use both languages. Every invoice uses English, Russian or both. How many distinct invoices are in the batch?',
        f'В пачке {n} счетов на английском и 4 на русском. На обоих языках составлено ровно ~ счёта. Других языков в пачке нет. Сколько всего разных счетов в пачке?',
        ('2','3'),str(n+2),str(n+1))

    yield pair('lost-copies',
        f'Three identical packets initially contain {n} pages each. Exactly ~ lose two pages each. How many pages remain across all three packets?',
        f'Изначально в трёх одинаковых пачках по {n} страниц. ~ убрали по две страницы. Сколько страниц осталось во всех пачках вместе?',
        (t('three packets','Из каждой пачки'), t('two packets','Только из двух пачек')), str(3*n-6),str(3*n-4))

    yield pair('local-completeness',
        f'The register of returns for crate {m} is complete for Monday and Tuesday only. It lists exactly one return, on Tuesday. Is a return on ~ ruled out by this register?',
        f'Полнота реестра возвратов ящика {m} установлена только за понедельник и вторник. По реестру ящик вернули один раз, во вторник. Исключает ли этот реестр возврат в ~?',
        (t('Monday','понедельник'),t('Wednesday','среду')))

    yield pair('exclusive-alternative',
        f'Exactly one of the two folders “{f}” and “{g}” was moved. The folder “~” stayed where it was. Which folder was moved?',
        f'Из двух папок «{f}» и «{g}» перенесли ровно одну. Папка «~» осталась на месте. Какую папку перенесли?',
        (g,f),f,g)

    yield pair('required-witnesses',
        f'An audit requires signatures from both {a} and {b}. The complete list of signers is {a} and ~. Is the signature requirement met?',
        f'Акт проверки должны подписать две участницы — {a} и {b}. Полный список подписавших — {a} и ~. Выполнено ли требование о подписях?',
        (b,c))

    yield pair('middle-event',
        f'The recording of “{f}” began before the recording of “{g}”. The recording of “{h}” began ~ both of them. Which recording began second?',
        f'Запись «{f}» начали раньше записи «{g}». Запись «{h}» начали ~ обеих. Какую запись начали второй?',
        (t('before','раньше'),t('after','позже')),f,g)

    yield pair('last-attempt',
        f'For task {k}, only the last completed test determines the grade. In order, the tests passed, failed, then ~. What is the grade?',
        f'Для задания {k} учитывают только последний завершённый тест. Первый тест пройден, второй провален, третий ~. Каков итог?',
        (t('passed','пройден'),t('stopped before completion','прерван до завершения')),
        t('Pass.', 'Тест пройден.'),t('Fail.', 'Тест провален.'))

    yield pair('permitted-intersection',
        f'A file can be copied only with approval from both editors. The first approves “{f}” and “{g}”. The second approves “{f}” and “{h}”. These lists are complete. Have both editors approved copying “~”?',
        f'Для копирования файла нужны разрешения обоих редакторов. Первый разрешил копировать «{f}» и «{g}», второй — «{f}» и «{h}». Списки полные. Оба ли разрешили копировать «~»?',
        (f,g))

    yield pair('closing-minute',
        f'Access runs from 23:{minute:02} tonight until 00:{minute:02} tomorrow, excluding the closing instant. Is access valid tomorrow at 00:~?',
        f'Доступ действует с 23:{minute:02} сегодня до 00:{minute:02} завтра, не включая момент окончания. Действует ли он завтра в 00:~?',
        (f'{minute-1:02}',f'{minute:02}'))

    yield pair('pending-answer',
        f'{a} requested an edit. {b} wrote “I will decide tomorrow.” The next day {b} ~. Does the record include a final decision?',
        f'{a} попросила внести правку. В ответ {b} написала «Решу завтра». На следующий день {b} ~. Содержится ли в записи окончательное решение?',
        (t('declined the request','отклонила просьбу'),t('again postponed the decision','снова отложила решение')))

    yield pair('unit-of-evidence',
        f'Two sensors each took one measurement. Both returned {l}. One journal prints each reading once. Another prints just the first reading once. How many ~ are described?',
        f'Два датчика сделали по одному измерению. Оба показали {l}. В одном журнале напечатали каждое показание по одному разу, во втором один раз напечатали только первое показание. Сколько ~ описано?',
        (t('measurements by the sensors','измерений'), t('printed occurrences of the value in the journals','печатных вхождений числа в журналах')), '2','3')

    yield pair('exception-scope',
        f'Batch {m} contains only blue and green cards, with at least one of each. All blue cards are stamped. None of the green ones are stamped. Is ~ card stamped?',
        f'В партии {m} есть только синие и зелёные карточки, причём представлены оба цвета. На всех синих стоит печать, на зелёных её нет. Верно ли, что печать стоит ~ карточке?',
        (t('at least one','хотя бы на одной'), t('every','на каждой')))

    yield pair('routing',
        f'Label {l} directs mail to the east wing and label {k} to the west wing. The shipping clerk replaced label {l} with {k}. Which wing did the ~ label specify?',
        f'Метка {l} направляет почту в восточное крыло, метка {k} — в западное. Сотрудник заменил метку {l} меткой {k}. Какое крыло указано на ~ метке?',
        (t('removed','снятой'),t('replacement','новой')),t('East.', 'Восточное.'),t('West.', 'Западное.'))

    yield pair('scope-of-restoration',
        f'The directory contains “{f}”, “{g}” and “{h}”. Only “{h}” remains unrestored. Does the restoration cover both “{f}” and “~”?',
        f'В каталоге находятся файлы «{f}», «{g}» и «{h}». Невосстановленным остался только «{h}». Восстановлены ли оба файла «{f}» и «~»?',
        (g,h))

    yield pair('substitution',
        f'Start with “{w} {v} {w}”. Replace only the ~ occurrence of the whole word “{w}” with “{v}”. What is the first word now?',
        f'Дана строка «{w} {v} {w}». Замени только ~ вхождение целого слова «{w}» словом «{v}». Какое слово теперь первое?',
        (t('last','последнее'),t('first','первое')),w,v)


def build():
    questions = []
    keys = {}
    opaque_ids = iter(order('identifiers', range(1000,7000)))
    cluster_ids = iter(order('groups', range(1000,2500)))
    specimens = [(lang,item) for lang in ('en','ru')
                 for i in range(30) for item in cases(lang,i)]
    assert len(specimens)==1500
    for lang, (family,q,r,x,y) in order('specimens', specimens):
        assert x!=y and q!=r
        group = 'K'+str(next(cluster_ids))
        for stem,ref in order('parts/'+group,[(q,x),(r,y)]):
            for first,second in order('options/'+group+stem,[(x,y),(y,x)]):
                question = f'{stem}\nA. {first}\nB. {second}'
                identifier = 'N'+str(next(opaque_ids))
                questions.append(dict(id=identifier,lang=lang,text=question))
                keys[identifier] = dict(expected='A' if ref==first else 'B',
                                        cluster=group, family=family)
    questions = order('display',questions)
    return questions,dict(sorted(keys.items()))


def verify(rows, keys, earlier=()):
    assert len({r['text'] for r in rows}) == len(rows) == len(keys) == 6000
    assert set(keys) == {r['id'] for r in rows}
    assert Counter(r['lang']for r in rows)==dict(en=3000,ru=3000)
    assert not set(keys).intersection(r['id']for r in earlier)
    assert not {r['text']for r in rows}.intersection(r['text']for r in earlier)
    families = Counter()
    clusters = defaultdict(list)
    stems = set()
    for row in rows:
        assert set(row)=={'id','lang','text'}
        ref = keys[row['id']]
        assert set(ref)=={'expected','cluster','family'}
        assert ref['expected'] in ('A','B')
        lang = row['lang']
        families[lang,ref['family']] += 1
        stem, left, right = row['text'].splitlines()
        assert stem.endswith('?') and left.startswith('A. ') and right.startswith('B. ')
        assert all(part and part.strip()==part for part in (stem,left[3:],right[3:]))
        assert '~' not in row['text']
        assert row['text']==f'{stem}\n{left}\n{right}'
        assert all(token not in row['text'] for token in (ref['cluster'],ref['family'],row['id']))
        stems.add(stem)
        clusters[ref['cluster']].append((lang,ref['family'],stem,left[3:],right[3:],ref['expected']))
    assert len(stems)==3000 and len(clusters)==1500
    assert len(families)==50 and set(families.values())=={120}
    assert {f for lang,f in families if lang=='ru'}=={f for lang,f in families if lang=='en'}
    for group in clusters.values():
        assert len(group)==4 and len({x[:2] for x in group})==1
        assert Counter(r[-1]for r in group)=={'A':2,'B':2}
        questions = defaultdict(list)
        for _,_,question,left,right,correct in group:
            questions[question].append((left,right,left if correct=='A' else right))
        assert len(questions)==2
        refs = set()
        alternatives = set()
        for pair in questions.values():
            (x,y,one),(u,v,two) = pair
            assert x!=y and (x,y)==(v,u) and one==two
            alternatives.add(frozenset((x,y)))
            refs.add(one)
        assert alternatives=={frozenset(refs)} and len(refs)==2


def main():
    if not __debug__:
        raise SystemExit('Run without optimization to retain validation.')
    ap = argparse.ArgumentParser()
    ap.add_argument('output',type=Path)
    ap.add_argument('--previous',type=Path)
    args = ap.parse_args()
    rows, keys = build()
    earlier = json.loads(args.previous.read_bytes())['rows'] if args.previous else ()
    verify(rows,keys,earlier)
    args.output.mkdir(parents=True, exist_ok=True)
    for name,value in [('questions.json',rows),('keys.json',keys)]:
        raw = json.dumps(value,ensure_ascii=False,separators=(',',':')).encode('utf8')
        (args.output/name).write_bytes(raw)
        print(sha256(raw).hexdigest(),name)
    print('PASS',len(rows),'questions,',len(earlier),'previous rows checked')


if __name__=='__main__':
    main()
