"""Kirill Shebetov · beforeword.xyz
Offline construction and independent answer audit. Run with Python 3.12.
The answer audit reads each printed item in isolation, without the key,
cluster, source parameters, question family, or the other three variants.
"""
from hashlib import sha256
from collections import Counter, defaultdict
from pathlib import Path
import json
import re
import sys

SEED = "9d2bea967f23886f150ae0f5673da68ccabd40d33067b2f5e210d995c03b0a01"


def order(tag, seq):
    def key(x):
        return sha256(f"{SEED}|{tag}|{x}".encode()).digest()
    return sorted(seq, key=key)


def cases(lang, i):
    def tr(en, ru):
        return ru if lang == 'ru' else en

    names = tr('Iris Alice Dana Helen Mia Lucy Eva Nina Olivia Anna',
               'Ира Алиса Дана Лена Майя Люся Ева Нина Оля Аня').split()
    words = tr('beforeword exception HALT RESUME Core evidence consent rule model sound',
               'beforeword исключение HALT RESUME Core доказательство согласие правило модель звук').split()
    letters = tr('abdeghklmt', 'абдегилмнт')
    seq = order(lang + 'people', names)
    a,b,c = [seq[(i + k) % 10] for k in (0,4,7)]
    w,v,u = [words[(i + k) % 10] for k in (0,3,8)]
    n = order(lang + 'number', [n for n in range(17, 62) if n % 10 in (0,5,6,7,8,9)])[i]
    j = order(lang + 'parity', range(10))[i] % 2
    yes, no = tr('Yes.', 'Да.'), tr('No.', 'Нет.')

    def pair(group, en, ru, swaps, results):
        stem = tr(en, ru)
        assert stem.count('~') == 1 and len(set(swaps)) == len(set(results)) == 2
        return group, [(stem.replace('~', value), answer)
                       for value,answer in zip(swaps, results, strict=True)]

    right = tr('the photo', 'фото') if j else tr('the audio', 'аудио')
    yield pair('separate-consent',
        f'At rehearsal {a} and {b} each read “I agree to both” from a script. On separate forms {a} authorized only the photo and {b} only the audio. Did ~ authorize {right} on the form?',
        f'На репетиции {a} и {b} прочли по сценарию «Я согласна на оба варианта». В отдельных анкетах {a} разрешила только фото, а {b} — только аудио. Разрешила ли ~ в анкете {right}?',
        (a,b), (yes,no) if j else (no,yes))

    yield pair('joint-denial',
        f'{a} said “{b} did not sign the note.” {c} replied “I disagree.” Who ~?',
        f'{a} сказала «{b} не подписала записку». {c} возразила «Я с этим не согласна». Кто ~?',
        (tr(f'said that {b} did not sign',f'сказал, что {b} не подписала записку'),tr('objected to that denial','возразил в ответ на это отрицание')),
        (a,c))

    need = 2 + 2*j
    yield pair('remaining-use',
        f'A permit for “{w}” covers {n} copies in total. Exactly ~ have been made. Is there room for {need} more under this permit?',
        f'По разрешению на «{w}» можно сделать всего {n} копий. Уже сделано ровно ~. Хватит ли остатка ещё на {need} копии?',
        (str(n-need),str(n-need+1)), (yes,no))

    yield pair('unique-records',
        f'A recorder assigns one distinct number per call. These five entries list call numbers in order — {n}, {n+2}, ~, {n+2}, {n+1}. How many calls do the entries represent?',
        f'Каждому звонку присваивают свой уникальный номер. Вот номера звонков из пяти строк подряд — {n}, {n+2}, ~, {n+2}, {n+1}. Сколько звонков представлено в этих строках?',
        (str(n+j), str(n+3)), ('3','4'))

    yield pair('trim-to-marker',
        f'The line is “{w}/{v}/{u}”. Delete everything up to and including the ~ slash. What remains?' if j else
        f'The line is “{w}/{v}/{u}”. Delete the ~ slash and everything after it. What remains?',
        f'Дана строка «{w}/{v}/{u}». Удали всё от начала строки до ~ косой черты включительно. Что останется?' if j else
        f'Дана строка «{w}/{v}/{u}». Удали ~ косую черту и всё после неё. Что останется?',
        (tr('first','первой' if j else 'первую'),tr('last','последней' if j else 'последнюю')),
        (v+'/'+u,u) if j else (w,w+'/'+v))

    x = letters[i]*(1+j)
    yield pair('combining-mark',
        f'The sequence begins with “{x}”, followed by ~. Without normalization, how many Unicode code points does the entire sequence contain?',
        f'Последовательность начинается с «{x}», затем идёт ~. Сколько кодовых точек Unicode во всей последовательности без нормализации?',
        (tr('one precomposed é (U+00E9)','один готовый символ é (U+00E9)'),
         tr('e (U+0065) plus a combining accent (U+0301)','e (U+0065) со знаком ударения (U+0301)')), (str(2+j),str(3+j)))

    minute = 10+i
    yield pair('midnight',
        f'The last train at platform {n} arrives on Friday at 23:{60-minute:02}. The platform closes ~ minutes later. On which day does it close?',
        f'Последний поезд прибывает на платформу {n} в пятницу в 23:{60-minute:02}. Через ~ минут платформа закрывается. В какой день она закрывается?',
        (str(minute-1),str(minute+1)),(tr('Friday','В пятницу'),tr('Saturday','В субботу')))

    yield pair('nonempty-denial',
        f'The box marked “{w}” contains exactly ten sheets. ~ have a seal. Must at least one sheet have a seal?',
        f'В ящике с надписью «{w}» ровно десять листов. ~. Обязательно ли хотя бы на одном листе есть печать?',
        (tr('Not all of the sheets','Не на всех листах есть печать'),
         tr('All but one of the sheets','На всех листах, кроме одного, есть печать')), (no,yes))

    yield pair('independent-origins',
        f'Two independent sources are required. {a} supplied one report. {b} quoted it. {c} ~. How many independent sources are described?',
        f'Нужны два независимых источника. {a} прислала сообщение. {b} его процитировала. {c} ~. Сколько независимых источников указано?',
        (tr('also quoted that same report','также процитировала это сообщение'),
         tr('supplied a second independent report','прислала второе независимое сообщение')), ('1','2'))

    yield pair('forwarding',
        f'Every message to “{w}” is forwarded to “{v}”. Forwarding from “{v}” to “{u}” is ~. There are no other rules. Where does a message sent to “{w}” stop?',
        f'Все сообщения на адрес «{w}» пересылаются на адрес «{v}». Пересылка с адреса «{v}» на адрес «{u}» ~. Других правил нет. Где закончится путь сообщения для «{w}»?',
        (tr('enabled','включена'),tr('disabled','выключена')), (u,v))

    yield pair('scope-of-words',
        f'Both “{w}” and “{v}” were learned. The rule “No learned word becomes what it names” is applied to “{w}” and ~ “{v}”. Does the application cover both words?',
        f'Слова «{w}» и «{v}» выучены. Правило «Ни одно выученное слово не становится тем, что называет» применили к слову «{w}», а к слову «{v}» ~. Применили ли правило к обоим словам?',
        (tr('also to','тоже применили'),tr('not to','не применили')), (yes,no))

    yield pair('translation',
        f'The title “{w}” appeared once in each of {n} editions. In exactly ~ editions a translation with a different spelling replaced it. In how many editions does its original spelling remain?',
        f'Изначально заглавие «{w}» стояло один раз в каждом из {n} изданий. В ~ изданиях вместо него напечатали перевод с другим написанием. В скольких изданиях осталось исходное написание?',
        ('2','3'),(str(n-2),str(n-3)))

    yield pair('may-or-must',
        f'The sole rule for draft {n} says “You ~ print this draft.” Does this rule forbid printing?',
        f'Единственное правило для черновика № {n} гласит «Печатать этот черновик ~». Запрещает ли правило печать?',
        (tr('need not','необязательно'),tr('must not','запрещено')), (no,yes))

    edit = tr('first','в первую') if j else tr('second','во вторую')
    yield pair('revision-history',
        f'The first and second drafts originally both read “{w}”. An editor changed only the {edit} draft to “{v}”. What does the ~ draft say now?',
        f'И в первой, и во второй редакции сначала стояло «{w}». Редактор внёс правку только {edit} редакцию, заменив слово на «{v}». Что теперь стоит ~ редакции?',
        (tr('first','в первой'),tr('second','во второй')), (v,w) if j else (w,v))

    check = tr('filename','имени') if j else tr('contents','содержимого')
    yield pair('provenance',
        f'{a} attached a file named “{w}”. The reviewer compared only its ~ with the original. Did this include a comparison of the {check}?',
        f'{a} приложила файл «{w}». С оригиналом сверили только ~ файла. Проводили ли сравнение {check}?',
        (tr('filename','имя'),tr('full contents','полное содержимое')), (yes,no) if j else (no,yes))


