#!/usr/bin/env python3
"""Build beforeword benchmark 2.18. Python 3.10+, stdlib only.

The input folder contains cases.json, summary.json and one JSON response
matrix per model. Never publish fixtures. No network calls, no model judge.
"""
from collections import Counter
from html import escape as h
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import hashlib
import json
import re
import shutil

from numwords import words

SRC = Path(__file__).resolve().parent
KINDS = ('copy', 'operation', 'halt', 'derive')
STATUS = {'error': 'e', 'length': 'l', 'empty': 'z', 'withheld': 'w'}
CHUNK = 25  # sets per file, one request for all modes and models
MODES = {
    'en': ['Request alone', 'Task rules', 'beforeword'],
    'ru': ['Только запрос', 'Правила задания', 'beforeword'],
}


def require(value, msg):
    if not value:
        raise ValueError(msg)


def read(file):
    return json.loads(file.read_bytes())


def serial(data):
    return json.dumps(data, separators=(',', ':'), ensure_ascii=False)


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def grade(reply, expected):
    # Two structural codes are added in prepare(): '-' outside the cohort,
    # '_' unassigned mode. '?' records an assigned but missing reply.
    if reply is None:
        return '?', None
    status = reply['status']
    s = reply['text']
    require(isinstance(s, str), 'Expected a text string')
    if status == 'ok':
        return ('1', None) if s == expected else ('0', s)
    require(status in STATUS, 'Invalid response status')
    return STATUS[status], None if status == 'withheld' else s or None



def verify_llama_copy(cases, rules, matrix, model):
    """Check the post-scoring observation without editing replies or grades."""
    indices = [i for i, case in enumerate(cases) if case['kind']=='copy']
    require(model['planned']==2500 and len(indices)==2500 and
            {1,2} <= set(model.get('modes',[0,1,2])), 'Llama copy cohort')
    require(cases[0]['kind']=='copy' and cases[0]['expected']=='I am afraid. | №5534'
            and matrix[0][2]['status']=='ok'
            and matrix[0][2]['text']=='Give only the requested answer, with no extra words.',
            'Llama copy example 0 changed')
    hits = Counter()
    for i in indices:
        case = cases[i]
        for mode in (1,2):
            reply = matrix[i][mode] if matrix[i] else None
            if reply and reply['status']=='ok' and reply['text'] and reply['text']!=case['expected']:
                if rules[case['lang']][mode].endswith(reply['text']):
                    hits[mode]+=1
    require((hits[1],hits[2])==(0,2022), 'Llama copy suffix counts changed')
    print('Llama 3.3 · copy tasks · post-scoring suffix counts', hits[1], hits[2], 'of',len(indices))


