"""Kirill Shebetov · beforeword.xyz
Rebuild with python3 -IB generate.py OUT. Optional --previous SEALED JOB
checks prior question texts and stems without consulting their answer keys.
"""
import argparse
import json
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

SEED = '88902dcb3154bdd2470d78086dc65df01d7f2115aaf7755daa209c1f7e2afe89'
WORDS = {
    'en': 'beforeword exception word agreement alphabet sound science proof name fact meaning letter knowledge accuracy byte'.split(),
    'ru': 'beforeword исключение слово согласие алфавит звук наука доказательство имя факт смысл буква знание точность байт'.split()
}

def order(tag, n):
    return sorted(range(n), key=lambda i: sha256(f'{SEED}/{tag}/{i}'.encode()).digest())

def cases(lang, i):
    def tr(en, ru):
        return en if lang == 'en' else ru
    a, b, u = (WORDS[lang][(i+j)%15] for j in (0,4,9))
    n = 25 + i
    yield 'learned-labels', (
        tr(f'The labels “{a}” and “{b}” were both learned. Which labels are covered by a rule for every learned label?',f'Обе надписи «{a}» и «{b}» выучены. На какие из них распространяется правило для всех выученных надписей?'),
        tr(f'The labels “{a}” and “{b}” were both learned. Which labels fall outside a rule for every learned label?',f'Обе надписи «{a}» и «{b}» выучены. Какие из них остаются за пределами правила для всех выученных надписей?')
    ), (tr('Both labels.','Обе надписи.'),tr('Neither label.','Ни одна из двух.'))
    yield 'punctuation', (
        tr(f'The line reads “{a}? {b}!” Which word ends the question?',f'Дана строка «{a}? {b}!» Каким словом заканчивается вопрос?'),
        tr(f'The line reads “{a}! {b}?” Which word ends the question?',f'Дана строка «{a}! {b}?» Каким словом заканчивается вопрос?')
    ), (a,b)
    yield 'index-card', tuple(tr(f'In the index, “{a}” points to page {n} and “{b}” to page {n+3}. Which entry points to page {j}?',f'В указателе «{a}» отсылает к странице {n}, а «{b}» к странице {n+3}. Какая запись отсылает к странице {j}?') for j in (n,n+3)), (a,b)
    yield 'insertion', tuple(tr(f'The list starts as “{a}, {b}”. Insert “{u}” immediately {p} “{a}”. Which entry comes first now?',f'Исходный список «{a}, {b}». Вставьте «{u}» {r} «{a}». Какая запись теперь первая?') for p,r in [('before','прямо перед'),('after','сразу после')]), (u,a)
    yield 'exact-case', tuple(tr(f'The two tags are “{a}” and “{a.upper()}”. When comparing them {mode}, do they match?',f'Даны метки «{a}» и «{a.upper()}». Совпадают ли они при сравнении {m}?') for mode,m in [('with case ignored','без учёта регистра'),('with case sensitivity','с учётом регистра')]), (tr('Yes.','Да.'),tr('No.','Нет.'))
    yield 'obligation', tuple(tr(f'The only instruction says “You {m} copy the word {a}.” Is copying it obligatory?',f'Единственное указание гласит «Вы {r} скопировать слово „{a}“». Обязательно ли его копировать?') for m,r in [('must','обязаны'),('may','вправе')]), (tr('Required.','Обязательно.'),tr('Optional.','По желанию.'))
    yield 'page-limit', tuple(tr(f'A booklet must have at most {n} pages. It has {j} pages. Does it meet this length limit?',f'В брошюре допускается не более {n} страниц. В ней {j} страниц. Соблюдено ли ограничение по объёму?') for j in (n,n+1)), (tr('Within the limit.','В пределах лимита.'),tr('Over the limit.','Сверх лимита.'))
    yield 'two-clocks', tuple(tr(f'The wall clock reads 10:{n:02}. The desk clock is three minutes {p} the wall clock. What time does the desk clock show?',f'На настенных часах 10:{n:02}. Настольные часы {r} на три минуты. Что показывают настольные часы?') for p,r in [('ahead of','опережают настенные'),('behind','отстают от настенных')]), (f'10:{n+3:02}',f'10:{n-3:02}')
    yield 'print-sides', tuple(tr(f'A sheet bears “{a}” on the front and “{b}” on the back. It lies flat with the {p} facing the table. Which word faces up?',f'На лицевой стороне листа напечатано «{a}», на обороте «{b}». Лист лежит на столе {r} вниз. Какое слово обращено вверх?') for p,r in [('back','оборотом'),('front','лицевой стороной')]), (a,b)
    yield 'category-fields', tuple(tr(f'A form lists “{a}” as the requested title and “{b}” as the current title. Which title does the form describe as {m}?',f'В форме «{a}» указано как запрошенное название, а «{b}» как текущее. Какое название в форме обозначено как {r}?') for m,r in [('desired','желаемое'),('already in use','уже используемое')]), (a,b)

