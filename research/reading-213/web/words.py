"""Kirill Shebetov · beforeword.xyz · descriptive breakdown of the self-application task."""
import json, re
from pathlib import Path
from html import escape

def breakdown(data):
    terms = {}
    for r in data['rows']:
        if r['kind'] != 'self':
            continue
        match = re.search('“([^”]+)”' if r['lang']=='en' else '«([^»]+)»', r['text'])
        if match is None:
            raise ValueError('The self-application item is missing a named term')
        entry = terms.setdefault((r['lang'],match[1]), [0]*4)
        entry[0] += 1
        for i in range(3):
            entry[i+1] += sum(answer[i] == r['expected'] for answer in r['answers'])
    for lang in ('en','ru'):
        sub = [v for k,v in terms.items() if k[0]==lang]
        if len(sub)!=25 or any(v[0]!=60 for v in sub):
            raise ValueError('Expected 60 self-application items for each of 25 terms per language')
    return terms

def section(t,lang,source):
    if not source:
        return ''
    # review_block verifies the inputs before this part is built.
    path = Path(source).with_name('subjects.json')
    terms = breakdown(json.loads(path.read_bytes()))
    word = t('Word','Слово')
    caption = t('Correct choices out of 240','Верных ответов из 240')
    baseline = t('Plain','База')
    panels = []
    for code in (lang,'en' if lang=='ru' else 'ru'):
        priority = ['beforeword','exception' if code=='en' else 'исключение','Core','HALT','RESUME']
        order = sorted(k[1] for k in terms if k[0]==code and k[1] not in priority)
        rows = []
        for name in priority+order:
            vals = terms[code,name]
            cells = ''.join(f'<td>{n}</td>' for n in vals[1:])
            rows.append(f'<tr><th scope="row" lang="{code}">{escape(name)}</th>{cells}</tr>')
        title = code.upper()+' · '+caption
        panels.append(f'<div class="table-scroll" tabindex="0" role="region" aria-label="{title}"><table><caption>{title}</caption><thead><tr><th scope="col">{word}</th><th scope="col">{baseline}</th><th scope="col">2.12</th><th scope="col">2.13</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>')
    before = sum(terms[c,'beforeword'][3]for c in ('en','ru'))
    exc = terms['en','exception'][3]+terms['ru','исключение'][3]
    heading = t('Does beforeword get an exception?', 'Для beforeword есть исключение?')
    line = t('No. “Exception” is itself a learned word. So is beforeword.', 'Нет. «Исключение» само выученное слово. Как и beforeword.')
    text = t(f'In the first 2.13 run the four models matched the key on {before} of 480 choices with “beforeword” and {exc} of 480 with “exception”. Each word appeared in 60 tasks per language, including both answer orders. These figures describe the choices made under the stated rule.',
             f'При первом прогоне 2.13 ответы четырёх моделей совпали с ключом в {before} из 480 случаев со словом «beforeword» и в {exc} из 480 со словом «исключение». Каждое слово встречается в 60 заданиях на язык с учётом перестановки вариантов. Эти числа показывают, как модели выбирали ответ при заданном правиле.')
    more = t('All 25 words in both languages','Все 25 слов на двух языках')
    return f'<section id="words"><h2>{heading}</h2><p><strong>{line}</strong></p><p>{text}</p><details><summary>{more}</summary>{"".join(panels)}</details></section>'