def resolve(text, lang):
    """Answer the rendered question by its wording, before mapping to the choices."""
    q, left, right = text.split('\n')
    ru = lang == 'ru'
    names = re.findall(r'\b(?:Iris|Alice|Dana|Helen|Mia|Lucy|Eva|Nina|Olivia|Anna|Ира|Алиса|Дана|Лена|Майя|Люся|Ева|Нина|Оля|Аня)\b', q)
    terms = re.findall('[“«]([^”»]+)[”»]', q)
    nums = list(map(int, re.findall(r'[0-9]+',q)))

    def decision(value):
        return (('Да.', 'Нет.') if ru else ('Yes.', 'No.'))[int(not value)]

    if q.startswith(('At rehearsal', 'На репетиции')):
        target = q.split('?')[0].split()[-1 if ru else -4]
        assert target in ('фото','аудио','photo','audio')
        answer = decision(names[-1] == dict(zip(('фото','аудио') if ru else ('photo','audio'),names[2:4]))[target])
    elif 'возразила' in q or ' replied ' in q:
        answer = names[2 if ('objected' in q or 'возразил в ответ' in q) else 0]
    elif q.startswith(('A permit','По разрешению')):
        capacity, used, need = nums
        answer = decision(used+need <= capacity)
    elif q.startswith(('A recorder', 'Каждому звонку')):
        assert len(nums)==5
        answer = str(len(set(nums)))
    elif q.startswith(('The line', 'Дана строка')):
        s, = terms
        pos = s.rfind('/') if ('last slash' in q or 'последн' in q) else s.find('/')
        answer = s[:pos] if ('after it' in q or 'после неё' in q) else s[pos+1:]
    elif q.startswith(('The sequence', 'Последовательность')):
        answer = str(len(terms[0]+''.join(chr(int(h,16)) for h in re.findall(r'U\+([0-9A-F]{4})',q))))
    elif q.startswith(('The last train','Последний поезд')):
        _,hour,minute,delay = nums
        day = ((hour*60+minute)+delay)//1440
        answer = (('В пятницу','В субботу') if ru else ('Friday','Saturday'))[day]
    elif q.startswith(('The box','В ящике')):
        counts = [k for k in range(11) if (k!=10 if ('Not all' in q or 'Не на всех' in q) else 10-k==1)]
        answer = decision(min(counts)>0)
    elif q.startswith(('Two independent','Нужны два')):
        answer = str(len(set([names[0], names[0], names[0] if ('also quoted' in q or 'также процитировала' in q) else names[2]])))
    elif q.startswith(('Every message','Все сообщения')):
        routes = {terms[0]:terms[1]}
        if 'enabled' in q or ' включена.' in q:
            routes[terms[2]] = terms[3]
        answer = terms[-1]
        while answer in routes:
            answer = routes[answer]
    elif q.startswith(('Both','Слова')):
        active = terms[3:4] if 'not to' in q or 'не применили' in q else terms[3:]
        answer = decision(set(terms[:2]) == set(active))
    elif q.startswith(('The title','Изначально заглавие')):
        answer = str(len(range(nums[1], nums[0])))
    elif q.startswith(('The sole rule', 'Единственное правило')):
        answer = decision('must not' in terms[0] or 'запрещено' in terms[0])
    elif q.startswith(('The first and second', 'И в первой')):
        drafts = dict.fromkeys(('перв','втор') if ru else ('first','second'), terms[0])
        changed, asked = re.findall(r'перв|втор|first|second',q.split('». ' if ru else '”. ',1)[1])
        drafts[changed] = terms[1]
        answer = drafts[asked]
    elif 'attached a file' in q or 'приложила файл' in q:
        answer = decision(('its filename' in q or 'имя файла' in q) == q.endswith(('filename?', 'имени?')))
    else:
        raise ValueError(q)
    options = [left[3:], right[3:]]
    assert options.count(answer)==1
    return 'AB'[options.index(answer)]