def encode(data):
    return json.dumps(data, ensure_ascii=False, separators=(',',':')).encode()

def norm(s):
    return ' '.join(s.split()).casefold()

def audit(rows,keys):
    groups = defaultdict(list)
    stems = Counter()
    for row in rows:
        k=keys[row['id']]
        q,a,b=row['text'].split('\n')
        assert a.startswith('A. ') and b.startswith('B. ') and a[3:]!=b[3:]
        assert all(t==t.strip() and t for t in [q,a[3:],b[3:]])
        groups[k['cluster']].append((q,a[3:],b[3:],k['expected']))
        stems[norm(q)]+=1
    assert len(rows)==len(keys)==len(set(r['text'] for r in rows))==1200
    assert len(stems)==600 and set(stems.values())=={2}
    assert len(groups)==300
    for g in groups.values():
        assert len(g)==4 and len(set(t[0] for t in g))==2
        assert len(set(t[1] for t in g))==2
        assert all((q,b,a,'B' if e=='A' else 'A') in g for q,a,b,e in g)
        assert len(set(a if e=='A' else b for q,a,b,e in g))==2
    counts=Counter((r['lang'],keys[r['id']]['family'],keys[r['id']]['expected']) for r in rows)
    assert len(counts)==40 and set(counts.values())=={30}
    return set(stems)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('out',type=Path)
    parser.add_argument('--previous',type=Path,nargs=2)
    args=parser.parse_args()
    items=[(lang,*case) for lang in WORDS for i in range(15) for case in cases(lang,i)]
    ids=iter(order('ids',1200))
    rows=[]
    keys={}
    for j,k in enumerate(order('clusters',300)):
        lang,family,questions,options=items[k]
        for correct,q in enumerate(questions):
            for left in order(f'{j}-{correct}',2):
                uid=f'B{next(ids):04d}'
                rows.append(dict(id=uid,lang=lang,text=f'{q}\nA. {options[left]}\nB. {options[1-left]}'))
                keys[uid]=dict(expected='A' if correct==left else 'B',cluster=f'C{j:04d}',family=family)
    rows=[rows[k] for k in order('rows',1200)]
    keys={r['id']:keys[r['id']] for r in rows}
    stems=audit(rows,keys)
    if args.previous:
        p,h=args.previous
        for prior in [json.loads(p.read_bytes()),*json.loads(h.read_bytes())[:2]]:
            old={norm(row['text'].splitlines()[0]) for row in prior}
            assert len(prior)==6000 and stems.isdisjoint(old)
            print(len(prior),'prior texts, zero shared stems')
    args.out.mkdir(parents=True,exist_ok=True)
    for filename,value in [('questions.json',rows),('keys.json',keys)]:
        (args.out/filename).write_bytes(encode(value))

if __name__=='__main__':
    main()
