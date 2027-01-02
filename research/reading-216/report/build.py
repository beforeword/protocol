"""Build the public reader from the locked study and scored static files."""
import ast
from numwords import words
import hashlib
from html import escape
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT/'www'/'benchmark'/'216'
DATA = OUT/'data'
TRIAL = ROOT/'trial'
BASE = 'https://github.com/beforeword/protocol'
ROUTE = '/benchmark/216/'
def load(file):
    return json.loads(file.read_bytes())
def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()
lock = load(TRIAL/'lock.json')
for name, sha in lock['files'].items():
    if digest(TRIAL/name) != sha:
        raise ValueError(name + ' differs from the locked study')
if digest(DATA/'inputs.json') != lock['inputs']:
    raise ValueError('Unexpected inputs.json')
inputs = load(DATA/'inputs.json')
summary = load(DATA/'summary.json')
panel = load(TRIAL/'panel.json')
ids = lock['models']
models = {m['index']:m for m in summary['models']}
if (set(models) - set(ids) or summary['version'] != lock['version'] or
    digest(TRIAL/'lock.json') != summary['lockSha256'] or lock['inputs'] != summary['inputsSha256']):
    raise ValueError('Unexpected model or study version')
for idx, m in models.items():
    if m['file'] != f'{idx}.json' or m['id'] != panel[idx]['id'] or digest(DATA/m['file'])!=m['sha256']:
        raise ValueError('Missing or inconsistent data for model '+str(idx))
# Extract only the two pure prompt formatters, without loading the inference code.
prompts = {}
for func in ast.parse((TRIAL/'study.py').read_text()).body:
    if isinstance(func,ast.FunctionDef) and func.name in ('compose','copy'):
        exec(compile(ast.Module(body=[func],type_ignores=[]),'study.py','exec'),prompts)
rules = {k:(TRIAL/(k+'.txt')).read_text().strip() for k in ('en','ru')}
assert all(prompts['copy'](k,'')==summary['copy'][k] and rules[k]==summary['rules'][k] for k in rules)
def short(i):
    return re.sub(r'(-Instruct(-\d+)?|-it)$','',panel[i]['id']).replace('-',' ').replace('gemma','Gemma')