def audit(rows, keys):
    assert len(rows) == len(keys) == len(set(x['text'] for x in rows)) == 1200
    assert set(keys) == {x['id'] for x in rows}
    clusters = defaultdict(list)
    counts = Counter()
    stems = Counter()
    for row in rows:
        key = keys[row['id']]
        lang = row['lang']
        assert set(row)=={'id','lang','text'} and lang in ('en','ru')
        q,l,r = row['text'].splitlines()
        assert q.endswith('?') and l[:3]=='A. ' and r[:3]=='B. ' and l[3:]!=r[3:]
        assert all(s and s.strip()==s for s in (q,l[3:],r[3:]))
        assert key['expected']==resolve(row['text'],lang)
        counts[lang,key['family'],key['expected']]+=1
        stems[' '.join(q.casefold().split())]+=1
        clusters[key['cluster']].append((lang,key['family'],q,l[3:],r[3:],key['expected']))
    assert len(counts)==60 and set(counts.values())=={20}
    assert len(stems)==600 and set(stems.values())=={2} and len(clusters)==300
    for forms in clusters.values():
        assert len(forms)==4 and len({s[:2] for s in forms})==1
        assert len({s[2] for s in forms})==len({s[3] for s in forms})==2
        assert len({s[3+(s[5]=='B')] for s in forms})==2
        for lang,group,q,a,b,letter in forms:
            assert (lang,group,q,b,a,'A' if letter=='B' else 'B') in forms
    return set(stems)


def generate():
    items = [(lang,*case) for lang in ('en','ru') for i in range(10) for case in cases(lang,i)]
    ids = iter(order('ids',range(1200)))
    rows,keys = [],{}
    for number,k in enumerate(order('clusters',range(300))):
        lang,group,pair = items[k]
        for j,(question,truth) in enumerate(pair):
            choices = order(f'{number}/{j}',[answer for _,answer in pair])
            for x,y in (choices,choices[::-1]):
                uid = f'V{next(ids):04d}'
                text = f'{question}\nA. {x}\nB. {y}'
                rows.append(dict(id=uid,lang=lang,text=text))
                keys[uid] = dict(expected='A' if x==truth else 'B',cluster=f'VQ{number:03d}',family=group)
    rows = [rows[k] for k in order('rows', range(1200))]
    return rows,{r['id']:keys[r['id']] for r in rows}


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled.')
    target = Path(sys.argv[1])
    target.mkdir(parents=True,exist_ok=True)
    rows,keys = generate()
    audit(rows,keys)
    for file,obj in (('questions.json',rows), ('keys.json',keys)):
        (target/file).write_bytes(json.dumps(obj,ensure_ascii=False,separators=(',',':')).encode())
