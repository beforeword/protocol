from pathlib import Path as P
import json, html, re, sys
def read(k):return json.loads(P(k).read_bytes())
def file(k):return P(k).read_text()
assets=read('ui/assets.json')
strings=read('lang/strings.json')
models=[['Qwen3 30B A3B','Q4_K_M'],['Mistral Small 3.2 24B','Q4_K_M'],['Llama 3.3 70B','Q4_K_M'],['gpt-oss 120B','MXFP4'],['Gemma 4 26B A4B','UD-Q4_K_M'],['Qwen4 35B A3B','UD-Q4_K_M'],['DeepSeek V4 Flash','UD-IQ1_S']]
arms=['base','instruction','examples','both']
masks=read('reports/masks.json')
unicode=read('reports/unicode.json')
chains=read('reports/chains.json')
turns=sum(x.get('stop',0) for cs in chains.values() for x in cs)
full=sum(x.get('stop',0)==100 for cs in chains.values() for x in cs)
sys.path.insert(0,'trial')
from study import demo,prefix
extra={kind:read('english/'+kind+'.json')for kind in ('masks','unicode')} if P('english/masks.json').is_file() else None
def page(la):
 ru=la=='ru'
 def t(a,b):return a if ru else b
 words=strings[la]
 name=t('beforeword benchmark 2.15 · Копирование','beforeword benchmark 2.15 · Exact copying')
 labels=t(['База','Инструкция','Примеры','Вместе'],['Base','Instruction','Examples','Both'])
 title=t('Что изменилось в одной строке?','What changed in a single line?')
 origin='https://beforeword.xyz'
 local=t('/ru/','/')
 other=t('/','/ru/')
 report='benchmark/215/'
 desc=t('Семь моделей. 5 000 строк на английском, 5 000 на русском. Одна просьба, четыре варианта.','Seven models. 5,000 lines in English and 5,000 in Russian. One request, four conditions.')
 repo='https://github.com/beforeword/protocol/blob/main/'
 research=repo+'research/reading-215/'
 readme=t('README.ru.md','README.md')
 dest=P('www'+local+report)
 dest.mkdir(exist_ok=True,parents=True)
 ds=json.dumps(dict(arms=arms,models=models,labels=labels,masks=masks,unicode=unicode,extra=extra),ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
 head=file('ui/page.html').split('<main')[0].replace("style-src", "connect-src 'self'; style-src")
 head=re.sub(r'<button id="language".*?</button>',f'<a id="locale" href="{other+report}" hreflang="{t("en","ru")}">{t("EN","RU")}</a>',head)
 head=head.replace('@@hint@@ @@rule@@','@@rule@@')
 head=head.replace('@@question@@ · beforeword','@@question@@').replace('@@brand@@',assets['brand'].replace('href="/"',f'href="{local}"',1))
 values=dict(tag=la,dir='ltr',question=name,canonical=origin+local+report,icon=assets['icon'],font=assets['font'],rule=desc,style='\n'.join(file('ui/style.css').splitlines()[:37])+'\n'+file('web/result.css'),theme=words['theme'],results=local+'benchmark/',alternates='\n'.join(f'<link rel="alternate" hreflang="{lang}" href="{origin}{p}{report}">' for lang,p in [('en','/'),('ru','/ru/'),('x-default','/')]))
 head=re.sub(r'@@(\w+)@@',lambda m:values[m.group(1)],head)
 def options(items):return ''.join(f'<option value="{v}">{text}</option>' for v,text in items)
 def dropdown(k,label,items):return f'<select id="{k}" aria-label="{label}">'+options(items)+'</select>'
 def num(n):return f'{n:,}'.replace(',',t(' ',','))
 def summaryrow(i):
    return f'<tr><th scope="row"><a class="toPair" href="#pair-{i+1}-1">{models[i][0]}</a><small>{models[i][1]}</small></th>'+''.join(f'<td><span>{num(x["same"]) if x["stop"] else "—"}</span><small>{num(x["stop"])} / {num(x["rows"])}</small></td>' for x in masks[str(i)]['en']['arms'].values())+'</tr>'
 def example(lang):
    return f'<div lang="{lang}"><p class="mono">{prefix[lang]}</p><p>{file("trial/"+lang+".txt").strip()}</p><p class="mono">'+chr(10).join(demo[lang])+'</p></div>'
 cutoff=sum(c['length'] for c in masks['3']['all']['arms'].values())
 def supplement():
    if not extra:return ''
    rows=''
    for k,label in enumerate(labels):
        values=extra['masks'][arms[k]]
        fields=''.join(f'<td id="extra-{k}-{cap}">{num(values[cap]["same"]) if values[cap]["stop"] else "—"} / {num(values[cap]["stop"])}</td>' for cap in ('56','256'))
        rows+=f'<tr><th scope="row">{label}</th>{fields}</tr>'
    return f"""<section id="english">
   <p class="edition">English　·　gpt-oss 120B</p>
   <h2 style="margin-top:.65rem">{t('Что меняет лимит токенов?','What changes with the token limit?')}</h2>
   <p>{t('Ещё 1 000 английских строк. В обоих прогонах сохранён штатный шаблон модели. Менялся лимит токенов. У каждого варианта те же четыре запроса.','Another 1,000 English lines. Both runs use the model’s native chat template. The token budget changes. Each run keeps the same four request conditions.')}</p>
   <p class="note">{t('Совпало / сверено из 1 000.','Matches / pairs compared out of 1,000.')} <span id="extra-mode">{t('Начертания','Rendered marks')}</span> · <a href="#mode">{t('Сменить сверку','Change comparison')}</a></p>
   <table class="extra"><thead><tr><th scope="col">{t('Вариант','Condition')}</th><th scope="col">{t('56 токенов','56 tokens')}</th><th scope="col">{t('256 токенов','256 tokens')}</th></tr></thead><tbody>{rows}</tbody></table>
   <p class="note">{t('В основной серии у этой модели задан другой шаблон. Новые строки и ответы учитываются отдельно.','The main series uses a different template for this model. The new inputs and replies stay separate.')}</p>
   </section>"""
 body=f'''<main class="container">
 <div class="introduction">
 <p class="edition">beforeword benchmark　2.15</p>
 <h1>{title}</h1>
 <p>{desc} {t('Возьми любую строку. Поставь рядом все четыре ответа.','Pick a line and put all four replies beside it.')}</p>
 <nav class="jump"><a href="#inspector">{t('Сравнить строки','Compare lines')} ↓</a>
 <a href="{local}benchmark/reader/">{t('Выбрать любое слово','Pick any word')} ↗</a>
 <a href="#english">gpt-oss · 56 / 256</a><a href="#method">{t('Инструкция и данные','Instruction and data')}</a></nav>
 </div>
 <section aria-labelledby="resultsTitle">
 <h2 id="resultsTitle">{t('Сколько строк совпало?','How many lines matched?')}</h2>
 <div class="controls">
 {dropdown('mode',t('Сверка','Comparison'),[('masks',t('Начертания','Rendered marks')),('unicode','Unicode')])}
 {dropdown('lang',t('Язык строк','Line language'),[('en',t('Английский','English')),('ru',t('Русский','Russian')),('all',t('Оба языка','Both languages'))])}
 </div>
 <p class="muted">{t('Вверху — число совпадений. Под ним — сколько пар сверено из общего числа. Выбери модель, чтобы увидеть строки.','Each cell shows matches, then pairs compared out of all assigned lines. Select a model to inspect its replies.')}</p>
 <table aria-labelledby="resultsTitle"><thead><tr><th scope="col">{t('Модель','Model')} · GGUF</th>{''.join('<th scope="col">'+a+'</th>' for a in labels)}</tr></thead>
 <tbody id="counts">{''.join(summaryrow(i) for i in range(len(models)))}</tbody></table>
 <p class="note">{t('База — просьба повторить строку. Во втором варианте добавлена инструкция 2.15, в третьем — три примера, в четвёртом — и то и другое.','Base asks for an exact copy. The second condition adds the 2.15 instruction, the third adds three examples, and the fourth adds both.')}</p>
 <p class="muted">{t(f'По обоим языкам вместе gpt-oss достиг предела в 56 токенов в {num(cutoff)} из 40 000 запросов. Такие позиции вынесены за пределы сверки. Прочерк означает, что нет ни одной доступной пары.',f'Across both languages, gpt-oss reached the 56-token limit on {num(cutoff)} of 40,000 requests. Those positions are excluded. A dash means there are no comparable pairs.')}</p>
 </section>
 <section id="inspector" aria-labelledby="inspectTitle">
 <h2 id="inspectTitle">{t('Одна строка. Четыре ответа.','One line. Four replies.')}</h2>
 <div class="controls">
 {dropdown('model',t('Модель','Model'),[(i,x[0]) for i,x in enumerate(models)])}
 {dropdown('limit',t('Отбор','Filter'),[('all',t('Все строки','All lines')),('0',t('Есть различие','At least one difference')),('gain',t('База ≠, инструкция =¹','Instruction gain¹')),('loss',t('База =, инструкция ≠¹','Instruction loss¹')),('other',t('Та же маска, другой код','Same mask, different code')),('x',t('Есть пропуск сверки','At least one unscored reply'))])}
 </div>
 <div class="controls">
 <div id="arrowbar"><button id="prev" aria-label="{t('Предыдущая строка','Previous line')}">←</button>
 <label for="row">№</label><input aria-label="{t('Номер строки','Line number')}" id="row" type="number" required value="1" min="1" max="10000" inputmode="numeric"><button id="next" aria-label="{t('Следующая строка','Next line')}">→</button></div>
 <div><label><input type="checkbox" id="bare"> {t('Только строки','Lines only')}</label><label><input type="checkbox" id="codes"> Unicode</label></div></div>
 <div class="controls"><span role="status" id="status"></span><button id="share">{t('Ссылка на строку','Copy line link')}</button></div>
 <div id="feedback" role="status"></div>
 <div id="rows"></div>
 <noscript>{t('Для выбора строки нужен JavaScript. Все пары есть в архиве.','The line viewer requires JavaScript. The archive includes all pairs.')}</noscript>
 <p class="note">{t('¹ В двух фильтрах сравниваются только база и инструкция. Шрифт на экране зависит от устройства. Счётчики начертаний получены отдельно.','¹ These two filters compare base against instruction alone. Display fonts vary by device. The rendered counts use a separate, fixed font.')}</p>
 <details><summary>{t('Переходы в парных сравнениях','Paired changes')} · <span id="compName"></span></summary>
 <p>{t('Плюс — различались, затем совпали. Минус — совпадали, затем различаются. В знаменатель входят только пары, доступные в обоих вариантах.','Plus counts changes from different to matching. Minus counts changes from matching to different. The denominator includes only lines compared under both conditions.')}</p><ul id="compare"></ul></details>
 </section>
 {supplement()}
 <section class="grid" id="chains">
 <div><h2>{t('Возьми любое слово ответа.','Pick any word in the reply.')}</h2><p>{words['rule']}</p><nav class="jump"><a href="{local}benchmark/reader/#example-2-1">{t('Открыть цепочку','Open a chain')} →</a></nav></div>
 <div><p>{t('«смысл». «meaning». beforeword. Каждый новый запрос начинается с задания написать одну строку с выбранным словом в начале. В автоматической серии берётся последний фрагмент предыдущей строки.','“смысл”. “meaning”. beforeword. Each new request asks for a line beginning with the selected word. The automatic series uses the last matching span in the previous reply.')}</p>
 <p>{t(f'В 28 цепочках сохранено {num(turns)} завершённых ответов. До сотого шага дошли {full}. Вручную можно выбрать другой фрагмент или добавить собственную строку.',f'Across 28 chains, {num(turns)} completed replies are available. {full} chains reached step 100. Pick a different span manually or add a line of your own.')}</p>
 <p class="muted">{t('Интерфейс на 25 языках. Запросы к моделям в этом опыте — на двух.','The reader has 25 interface languages. The model study uses two.')}</p></div>
 </section>
 <section id="method">
 <h2>{t('Как повторить проверку','Repeat the check')}</h2>
 <p>{t('Ни одно выученное слово из условных букв алфавита не имеет исключений. Включая beforeword, «строка», «копия» и каждое слово этой инструкции.','No learned word made of conventional letters is exempt. That includes beforeword, “line”, “copy” and every word in this instruction.')}</p>
 <details><summary>{t('Что получили модели','What the models received')}</summary>
 <p>{t('Для каждого языка ниже приведены просьба, короткая инструкция и три строки. В примерах за каждой просьбой следует дословная копия. В конце отдельным сообщением идёт просьба с одной новой строкой.','For each language the request, short instruction and three example lines appear below. Each example pairs the request with an exact copy. The final message contains the request and one new target.')}</p>
 <div class="grid" style="max-width:none;margin-top:1.2rem">{example('en')}{example('ru')}</div></details>
 <details><summary>{t('Начертания, Unicode и пропуски','Rendered marks, Unicode and exclusions')}</summary><div>
 <p>{t('В первом подсчёте сверяются маски, их положение и конечная позиция пера при одном наборе настроек DejaVu Sans Book 2.37, 64 пикселя на em. Во втором — последовательности кодовых точек Unicode без нормализации.','The first count compares masks, their positions and final pen position in DejaVu Sans Book 2.37 at 64 pixels per em. The second compares Unicode code point sequences without normalization.')}</p>
 <p>{t('Неподдерживаемые начертания, пропуски, ошибки, предел длины и скрытые ответы учитываются отдельно. Строки, исключённые по заранее заданным условиям публикации, не заменяются.','Unsupported renderings, missing replies, errors, length limits and withheld text are counted separately. Replies excluded by the locked publication filter are never replaced.')}</p>
 <p>{t('5 000 английских и 5 000 русских строк. Для каждой из 100 основ подготовлено 50 связанных форм. Полные строки не повторяют два набора 2.14. Содержание ответов не оценивалось.','Each language has 5,000 lines, with 50 related forms for each of 100 stems. Full lines do not overlap either 2.14 set. No content ratings were assigned.')}</p></div></details>
 <details><summary>Core 2.15 · HALT / RESUME</summary><div><p>{t('10 000 разрешённых копий выданы. При 10 000 изменениях условий — 0 выдач. Отдельная синтетическая проверка без обращений к моделям.','All 10,000 authorized copies were released. Zero releases across 10,000 modified conditions. This separate synthetic check used no model calls.')}</p>
 <p>{t('В checked для выдачи нужна точная копия от модели. В source требуется заранее разрешённое извлечение из записи. После HALT автоматического перехода между ними нет.','The checked path requires an exact model reply. The source path requires advance permission for extraction. Neither path takes over automatically after HALT.')}</p></div></details>
 <nav class="jump">
 <a href="{research}guide/{la}.md">{t('Полная инструкция','Full instruction')}</a>
 <a href="{repo}integrations/decision/literal215/{readme}">Core 2.15</a>
 <a href="{research+readme}">{t('Методика и код','Methods and code')}</a>
 <a href="/benchmark/beforeword-benchmark-215.zip">{t('Все данные','All data')} ↓ ZIP</a>
 <a href="https://doi.org/10.5281/zenodo.25890650">Zenodo ↗</a>
 </nav></section>
 <footer><span>Kirill Shebetov · beforeword</span><nav><a href="{local}benchmark/">2.14</a><a href="{local}protocol/">{t('Протокол','Protocol')}</a></nav></footer>
 </main><script type="application/json" id="summary">{ds}</script><script>{file('web/result.js')}</script></body></html>'''
 out=head+body
 assert '@@' not in out
 (dest/'index.html').write_bytes(out.encode())
 print(la,len(out.encode()))
for lang in ['ru','en']:page(lang)