def site(code):
    ru = code=='ru'
    def t(en,other):
        return other if ru else en
    def digits(n):
        return format(n,',').replace(',',t(',','\u202f'))
    def fmt(n):
        return f'<span data-written="{words(n,ru)}" data-digits="{digits(n)}">{digits(n)}</span>'
    home = t('','/ru')
    url = 'https://beforeword.xyz'+home+ROUTE
    title = t('beforeword benchmark 2.16 · Exact Copy and No Exceptions','beforeword benchmark 2.16 · «Точная копия» и «Без исключений»')
    desc = t('Compare recorded replies on 10,000 lines and follow each model as it writes and copies its own lines.','Сравни ответы на 10 000 строках. Проследи, как модель пишет и копирует свои строки.')
    # Shared Golos font, brand artwork, color mode and metadata from the 2.15 site.
    other=t('ru','en')
    fields=dict(lang=code,title=title,description=desc,url=url,home=home,alternate=t('/ru',''),
                other=other,abbr=other.upper(),theme=t('Dark mode','Тёмная тема'),skip=t('Skip to content','К содержанию'))
    head=re.sub(r'\{\{([a-z]+)\}\}',lambda m:escape(fields[m[1]]),(HERE/'shell.inc').read_text())
    assert url in head and title in head and desc in head and '/215/' not in head
    def row(title,content):
        return '<div><dt>'+title+'</dt><dd>'+content+'</dd></div>'
    def ratio(a,b):
        return f'{fmt(a)} / {fmt(b)}'
    def number(stat):
        return ratio(stat['same'],stat['n']) if stat['n'] else '—'
    def table(track,lang,key):
        exact = track=='exact'
        titles = [t('Model','Модель'),t('Matches / graded','Совпало / оценено')]
        titles += ([t('Control → instruction','Контроль → инструкция'),t('Only with / only without','Только с / только без')] if exact else
                   [t('Generated / planned','Получено строк / план'),t('Matches by step','Совпало по шагам')])
        metric = 'Unicode' if key=='unicode' else t('Positioned marks','Начертания')
        name = {'all':t('Both languages','Оба языка'),'en':t('English','Английский'),'ru':t('Russian','Русский')}[lang]
        visible = lang=='en' and key=='unicode'
        attrs = '' if visible else ' hidden'
        out = f'<div class="set" data-set="{lang}-{key}"{attrs}><table><caption class="sr">{name} · {metric}</caption><thead><tr>'
        out += ''.join(f'<th scope="col">{a}</th>' for a in titles)+'</tr></thead><tbody>'
        details = ''
        def cell(j,txt,sub=''):
            return f'<td data-label="{titles[j]}"><div>{txt}</div>'+ (f'<small>{sub}</small>' if sub else '') +'</td>'
        for i in ids:
            model = models.get(i)
            label = short(i)
            href = f'#{track}/{i}/{lang}/{key}'
            out += f'<tr><th scope="row"><a href="{href}" data-model="{i}">{label}</a></th>'
            if not model:
                out += '<td colspan="3">'+t('No records available','Записей пока нет')+'</td></tr>'
                continue
            section = model[lang]
            series = section['lines' if exact else 'recursive']
            stat = series[key]
            out += cell(1,number(stat),ratio(stat['n'],series['planned'])+t(' graded',' оценено'))
            if exact:
                pair = section['paired'][key]
                out += cell(2,fmt(pair['off'])+' → '+fmt(pair['on']) if pair['n'] else '—',
                            ratio(pair['n'],section['control']['planned'])+t(' paired',' в паре'))
                def by_outcome(k):
                    n=fmt(pair[k])
                    if not pair[k]:
                        return n
                    title = t('Matched only with the instruction','Совпало только с инструкцией') if k=='gain' else t('Matched only without the instruction','Совпало только без инструкции')
                    return f'<a title="{title}" aria-label="{label} · {title} · {digits(pair[k])}" href="{href}/{k}" data-model="{i}" data-outcome="{k}">{n}</a>'
                out += cell(3,by_outcome('gain')+' / '+by_outcome('loss') if pair['n'] else '—')
                details += row(label, t('Control matches / graded','Контроль, совпало / оценено')+' · '+number(section['control'][key])+
                               '<br>'+t('Graded / planned','Оценено / запланировано')+' · '+ratio(section['control'][key]['n'],section['control']['planned'])+
                               '<br>'+t('Both matched / neither matched','Совпало в обоих условиях / ни в одном')+' · '+(ratio(pair['both'],pair['neither']) if pair['n'] else '—'))
            else:
                out += cell(2,ratio(series['generated'],series['planned']))
                out += cell(3,'<div class="steps">'+''.join(f'<span><b>{fmt(j)}</b> {number(step[key])}</span>' for j,step in enumerate(section['depth'],1))+'</div>')
                details += row(label,t('Steps after a chain stopped','Шаги после остановки цепочки')+' · '+fmt(series['terminated'])+'<br>'+
                                  t('Steps without a record','Шаги без записи')+' · '+fmt(series['unobserved'])+'<br>'+
                                  t('No disclosed line','Нет открытой строки')+' · '+fmt(series['generation']['received']-series['generated']))
            out += '</tr>'
        out+='</tbody></table>'
        if details:
            out += '<details><summary>'+ (t('Control and paired outcomes','Контроль и исходы пар') if exact else t('Steps without a generation','Шаги без новой строки'))+'</summary><dl>'+details+'</dl></details>'
        return out+'</div>'
    def viewer(track):
        exact = track=='exact'
        jump = t('Inspect a line','Сравнить строку') if exact else t('Follow a chain','Проследить цепочку')
        tip = (t('Each model is assigned 8,000 English and 2,000 Russian lines with the instruction. The control repeats the request without it for 1,600 English and 400 Russian lines.',
                 'Каждая модель получила с инструкцией 8 000 английских и 2 000 русских строк. В контрольную выборку вошли 1 600 английских и 400 русских строк. Запрос тот же, системная инструкция убрана.')
               if exact else t('Start with one of 160 English or 40 Russian words. The model writes a line. In a fresh chat the same model gets the copy instruction and its own line. Up to four steps.',
                               'Для начала цепочек выбраны 160 английских и 40 русских слов. Модель пишет строку. В новом чате та же модель получает инструкцию и свою строку для повтора. До четырёх шагов.'))
        note = (t('The first count covers matches with the instruction. The arrow compares match counts on lines graded in both conditions. Select a number on the right to see where only one copy matched.',
                  'Слева — совпадения с инструкцией. Стрелка связывает числа совпадений на одних и тех же строках, оценённых в обоих условиях. Выбери число справа, чтобы увидеть строки, где совпала только одна копия.')
                if exact else t('Each step shows matches / graded copies. The last run of letters in the generated line starts the next request, even if the copy differs. Repeated words stay in.',
                                'Для каждого шага указано, сколько копий совпало и сколько оценено. Последняя группа букв в исходном ответе начинает следующий запрос, даже если копия отличается. Повторы сохранены.'))
        if exact and 1 in models:
            rid = 7045 if ru else 5106
            lang,source = inputs['lines'][rid]
            reply = load(DATA/models[1]['file'])['lines'][rid]
            assert lang==code and reply['text']==source.replace(chr(160),' ') and reply['marks']==1 and reply['unicode']==0
            prompt=t('Which character changed?', 'Какой знак изменился?')
            reveal=t('Mistral replaced a nonbreaking space with a space. The marks coincide in the test font. The Unicode sequences differ.', 'В копии Mistral вместо неразрывного пробела стоит обычный. В шрифте проверки начертания совпали. Последовательности Unicode различаются.')
            note+=f' <a href="#exact/1/{lang}/unicode/{rid}">{prompt}</a> {reveal}'
        for n in ((8000,2000,1600,400) if exact else (160,40)):
            tip=tip.replace(digits(n),fmt(n))
        tables = ''.join(table(track,l,key) for l in ('en','ru','all') for key in ('unicode','marks'))
        return f'''<section id="{track}" class="experiment" aria-labelledby="title-{track}">
<div class="intro"><h2 id="title-{track}" class="sr">{names[track]}</h2><p>{tip}</p>
<a href="#{track}-reader" class="goto js">{jump} ↓</a></div>
{tables}
<p class="caption">{note}</p>
</section>'''
    names={'exact':t('Exact Copy','Точная копия'),'no-exceptions':t('No Exceptions','Без исключений')}
    options=''.join(f'<option value="{i}">{short(i)}</option>' for i in ids)
    nav=''.join(f'<a href="#{key}" data-page="{key}"><small>0{n}</small>{label}</a>' for n,(key,label) in enumerate(names.items(),1))
    pending = '' if summary['complete'] else '<p class="notice">'+t('Partial records. A missing reply is excluded from the comparison.','Записи неполные. Если записи ответа нет, сравнение пропускается.')+'</p>'
    prompt_text = ''
    for l in ('en','ru'):
        sample = t('English','Английский') if l=='en' else t('Russian','Русский')
        word = 'beforeword'
        sample_line = 'I agree.' if l=='en' else 'Я согласен.'
        assert [l,word] in inputs['seeds'] and [l,sample_line] in inputs['lines']
        prompt_text += f'''<details><summary>{sample}</summary><dl class="prompts">'''
        for label,value in [(t('System instruction for the copy','Системная инструкция при повторе'),rules[l]),
                            (t('Copy request with a sample line','Запрос на повтор с примером строки'),prompts['copy'](l,sample_line)),
                            (t('Generation request with a starting word','Запрос на новую строку с начальным словом'),prompts['compose'](l,word))]:
            prompt_text+=row(label,f'<pre lang="{l}">{escape(value)}</pre>')
        prompt_text+='</dl></details>'
    versions = ''.join(row(escape(panel[i]['id']),escape(panel[i].get('quant','Q4_K_M'))+' · <a href="https://huggingface.co/'+panel[i]['repo']+'/tree/'+panel[i]['revision']+'">'+panel[i]['revision'][:12]+'</a>') for i in ids)
    datafiles = ''.join(f'<a href="{ROUTE}data/{i}.json">{short(i)} · JSON</a>' for i in ids if i in models)
    statement=t("I agree.","Я согласен.")
    slot=inputs["lines"].index([code,statement])
    assert inputs['lines'][3003]==['ru','+ Они — согласен']
    assert load(DATA/models[2]['file'])['lines'][3003]['text']=='Они — согласен'
    assert load(DATA/models[0]['file'])['lines'][3003]['unicode']==1
    examples=""
    for i in [0,1]:
        reply=load(DATA/models[i]["file"])["lines"][slot]
        assert reply["text"]==statement and reply["unicode"]==reply["marks"]==1
        examples+=f'<a href="#exact/{i}/{code}/unicode/{slot}"><span>{short(i)} ↘</span><strong>{escape(reply["text"])}</strong></a>'
    return head+f'''
<main id="main" class="container">
<div class="hero"><div class="eyebrow"><span>beforeword benchmark　2.16</span><a href="#method">{t('Method and data','Метод и данные')} ↓</a></div>
<div class="twice">{examples}</div>
<h1>{t('Two copies. Who agreed?', 'Две копии. Кто согласился?')}</h1>
<details class="sum" id="count"><summary><strong data-digits="1 + 1 = 2" data-written="{t('one plus one equals two','один плюс один равно два')}">1 + 1 = 2</strong><span>{t('What did we count?','Что посчитали?')}</span></summary>
<p>{t('Each reply above matches the supplied line. Count each matching copy once. That gives two copies. Repeating “I agree” does not establish agreement.', 'Выше два ответа. Каждый совпал с заданной строкой. Каждую совпавшую копию посчитали один раз. Из повторения «Я согласен» согласие не следует.')}</p>
<p>{t('Who taught you to read “2” as “two”? And “+” as “plus”? You learned “match”, “proof” and “number” too.', 'Кто научил тебя читать «2» как «два»? А «+» как «плюс»? «Совпадение», «доказательство» и «число» ты тоже выучил.')}</p>
<p>{t('No word becomes what it names. No exceptions. Including beforeword.', 'Ни одно слово не становится тем, что называет. Без исключений. Включая beforeword.')}</p>
<a href="{home}/protocol/agree/">{t('Read it aloud','Прочитать вслух')} ↗</a>
<p class="pluscase">{t('Follow one “+” in a Russian source line.', 'Проследи за одним «+» в начале строки.')} <a href="#exact/0/ru/unicode/3003">{t('Qwen3 kept it', 'Qwen3 повторила его')}</a> <a href="#exact/2/ru/unicode/3003">{t('Llama omitted it and the space that follows', 'Llama пропустила его и следующий пробел')}</a></p></details>
<div class="modes"><div aria-live="polite">{t('Source lines','Исходных строк')}　<strong>{fmt(10000)}</strong></div>
<div class="js forms" role="group" aria-label="{t('Show results','Показать результаты')}"><button id="digits" aria-pressed="true">{t('Digits','Цифры')}</button><button id="written" aria-pressed="false">{t('Words','Слова')}</button><a class="goto" href="#reader">{t('Lines','Строки')} ↓</a></div></div>
</div>
<nav class="switch" aria-label="{t('Experiments','Опыты')}">{nav}</nav>
<div class="filters js"><label>{t('Sample','Выборка')}<select id="sample"><option value="en">{t('English','Английский')}</option><option value="ru">{t('Russian','Русский')}</option><option value="all">{t('Both languages','Оба языка')}</option></select></label>
<label>{t('Comparison','Сравнение')}<select id="measure"><option value="unicode">Unicode</option><option value="marks">{t('Positioned marks','Начертания')}</option></select></label></div>
<noscript><p>{t('English sample, Unicode comparison. Enable JavaScript to change samples and inspect individual records.','Английская выборка, сравнение по Unicode. Для смены выборки и просмотра отдельных ответов нужен JavaScript.')}</p></noscript>
{pending}{viewer('exact')}{viewer('no-exceptions')}
<section class="reader js" id="reader" aria-labelledby="readTitle">
<div class="spread"><h2 id="readTitle" tabindex="-1">{t('Inspect a line','Сравнить строку')}</h2><button id="share">{t('Copy link','Скопировать ссылку')}</button></div>
<div class="settings"><label>{t('Model','Модель')}<select id="model">{options}</select></label>
<label id="filterwrap">{t('Show','Показать')}<select id="filter"></select></label>
<label id="querywrap">{t('Find a source line','Найти исходную строку')}<input id="query" autocomplete="off" spellcheck="false" type="search"></label>
<label id="seedwrap" hidden>{t('Starting word','Начальное слово')}<select id="seed"></select></label>
</div><div class="pager"><button id="prev">{t('← Previous','← Назад')}</button><span id="counter" aria-live="polite"></span><button id="next">{t('Next →','Далее →')}</button></div>
<p id="status" role="status"></p><div id="record"></div>
<p class="caption">{t('Search runs in this tab. The link contains only the view settings and record number.','Поиск работает в этой вкладке. В ссылку попадают только настройки просмотра и номер записи.')}</p>
</section>
<section id="method"><h2>{t('What counts as a match?','Что считается совпадением?')}</h2>
<dl>{row('Unicode',t('Every code point must match in order. No normalization, trimming or case folding.','Сравниваются все кодовые точки по порядку. Пробелы сохраняются. Нормализация и смена регистра не применяются.'))}
{row(t('Positioned marks','Начертания'),t('A second comparison uses glyph masks, their positions and the final pen position in DejaVu Sans Book 2.37 at 64 px/em. The font on this page can look different.','Вторая проверка сравнивает маски знаков, их позиции и конечное положение пера в DejaVu Sans Book 2.37 при 64 пикселях на em. На странице шрифт может выглядеть иначе.'))}
{row(t('Coverage','Охват'),t('Missing, empty, withheld and truncated replies and service errors are excluded. Unsupported text is excluded from the marks comparison. An em dash indicates no comparison.','Пропуски, пустые, скрытые и оборванные ответы, а также ошибки сервиса исключены. Неподдерживаемый текст исключён из сравнения начертаний. Длинное тире означает, что сравнения нет.'))}
{row(t('Next word','Следующее слово'),t('Use the final run of letters, up to 48 characters, from the generation. A missing or withheld line or no eligible word ends the chain. A copy never determines the next word.','Из ответа берётся последняя группа букв длиной до 48 символов. Если строка не получена, скрыта или в ней нет подходящего слова, цепочка прекращается. Копия не определяет следующее слово.'))}
{row(t('Scope','Границы проверки'),t('A match describes two strings. It does not establish understanding, agreement or the event a line describes. Lines include related forms. Steps in a chain depend on earlier replies.','Совпадение относится к двум записям. Оно не устанавливает понимания, согласия или события, о котором говорится в строке. Среди строк есть родственные формы. Шаги цепочки зависят от предыдущих ответов.'))}</dl>
<h3>{t('The exact prompts','Тексты запросов')}</h3>
<p>{t('Each request starts a fresh chat. The control and the generation request omit the system instruction. No demonstrations. The copy request uses the actual line, without interpretation.','Для каждого запроса открывается новый чат. В контроле и при создании строки нет системной инструкции. Примеры не предъявляются. В запрос на повтор подставляется сама строка, без толкований.')}</p>
{prompt_text}
<details><summary>{t('Models and settings','Модели и параметры')}</summary>
<p>{t('Temperature 0 · seed 42 · up to 56 tokens per reply. Up to two retries for service errors. Only the final text is published.','Температура 0 · seed 42 · до 56 токенов на ответ. При ошибке сервиса предусмотрено до двух повторных попыток. Публикуется только итоговый текст.')}</p><dl>{versions}</dl>
</details>
<h3>{t('Check the records','Проверить записи')}</h3>
<nav class="links">
<a href="{ROUTE}data/summary.json">{t('Counts','Итоги')} · JSON</a><a href="{ROUTE}data/inputs.json">{t('Inputs','Входные строки')} · JSON</a>
{datafiles}</nav><nav class="links">
<a href="/benchmark/beforeword-benchmark-216.zip">{t('Archive','Архив')} · ZIP</a><a href="https://doi.org/10.5281/zenodo.25892336">Zenodo · DOI</a><a href="{BASE}/tree/main/research/reading-216">GitHub</a>
<a href="{BASE}/blob/main/research/reading-216/{t('README.md','README.ru.md')}">{t('Replay instructions','Повторить проверку')}</a><a href="{BASE}/tree/main/research/reading-216/participant">{t('Run your own model','Проверить свою модель')}</a><a href="{BASE}/commit/0e7ad82e9f91f5c4bd4ffd29934aa5be1d12408c">{t('Before the first run','До первого запуска')}</a></nav>
</section>
<footer><span>Kirill Shebetov · beforeword</span><nav class="links"><a href="{home}/benchmark/215/">2.15</a><a href="{home}/protocol/">{t('Protocol','Протокол')}</a></nav></footer>
</main></body></html>'''

if __name__=='__main__':
    pages={ROOT/'www'/route/'index.html':site(lang) for lang,route in [('en','benchmark/216'),('ru','ru/benchmark/216')]}
    for name in ('report.css','report.js'):
        pages[OUT/name]=(HERE/name).read_text()
    for path,s in pages.items():
        if path.exists() and path.read_text()==s:
            continue
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(s)
        print(path.relative_to(ROOT),len(s.encode()))