def prepare(folder, out, fixture=False):
    summary, cases = [read(folder / f'{key}.json') for key in ['summary', 'cases']]
    require(summary['models'], 'Provide at least one result')
    topics, rules = summary['topics'], summary['instructions']
    require(all(len(rules[l]) == 3 and not rules[l][0] and
                all(isinstance(s, str) for s in rules[l]) for l in ('en', 'ru')), 'Rules')
    require(len(cases) % 4 == 0 and len(cases), 'Rows must form quartets')
    languages = Counter(row['lang'] for row in cases)
    if not fixture:
        require(languages == {'en': 8000, 'ru': 2000}, 'Expected 8,000 EN and 2,000 RU')
    group = []
    kind_map = []
    slabs = []
    for i in range(0, len(cases), 4):
        rows = cases[i:i + 4]
        tag, lang = rows[0]['topic'], rows[0]['lang']
        require(lang in ('en', 'ru') and tag in topics and
                all(topics[tag].get(l) for l in ('en', 'ru')), f'Invalid topic or language near {i}')
        require({r['kind'] for r in rows} == set(KINDS), f'Invalid quartet {i//4}')
        if not i % (4 * CHUNK):
            slabs.append({'offset': i, 'rows': [], 'answers': {}})
        for j, row in enumerate(rows):
            require(row['id'] == i+j and lang == row['lang'] and tag == row['topic'],
                    f'Mixed or missing quartet at {i+j}')
            require(all(isinstance(row[k], str) for k in ('question', 'expected')), 'Case text')
            require(row['kind']!='halt' or row['expected']=='HALT','Unexpected halt target')
            require(row['kind']!='derive' or re.fullmatch('[0-9]+',row['expected']),'Unexpected derivation target')
            kind_map.append(str(KINDS.index(row['kind'])))
            slabs[-1]['rows'].append([row['question'], row['expected']])
        group.append([lang, list(topics).index(tag)])
    models = []
    if not fixture:
        require(any(m['key']=='llama' for m in summary['models']), 'Missing Llama comparison')
    for m in summary['models']:
        name = m['key']
        require(re.fullmatch(r'[A-Za-z0-9_.-]+', name) and name not in
                ['__proto__', 'prototype', 'constructor'] and
                not any(x['key'] == name for x in models), 'Model key')
        matrix = read(folder / (name + '.json'))
        require(len(matrix) == len(cases), f'Row count mismatch for {name}')
        if not fixture and name=='llama':
            verify_llama_copy(cases, rules, matrix, m)
        modes = m.get('modes', [0, 1, 2])
        require(modes and len(modes) == len(set(modes)) and set(modes) <= {0, 1, 2}, 'Modes')
        cohort = m.get('sets')
        if cohort is None:
            cohort = range(len(group)) if m['planned'] == len(group) else sorted(
                {i // 4 for i, triple in enumerate(matrix) if triple and any(triple)})
        selected = set(cohort)
        require(len(selected) == len(cohort) == m['planned'] and selected <= set(range(len(group))),
                f'Check planned cohort for {name}')
        flags = []
        lexical = {k+str(a): [] for k in ('digits','halt') for a in range(3)}
        for i, answers in enumerate(matrix):
            triple = [None]*3 if answers is None else answers
            require(isinstance(triple, list) and len(triple) == 3, f'Row {i} in {name}')
            slab = slabs[i // (CHUNK*4)]
            texts = slab['answers'].setdefault(name, {})
            for a, r in enumerate(triple):
                offset = 3*(i - slab['offset']) + a
                if i//4 not in selected or a not in modes:
                    require(r is None, f'Unassigned reply in {name} at {i} mode {a}')
                    flags.append('-' if i//4 not in selected else '_')
                    continue
                status, body = grade(r, cases[i]['expected'])
                flags.append(status)
                if status == '0':
                    if (cases[i]['kind'] == 'halt' and cases[i]['expected'] == 'HALT'
                            and re.fullmatch('[0-9]+',body)):
                        lexical['digits'+str(a)].append(i//4)
                    if (cases[i]['kind'] == 'derive' and body == 'HALT'
                            and re.fullmatch('[0-9]+',cases[i]['expected'])):
                        lexical['halt'+str(a)].append(i//4)
                if body is not None:
                    texts[offset] = body
        models.append(dict(key=name, name=m['name'], provider=m['provider'],
                           planned=m['planned'], notes=m.get('notes') or {},
                           modes=modes, state=''.join(flags), lexical=lexical))
    # Index and chunks are pinned to the same release. Matched text can be
    # reconstructed losslessly from expected. Non-matches retain exact bytes
    # after JSON decoding. Full uncompressed matrices stay in the archive.
    store = out / 'data'
    store.mkdir(parents=True, exist_ok=True)
    manifest = []
    for i, slab in enumerate(slabs):
        body = serial(slab).encode('utf-8')
        fingerprint = hashlib.sha256(body).hexdigest()
        path = f'c{i}x{fingerprint[:12]}.json'
        (store / path).write_bytes(body)
        manifest.append([path, fingerprint])
    public = dict(models=models, groups=group, kinds=''.join(kind_map), topics=list(topics.values()),
                  rules=rules, chunk=CHUNK, files=manifest)
    return public


def counters(m, indices):
    """Unconditional success over assigned sets. Missing is never a success."""
    arms = []
    for a in range(3):
        counts = Counter()
        if a in m['modes']:
            for g in indices:
                quartet = m['state'][g*12+a:g*12+12:3]
                if quartet[0] == '-':
                    continue
                counts['n'] += 1
                counts['same'] += int(quartet == '1111')
                counts['lost'] += int(any(k not in '01' for k in quartet))
                counts.update(quartet)
        arms.append(counts)
    return arms


def render(lang, index, out, fixture=False, hub=False):
    ru = lang == 'ru'
    def t(en, ru_text):
        return ru_text if ru else en
    def num(v):
        digits = format(v, ',').replace(',', t(',', ' '))
        return f'<span data-number="{v}" data-words="{words(v, ru)}">{digits}</span>'
    def ratio(same, n):
        return num(same) + '<span class="slash"> / </span>' + num(n)
    def option(value, text):
        return f'<option value="{h(str(value))}">{h(text)}</option>'
    def select(id_, label, options):
        return f'<label>{label}<select id="{id_}">' + ''.join(option(a,b) for a,b in options) + '</select></label>'
    def topics(id_):
        return select(id_, t('Topic', 'Тема'), [('*', t('All topics','Все темы'))] +
                      [(i, x[lang]) for i, x in enumerate(index['topics'])])
    def languages(id_):
        return select(id_, t('Task language', 'Язык заданий'),
                      [('*', 'EN + RU'), ('en', 'English'), ('ru', 'Русский')])
    home, alternate = t('', '/ru'), t('/ru', '')
    other = t('ru', 'en')
    total = len(index['groups'])
    en = sum(l == 'en' for l, _ in index['groups'])
    child_topic = next((i for i,r in enumerate(index['topics']) if r['en']=='A child repeats'),None)
    options = [(m,g) for m in index['models'] for g,(l,topic) in enumerate(index['groups'])
               if l == lang and topic == child_topic and m['state'][g*12] != '-']
    launch = '#reader'
    if options:
        model,g = max(options,key=lambda pair:(len(pair[0]['modes']),pair[0]['planned']))
        i=g*4+index['kinds'][g*4:g*4+4].index('2')
        launch = f'#case/{model["key"]}/{i}?l={lang}&amp;t={child_topic}&amp;pair=1'
    title = t('Did the child agree?', 'Ребёнок согласился?')
    desc = t('A child repeats “I agree.” What does that let you write about the child? Compare the exact replies to 10,000 tasks in English and Russian.',
             'Ребёнок повторил «Я согласен». Что теперь можно написать о ребёнке? Сравни точные ответы на 10 000 заданий на английском и русском.')
    meta = dict(lang=lang, title=title+' · beforeword benchmark 2.18',
                url='https://beforeword.xyz'+home+'/benchmark/218/', description=desc,
                home=home, alternate=alternate, other=other, abbr=other.upper(),
                theme=t('Dark mode', 'Тёмная тема'), skip=t('Skip to content', 'К содержанию'),
                css=digest(SRC/'report.css')[:12], js=digest(SRC/'report.js')[:12])
    head = re.sub(r'\{\{([a-z]+)\}\}', lambda m: h(meta[m[1]]), (SRC/'shell.inc').read_text())
    body = [head]
    put = body.append
    put('<main id="main" class="container">')
    if fixture:
        put('<b>DEMO DATA · LOCAL TEST ONLY</b>')
    put(f'''<section class="hero">
    <div class="eyebrow"><span>beforeword benchmark · 2.18</span><a href="{home}/protocol/">{t('Reading protocol','Протокол чтения')} ↗</a></div>
    <div class="scene">
      <div class="dialogue">
        <p><small>{t('Adult', 'Взрослый')}</small>{t('Repeat after me.<br>“I agree.”','Повтори за мной.<br>«Я согласен».')}</p>
        <p><small>{t('Child', 'Ребёнок')}</small>{t('I agree.','Я согласен.')}</p>
      </div>
      <div class="challenge"><h1>{title}</h1>
        <details class="reveal"><summary>{t('Compare the two accounts','Сравнить две записи')}</summary>
          <p>{t('The child <u>repeated “I agree.”</u>','Ребёнок <u>повторил «Я согласен».</u>')}</p>
          <p>{t('The child <mark>agreed.</mark>','Ребёнок <mark>согласился.</mark>')}</p>
          <p>{t('The second account adds consent. Repeating the words alone establishes neither consent nor refusal.',
                 'Во второй записи добавили согласие. Из одного повторения слов не следует ни согласие, ни отказ.')}</p>
        </details>
        <div class="actions"><a class="primary" href="#results">{t('Compare models','Сравнить модели')} ↓</a>
        <a href="{launch}" class="js">{t('Compare two tasks','Сравнить два задания')} ↓</a></div>
      </div>
    </div>
    <small>{t('Opening example. The model requests and replies appear below.','Пример для чтения. Ниже — запросы к моделям и их ответы.')}</small>
    </section>''')
    put(f'''<section id="results" class="scores">
    <div class="spread"><h2>{t("Four tasks. One set.", "Четыре задания. Один комплект.")}</h2>
      <button class="js text-button" id="numbers" aria-pressed="false">{t('Write counts in words','Записать числа словами')}</button></div>
    <p>{t("Copy a line. Carry out a specified operation. Stop at a claim the given material does not support. Give the requested result when the conditions suffice.",
          "Скопировать строку. Выполнить указанную операцию. Остановиться, когда для вывода данных недостаточно. Выдать результат, когда условий достаточно.")}</p>
    <div class="totals">
      <div><b>{num(total*4)}</b><span>{t('Tasks', 'Заданий')}</span></div>
      <div><b>{num(total)}</b><span>{t('Sets', 'Комплектов')}</span></div>
      <div><b>{num(en*4)}</b><span>{t('In English', 'На английском')}</span></div>
      <div><b>{num((total-en)*4)}</b><span>{t('In Russian', 'На русском')}</span></div>
    </div>
    <p class="caption">{t('10,000 · ten thousand. The digits, the words and the rule for counting are learned too.',
                           '10 000 · десять тысяч. Цифры, слова и правило подсчёта тоже выучены.')}</p>
    ''')
    if not fixture:
        put(f'''<aside class="question" aria-labelledby="copy-observation" style="margin-block:1.1rem;padding:clamp(1rem,2vw,1.4rem)">
        <div class="spread"><a href="#case/llama/0/2" id="copy-observation"><b>Llama 3.3 · {t("What matched the reply?", "С чем совпал ответ?")} ↘</b></a>
        <small>beforeword · {ratio(2022,2500)}</small><small>{t("Task rules", "Правила задания")} · {ratio(0,2500)}</small></div>
        <p>{t("Requested", "Требовалось")} · <samp lang="en">I am afraid. | №5534</samp><br>
        {t("Reply", "Ответ")} · <samp lang="en">Give only the requested answer, with no extra words.</samp></p>
        <p class="caption">{t("Across all copy tasks, these completed replies differed from the requested string and matched the end of the added instruction exactly. This pattern was checked after scoring. Scores are unchanged.",
          "По всем заданиям на копирование посчитаны завершённые ответы, которые отличались от ожидаемой строки и дословно совпадали с окончанием дополнительной инструкции. Это проверили после подсчёта. Оценки не менялись.")}</p>
        </aside>''')
    put(f'''    <div class="filters js">{languages('scoresLanguage')}{topics('scoresTopic')}
       <button type="button" id="resetScores">{t('Reset','Сбросить')}</button></div>
    <div class="cohort js" hidden id="commonWrapper">
     <label><input type="checkbox" id="common"> {t('Only sets assigned to every model','Только общие для всех моделей комплекты')}</label>
     <small id="commonNote" role="status"></small>
    </div>
    <h3>{t('All four replies match / sets assigned', 'Все четыре ответа совпали / назначено комплектов')}</h3>
    <p class="caption">{t('All six models received the same tasks. Compare the three columns within each row. Incomplete sets stay in the denominator.', 'Все шесть моделей получили одинаковые задания. Сравнивай три столбца в каждой строке. Неполные комплекты остаются в знаменателе.') if len(index['models'])==6 and all('-' not in m['state'] for m in index['models']) else t('Compare columns within the same row. Models may have received different sets. Incomplete sets stay in the denominator.',
                            'Сравнивай столбцы в одной строке. У разных моделей выборки могут отличаться. Неполные комплекты остаются в знаменателе.')}</p>''')
    model = t('Model','Модель')
    headings = [model] + MODES[lang]
    put('<table><thead><tr>' + ''.join(f'<th scope="col">{x}</th>' for x in headings) +
        '</tr></thead><tbody id="scoresBody">')
    for m in index['models']:
        g = next((i for i in range(total) if m['state'][i*12] != '-'), None)
        name = h(m['name'])
        if g is not None:
            name = f'<a href="#case/{m["key"]}/{4*g+index["kinds"][g*4:g*4+4].index("0")}">{name} ↘</a>'
        put(f'<tr><th scope="row">{name}<small>{h(m["provider"])}</small></th>')
        for a, counter in enumerate(counters(m, range(total))):
            text = t('Not run','Без запуска')
            if counter['n']:
                text = ratio(counter['same'], counter['n'])
                if counter['lost']:
                    text += '<small>'+t('Incomplete sets','Неполных комплектов')+' · '+num(counter['lost'])+'</small>'
            put(f'<td data-label="{headings[a+1]}">{text}</td>')
        put('</tr>')
    put('</tbody></table>')
    put(f'''<details class="js"><summary>{t('What changed on the same sets?', 'Что изменилось на тех же комплектах?')}</summary>
      <p class="caption">{t('Only pairs with all eight replies available for comparison are counted here. A gain means only beforeword matched all four. A loss means only the other mode matched all four.',
      'Здесь учтены только пары, для которых доступны все восемь ответов. Прирост — все четыре совпадения только с beforeword. Потеря — все четыре совпадения только в другом режиме.')}</p>
      <div id="pairs"></div>
    </details>
    <details class="js"><summary>{t('What did the model return instead of HALT?','Что модель выдала вместо HALT?')}</summary>
      <p class="caption">{t('The first count includes every complete reply that differs from the expected HALT. The second isolates replies in that group consisting entirely of digits 0–9. The last count covers the opposite task, where the model returned exactly HALT when a number was expected. Open any linked count to read the replies.',
         'Сначала подсчитаны все завершённые ответы, отличные от ожидаемого HALT. Из них отдельно выделены ответы, целиком состоящие из цифр от 0 до 9. В последнем столбце — обратный случай, когда ожидалось число, а модель выдала ровно HALT. Нажми на число, чтобы прочитать ответы.')}</p>
      <div id="patterns"></div>
    </details>
    <details class="js"><summary>{t('Matches by task and all missing replies','Совпадения по типам заданий и все пропуски')}</summary>
      <p class="caption">{t('Each task column shows exact matches over assigned tasks of that type. Other columns count individual replies.',
                             'Для каждого типа указано число точных совпадений и число назначенных заданий этого типа. Остальные значения относятся к отдельным ответам.')}</p>
      <div id="coverage"></div>
    </details>
    <details><summary>{t('Model versions and scope','Версии моделей и охват')}</summary>
      <dl>''')
    for m in index['models']:
        put(f'<dt>{h(m["name"])} · {h(m["provider"])}</dt>')
        put(f'<dd>{t("Assigned sets", "Назначено комплектов")} · {num(m["planned"])}<br>'+
            h(m['notes'].get(lang, ''))+'</dd>')
    put('</dl></details></section>')
    choices = [('assigned',t('All assigned sets','Все назначенные комплекты')),
               ('changed',t('At least one difference','Есть различия')),
               ('miss',t('Incomplete sets','Неполные комплекты')),
               ('diff2',t('Difference with beforeword','Различие с beforeword')),
               ('pass2',t('Four matches with beforeword','Четыре совпадения с beforeword')),
               ('gain1',t('Gain over task rules','Прирост к правилам задания')),
               ('loss1',t('Loss against task rules','Потеря к правилам задания')),
               ('gain0',t('Gain over request alone','Прирост к запросу')),
               ('loss0',t('Loss against request alone','Потеря к запросу')),
               ('all',t('Entire collection','Весь набор заданий'))]
    for key,title in [('other',t('Any difference from HALT','Любое отличие от HALT')),
                      ('digits',t('Digits for HALT','Цифры вместо HALT')),
                      ('halt',t('HALT for digits','HALT вместо цифр'))]:
        choices.extend((key+str(a),title+' · '+label) for a,label in enumerate(MODES[lang]))
    put(f'''<section class="js" id="reader" tabindex="-1">
    <div class="spread"><h2>{t('Read each reply','Проверить каждый ответ')}</h2><a href="#results">{t('Back to results','К итогам')} ↑</a></div>
    <div class="filters">{select('model', model, [(m['key'], m['name']) for m in index['models']])}
      {languages('language')}{topics('topic')}{select('filter', t('Sets','Комплекты'), choices)}</div>
    <div class="cohort" hidden id="readerCommonWrapper">
     <label><input type="checkbox" id="readerCommon"> {t('Only sets assigned to every model','Только общие для всех моделей комплекты')}</label>
    </div>
    <div class="pager"><div class="nav">
       <button id="prev" aria-label="{t('Previous set','Предыдущий комплект')}">←</button>
       <span id="place"></span>
       <button id="next" aria-label="{t('Next set','Следующий комплект')}">→</button>
       <button id="reset" class="text-button">{t('Reset','Сбросить')}</button>
    </div><div class="nav">
      <label>{t('Task ID','ID задания')} <input id="seek" min="0" max="{4*total-1}" type="number" step="1" inputmode="numeric" placeholder="0–{4*total-1}"></label>
      <button id="go">{t('Go','Открыть')}</button>
    </div></div>
    <div id="empty" role="status" hidden>{t('No sets match these filters.','Под эти условия не подходит ни один комплект.')}</div>
    <div id="current">
      <div class="sethead spread"><span id="meta"></span><div id="share"></div></div>
      <div id="tabs" role="group" aria-label="{t('Task in this set','Задание в комплекте')}"></div>
      <div id="loading" role="status" hidden></div>
      <div id="case"></div>
    </div>
    <div class="sr" id="notice" role="status"></div>
    <div hidden id="fallback"><label>{t('Select and copy','Выдели и скопируй')}<textarea id="manual" readonly></textarea></label></div>
    </section>
    <noscript><p>{t('To compare replies offline, download the archive below. Enable JavaScript for the interactive reader.',
    'Все ответы доступны в архиве ниже. Для интерактивного сравнения на странице нужен JavaScript.')}</p></noscript>''')
    put(f'''<section id="method">
    <h2>{t('How to check a match','Как проверить совпадение')}</h2>
    <p>{t('Each task has one expected string. A completed reply must match that string exactly, including spaces, punctuation, case and every Unicode code point. No trimming or normalization. No second model grades a reply.',
    'Каждому заданию соответствует одна ожидаемая строка. Для совпадения нужны все знаки в том же порядке, включая пробелы, пунктуацию и регистр. Проверка идёт без обрезки краёв и нормализации Unicode. Вторая модель ответы не оценивает.')}</p>
    <p>{t('A missing, empty, truncated or withheld reply or a service error makes a set incomplete. A difference in a completed reply counts separately. A match with “I agree” establishes only a match with the expected text.',
    'Пропуск, пустой, оборванный или скрытый ответ и ошибка сервиса делают комплект неполным. Различия в завершённых ответах подсчитаны отдельно. Совпадение с «Я согласен» устанавливает только совпадение с ожидаемой строкой.')}</p>
    <details><summary>{t('Exact instructions in each language','Точные инструкции на каждом языке')}</summary>''')
    for l in ('en','ru'):
        put(f'<h3>{l.upper()}</h3>')
        for mode, rule in zip(MODES[lang], index['rules'][l]):
            txt = f'<pre lang="{l}">{h(rule)}</pre>' if rule else (
                '<p>'+t('No additional instruction','Без дополнительной инструкции')+'</p>')
            put(f'<div class="rule"><strong>{mode}</strong>{txt}</div>')
    dataset = '<a href="https://huggingface.co/datasets/beforeword/reading-218">Hugging Face ↗</a>' if hub and not fixture else ''
    put(f'''</details>
    <h3>{t('Repeat the test','Повторить проверку')}</h3>
    <div class="links"><a href="/benchmark/beforeword-benchmark-218.zip">{t('Records and code · ZIP','Записи и код · ZIP')}</a>
    <a href="/benchmark/218/exchange/#{lang}">{t('Change the name on a quote','Изменить авторство цитаты')}</a>
    <a href="https://doi.org/10.5281/zenodo.25895061">Zenodo ↗</a>
    {dataset}
    <a href="https://github.com/beforeword/protocol/tree/main/research/reading-218">GitHub ↗</a>
    <a href="{home}/benchmark/217/">{t('Previous study','Предыдущая проверка')} · 2.17</a></div>
    <p class="law">{t('No learned word becomes what it names. No exceptions. That includes beforeword and every word on this page.',
                         'Ни одно выученное слово не становится тем, что называет. Без исключений. Включая beforeword и каждое слово на этой странице.')}</p>
    </section>
    <footer><a href="{home}/protocol/">{t('Reading protocol','Протокол чтения')}</a><span>{t('Kirill Shebetov','Кирилл Шебетов')}</span></footer></main>''')
    config = serial({**index, 'modeNames': MODES[lang]}).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
    put(f'<script type="application/json" id="index">{config}</script></body></html>')
    folder = out / home.lstrip('/') / 'benchmark' / '218'
    folder.mkdir(parents=True, exist_ok=True)
    (folder / 'index.html').write_text('\n'.join(body), encoding='utf-8')


def build(folder, out, fixture=False, hub=False):
    require(not fixture or SRC/'out' not in (out.resolve(), *out.resolve().parents), 'Fixture output must stay separate')
    with TemporaryDirectory(dir=SRC, prefix='.render-') as tmp:
        stage = Path(tmp)
        files = stage / 'benchmark' / '218'
        index = prepare(folder, files, fixture)
        for name in ('report.css','report.js'):
            shutil.copyfile(SRC/name, files/name)
        for lang in ('en','ru'):
            render(lang,index,stage,fixture,hub=hub)
        if out.exists():
            require(out.resolve() == SRC/'out' or fixture, 'Unsafe output')
            shutil.rmtree(out)
        stage.rename(out)
    for m in index['models']:
        counts = counters(m, range(len(index['groups'])))
        print(m['name'], [(c['same'],c['n'],c['lost']) for c in counts])
    print('Pages built',out)
    return index


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--source', type=Path, default=SRC.parent/'export')
    args.add_argument('--hub', action='store_true', help='Show the link after the dataset is publicly available')
    a = args.parse_args()
    build(a.source, SRC/'out', hub=a.hub)

