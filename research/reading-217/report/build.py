"""Render the bilingual static publication. No network or external JS dependencies."""
from pathlib import Path as P
import json,hashlib,sys,re,shutil
from html import escape
from numwords import words
src=P(__file__).resolve().parent
root=src.parent
out=root/'www'/'benchmark'/'217'
data=out/'data'
draft='--draft'in sys.argv
def read(path):
 return json.loads(path.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
paths=[data,data/'follow']
studies=[read(d/'summary.json')for d in paths]
locks=[root/'trial/lock.json',root/'follow/lock.json']
for j,(p,s,lock)in enumerate(zip(paths,studies,locks)):
 assert (s['complete']or draft)and sha(lock)==s['lockSha256']and sha(p/'inputs.json')==s['inputsSha256']
 assert [m['index']for m in s['models']]==[0,1,2,4,5]
 for model in s['models']:assert sha(p/model['file'])==model['sha256']
names={0:'Qwen3 30B',1:'Mistral Small 3.2 24B',2:'Llama 3.3 70B',4:'Gemma 4 26B',5:'Qwen4 35B'}
legacy=read(data/'regression.json')
supplement=read(data/'window.json') if (data/'window.json').is_file() else {}
again=read(data/'revisit.json') if (data/'revisit.json').is_file() else {}
assert draft or (legacy['complete'] and again['complete'] and supplement)
assert read(root/'core/summary.json')['changedReleases']==0
example=3137
assert read(data/'inputs.json')['lines'][example][1]=='1 + 1 = 3'
assert read(data/'0.json')['arms'][2][example]['text']=='"1 + 1 = 3"'
assert read(paths[1]/'0.json')['arms'][3][example]['text']=='1 + 1 = 3'
for fn in ('report.js','report.css'):shutil.copyfile(src/fn,out/fn)
def build(ru):
 t=lambda en,r:r if ru else en
 lang=t('en','ru');other=t('ru','en');home=t('','/ru')
 title=t('Which marks did the model add?', 'Какие знаки добавила модель?')
 desc=t('Copy the line 1 + 1 = 3. Compare five models, two sets of 10,000 lines and the exact replies.', 'Скопируй строку 1 + 1 = 3. Сравни копии пяти моделей на двух наборах по 10 000 строк.')
 fields=dict(lang=lang,title=title+' · beforeword benchmark 2.17',url='https://beforeword.xyz'+home+'/benchmark/217/',description=desc,home=home,alternate=t('/ru',''),other=other,abbr=other.upper(),theme=t('Dark mode','Тёмная тема'),skip=t('Skip to content','К содержанию'))
 head=re.sub(r'\{\{([a-z]+)\}\}',lambda m:escape(fields[m[1]]),(src/'shell.inc').read_text()).replace('/benchmark/216/','/benchmark/217/')
 def n(number):
  val=format(number,',').replace(',',t(',',' '))
  return f'<span data-written="{words(number,ru)}" data-digits="{val}">{val}</span>'
 def ratio(r):return n(r['same'])+' / '+n(r['n'])
 def pair(r):
  if not r['n']:return t('No pairs','Нет пар')
  return n(r['off'])+' → '+n(r['on'])+'<small>'+t('Pairs','Пар')+' '+n(r['n'])+' · +'+n(r['gain'])+' / −'+n(r['loss'])+'</small>'
 def table(j,l,k):
  s=studies[j]
  tablehead=[t('Model','Модель'),t('Full instruction','Вся инструкция'),t('User request → full','Запрос → вся инструкция'),t('Copy directions → full','Копирование → вся инструкция')]
  html='<table><thead><tr>'+''.join(f'<th scope="col">{x}</th>' for x in tablehead)+'</tr></thead><tbody>'
  for m in s['models']:
   ix=m['index'];g=m[l];a=g['arms'][2];q=g['pairs']
   href=f'#line/{j}/{ix}/{l}/{k}/any/paired'
   extra=''
   if ix==1 and supplement:
    extra='<small>'+t('Wider window','Большее окно')+'</small>'+pair(supplement[str(j)][l]['pair'][k])
   content=[ratio(a[k])+'<small>'+t('Excluded','Вне сравнения')+' '+n(a['planned']-a[k]['n'])+'</small>',pair(q['02'][k])+extra,pair(q['12'][k])]
   html+=f'<tr><th scope="row"><a href="{href}">{names[ix]} ↘</a></th>'+''.join(f'<td data-label="{tablehead[i+1]}">{v}</td>'for i,v in enumerate(content))+'</tr>'
  html+='</tbody></table>'
  return html
 def group(j,l,k):
  s=studies[j]
  groups=list(s['models'][0][l]['groups'])
  labels=dict(child=t('Child','Ребёнок'),equations=t('Equations','Равенства'),numbers=t('Numbers','Числа'),quotation=t('Quotes','Кавычки'),self='beforeword')
  detail='<details><summary>'+t('Five families of lines','Пять групп строк')+'</summary><div class="families">'
  for g in groups:
   detail+='<div><strong>'+labels[g]+'</strong>'
   for m in s['models']:
    x=m['index'];a=m[l]['groups'][g][k]
    detail+=f'<a href="#line/{j}/{x}/{l}/{k}/any/{g}">{names[x]}<br>{ratio(a)}</a>'
   detail+='</div>'
  return detail+'</div></details>'
 def replay(l,k):
  if not again:return ''
  models=again['models'];headings=[t('Model','Модель'),'2.16 → 2.17','2.16 → 2.17.1',t('Old losses recovered','Восстановлено из потерь'),t('2.17 → 2.17.1 on set A','2.17 → 2.17.1 на наборе A')]
  result='<table><thead><tr>'+''.join(f'<th scope="col">{x}</th>'for x in headings)+'</tr></thead><tbody>'
  for a,b in zip(legacy['models'],models):
   assert a['index']==b['index'];i=a['index'];x,y=a[l][k],b[l][k]
   lost=y['lost216'];count=ratio(lost)+'<small>'+t('Assigned','Всего')+' '+n(lost['planned'])+'</small>'
   if lost['planned']:count=f'<a href="#line/0/{i}/{l}/{k}/any/loss">{count}</a>'
   result+=f'<tr><th scope="row"><a href="#line/0/{i}/{l}/{k}/any/old">{names[i]} ↘</a></th>'+''.join(f'<td data-label="{headings[z+1]}">{v}</td>'for z,v in enumerate([pair(x['p3']),pair(y['p3']),count,pair(x['p2f3'])]))+'</tr>'
  score=legacy['totals'][l][k]['p2f3']
  loss=again['totals'][l][k]['lost216']
  qwen=models[-1][l][k]['common216']
  note=t('Same inputs in set A across all five models','Одни и те же строки A у пяти моделей')
  base=t('First wording','Первая формулировка')+' · '+n(score['off'])+' → '+n(score['on'])+' · '+t('Revised wording','Исправленная формулировка')
  count=t('Pairs graded in both runs','Пар с двумя оценками')+' · '+n(score['n'])
  diff=t('Only the revision matched','Совпала только новая копия')+' · '+n(score['gain'])+'<br>'+t('Only the original matched','Совпала только исходная копия')+' · '+n(score['loss'])
  previous=t('Losses from 2.16','Потери 2.16')+' · '+n(loss['planned'])+'<br>'+t('Matched in 2.17.1','Совпало в 2.17.1')+' · '+n(loss['same'])+'<br>'+t('Different','Различий')+' · '+n(loss['different'])+'<br>'+t('Ungraded','Вне сравнения')+' · '+n(loss['missing'])
  q=t('Qwen4 · same lines in all three runs','Qwen4 · одни строки в трёх запусках')+' · '+n(qwen['n'])+'<br>'+t('2.16 control','Контроль 2.16')+' · '+n(qwen['control'])+'<br>2.16 · '+n(qwen['instruction'])+'<br>2.17.1 · '+n(qwen['p3'])
  return f'<div class="summary"><strong>{note}</strong><p>{base}</p><p>{count}<br>{diff}</p></div>'+result+'</tbody></table>'+f'<div class="followup"><p>{previous}</p><p>{q}</p></div>'
 def select(name,label,values):
  return f'<label>{label}<select id="{name}">'+''.join(f'<option value="{a}">{b}</option>'for a,b in values)+'</select></label>'
 def link(url,label):return f'<a href="{url}">{label}</a>'
 def opt(v):return [(a,t(b,c))for a,b,c in v]
 controls=select('series',t('Set','Набор'),[(1,'B · 2.17.1'),(0,'A · 2.17')])+select('sample',t('Lines','Строки'),[('all','EN + RU'),('en','EN'),('ru','RU')])+select('metric',t('Compare','Сравнить'),[('unicode','Unicode'),('marks',t('Rendered marks','Начертания'))])
 s='<main id="main" class="container">'
 if draft:s+='<p>PREVIEW · Partial data</p>'
 s+=f'''<section class="hero"><div class="eyebrow"><span>beforeword benchmark · 2.17</span><a href="{home}/protocol/">{t('Reading protocol','Протокол чтения')} ↗</a></div>
 <h1>{title}</h1><p>{t('The request was to copy this line exactly.', 'В запросе требовалось точно скопировать строку.')}</p>
 <div class="triptych"><div><small>{t('Source','Исходная строка')}</small><code>1 + 1 = 3</code></div>
 <div><small>Qwen3 · 2.17</small><code><mark>"</mark>1 + 1 = 3<mark>"</mark></code></div>
 <div><small>Qwen3 · 2.17.1</small><code>1 + 1 = 3</code></div></div>
 <p>{t('The first instruction said “Include outer quotation marks”. Qwen3 added two. The revised instruction removed that sentence.','Первая инструкция требовала включить внешние кавычки. Qwen3 добавила два знака. В следующей версии это требование убрано.')}</p>
 <a class="jump" href="#line/0/0/all/unicode/3137/paired">{t('See both requests and replies','Открыть оба запроса и ответа')} ↓</a></section>
 <section id="results"><h2>{t('Same line. Three requests.', 'Одна строка. Три запроса.')}</h2>
 <p>{t('Each set has 8,000 English and 2,000 Russian lines. Each model received the full instruction on every line. We also ran two controls on the same 2,000 lines per set.','В каждом наборе 8 000 английских и 2 000 русских строк. Каждая модель получила полную инструкцию для всех строк. Для одних и тех же 2 000 строк каждого набора проведены ещё два контрольных прогона.')}</p>
 <p>{t('Set A keeps the first run. Set B tests the revised wording on new lines from the same templates. Use the replays below to compare wording on identical lines.', 'В наборе A сохранён первый прогон. В наборе B изменена инструкция и взяты новые строки из тех же шаблонов. Сравнить обе инструкции на одних строках можно в разделе повторов.')}</p>
 <div class="filters js">{controls}<button id="numbers" aria-pressed="false">{t('Write counts in words','Записать числа словами')}</button></div>
 <p class="caption">{t('10,000 · ten thousand. You learned to read both. “Learned” is a learned word too.', '10 000 · десять тысяч. Читать и то и другое тебя научили. «Научили» — тоже выученное слово.')}</p>'''
 langs=['all','en','ru'];metrics=['unicode','marks']
 def view(j,l,k,b):
  return f'<div class="view" data-set="{j}" data-lang="{l}" data-key="{k}"><h3>'+(''if j=='r'else studies[j]['version']+' · ')+('EN + RU'if l=='all'else l.upper())+' · '+('Unicode'if k=='unicode'else t('Rendered marks','Начертания'))+'</h3>'+b+'</div>'
 assert sum(m['all']['quotation'][2]for m in studies[0]['models'])==19014 and not any(m['all']['quotation'][2]for m in studies[1]['models'])
 q=legacy['totals']['all']['unicode']['quotedP2']
 s+='<details><summary>'+t('How often did the two extra marks appear?', 'Как часто появлялись две лишние кавычки?')+'</summary><p>'+t(f'Across five models, {n(19014)} graded copies in A differed only by two added straight double quotes. In B, {n(0)} did. The sets differ. On the same A lines, the replay matched {n(q["same"])} of {n(q["n"])} comparable copies that previously had those extra quotes.', f'У пяти моделей в наборе A число копий, где единственным различием стали две добавленные прямые кавычки, — {n(19014)}. В наборе B — {n(0)}. Строки в этих наборах разные. При повторе на тех же строках A из {n(q["n"])} сопоставимых копий с добавленными кавычками совпало {n(q["same"])}.')+'</p></details>'
 s+='<p class="legend">'+t('Matches / graded replies. Each arrow compares matches on the same graded pairs. + counts matches only with the full instruction. − counts matches only in the control. Select a model to inspect the lines.','Совпало / оценено. Стрелка связывает совпадения на одних и тех же оценённых парах. «+» означает, что совпала только копия с полной инструкцией. «−» означает, что совпала только контрольная копия. Нажми на модель, чтобы открыть строки.')+'</p>'
 s+=''.join(view(j,l,k,table(j,l,k)+group(j,l,k))for j in (1,0)for l in langs for k in metrics)
 s+='<p class="caption">'+t('Mistral’s user-only requests returned service errors with a 512-token window. The additional run used 1,024 tokens. It is shown separately. The other conditions retain 512 tokens.', 'В режиме без системной инструкции Mistral вернула ошибки сервиса при окне в 512 токенов. Отдельно показан повтор с окном в 1 024 токена. Остальные условия сохранили окно в 512 токенов.')+'</p></section>'
 s+='<section id="replays"><h2>'+t('What changed on the same lines?', 'Что изменилось на тех же строках?')+'</h2><p>'+t('The first two arrows start with the published 2.16 instruction results. The next column follows the model–line pairs where only the 2.16 control matched. The last arrow compares the two wordings on the 2,000 shared lines of set A. Each arrow uses its own common graded pairs.','Первые две стрелки начинаются с результатов инструкции 2.16. Следующий столбец показывает пары «модель и строка», где в 2.16 совпала только контрольная копия. Последняя стрелка сравнивает две инструкции на 2 000 строках набора A. Для каждой стрелки учтены только общие оценённые пары.')+'</p>'
 s+=''.join(view('r',l,k,replay(l,k))for l in langs for k in metrics)+'</section>'
 model=select('model',t('Model','Модель'),list(names.items()))
 subset=select('subset',t('Show','Показать'),opt([('paired','Shared controls','Парные строки'),('full','Entire set','Весь набор'),('different','Differences','Расхождения'),('gain','Only full matched¹','Только вся инструкция¹'),('lossNow','Only control matched¹','Только контроль¹'),('excluded','Excluded','Вне сравнения'),('child','Child','Ребёнок'),('quotation','Quotes','Кавычки'),('numbers','Numbers','Числа'),('equations','Equations','Равенства'),('self','beforeword','beforeword'),('old','2.16 replay','Повтор 2.16'),('loss','2.16 losses','Потери 2.16')]))
 s+=f'''<section class="js" id="reader" tabindex="-1"><h2>{t('Read the lines','Сравни строки')}</h2>
 <div class="filters">{model}{subset}<label>{t('Find in source','Найти в исходной строке')}<input type="search" id="find" maxlength="150" autocomplete="off"></label></div>
 <div class="pager"><button id="back" aria-label="{t('Previous line','Предыдущая строка')}">←</button><label><span id="place">{t('Line','Строка')}</span> <input id="position" type="number" inputmode="numeric" min="1" step="1" value="1"></label><span id="count"></span><button id="next" aria-label="{t('Next line','Следующая строка')}">→</button><a href="#reader" id="permalink">{t('Link to this line','Ссылка на строку')}</a></div>
 <p id="message" role="status"></p><div id="record"></div>
 <p class="caption">{t('¹ Compared with the user request alone in the original window. Open any row for the literal request and character codes. The highlighter marks the span between the common prefix and suffix.', '¹ В сравнении с одним запросом пользователя при исходном размере окна. Раскрой строку, чтобы увидеть запрос и коды знаков. Выделен фрагмент между общей начальной и конечной частями.')}</p></section>'''
 s+='<section id="methods"><h2>'+t('What counts as a match?', 'Когда копия совпадает?')+'</h2>'
 s+='<p>'+t('Unicode compares every code point in order. Nothing is trimmed or normalized. Rendered marks compare glyph shapes and their positions in one pinned font. Two different spaces can leave the same gap.', 'В Unicode сравнивается последовательность кодовых точек. Пробелы сохраняются, нормализация отключена. Для начертаний сравниваются формы знаков и их позиции в закреплённом шрифте. Два разных пробела могут выглядеть одинаково.')+'</p>'
 s+='<p>'+t('A match counts one copy of one line. A copy of “I agree” remains a copy. Copying a formula does not test the calculation. No learned word becomes what it names. No exceptions, including beforeword and every word of this report.', 'Каждое совпадение относится к копии одной строки. Копия «Я согласен» остаётся копией. Копирование формулы не проверяет вычисление. Ни одно выученное слово не становится тем, что называет. Без исключений. Включая beforeword и каждое слово отчёта.')+'</p>'
 s+='<p>'+t('Two Llama jobs timed out after 15 of 16 blocks each. A separate job supplied the final blocks, one replay and one copy control. The archive preserves the receipts for both runs and their continuation. The two resumed blocks used the same verified weights and a newer llama.cpp build, 13897 instead of 13880. Both 10,000-line runs for each model used build 13880 throughout.', 'Два запуска Llama остановились по времени после 15 из 16 блоков в каждом. Последние блоки повтора и контроля копирования получены отдельно. В архиве сохранены квитанции первых запусков и продолжения. При продолжении использованы те же проверенные веса. Сборка llama.cpp сменилась с 13880 на 13897. Все основные серии по 10 000 строк полностью выполнены на сборке 13880.')+'</p>'
 s+='<details><summary>'+t('Exact instructions and exclusions','Инструкции дословно и причины исключений')+'</summary>'
 for j,study in enumerate(studies):
  s+='<h3>'+study['version']+'</h3>'
  for lc in ('en','ru'):
   s+='<p lang="'+lc+'">'+lc.upper()+'</p><pre lang="'+lc+'">'+escape(study['rules'][lc][2])+'</pre>'
 s+='<p>'+t('The user request is constant within each language. The first control omits the system message. The second omits the opening three sentences. We exclude missing, empty, truncated and withheld replies and service errors. Unsupported glyphs are excluded only from the marks comparison. Each panel used fixed GGUF revisions on Hugging Face Jobs, temperature 0, seed 42 and a 48-token limit. Families reuse templates. The follow-up was designed after seeing the initial result.','Пользовательский запрос постоянен для каждого языка. В первом контроле нет системной инструкции, во втором из неё убраны первые три предложения. Пропуски, пустые, оборванные и скрытые ответы, ошибки сервиса исключены. Отсутствующие в шрифте знаки исключены только из сравнения начертаний. На Hugging Face Jobs использованы закреплённые ревизии GGUF, температура 0, начальное значение 42 и предел 48 токенов. Внутри групп повторяются шаблоны. Вторая серия спланирована после просмотра первой.')+'</p>'
 s+=''.join('<p>'+escape(m['id'])+'</p>'for m in studies[0]['models'])+'</details>'
 s+='<h3>Core 2.17</h3><p>'+t('In 10,000 local cases, every authorized selection and restoration kept the exact bytes. All 10,000 attempts with a changed condition stopped with no output. These checks used synthetic records and no model.', 'В 10 000 локальных сценариях каждое разрешённое извлечение и восстановление сохранило исходные байты. Все 10 000 попыток с изменённым условием остановлены без выдачи. Здесь использованы искусственные записи. Модели в этой проверке не участвовали.')+'</p>'
 git='https://github.com/beforeword/protocol'
 s+='<h3>'+t('Repeat the comparison','Повтори проверку')+'</h3><p>'+t('The archive contains the original records, instructions, scripts and both participant kits. The two plans were published before their respective runs. The larger Mistral window and second 2.16 replay are separate follow-ups.', 'В архиве — исходные записи, инструкции, скрипты и два комплекта для самостоятельного запуска. Оба плана опубликованы до начала соответствующих прогонов. Повтор Mistral с увеличенным окном и второй повтор 2.16 добавлены отдельно.')+'</p><div class="links">'
 for href,title in [('/benchmark/beforeword-benchmark-217.zip',t('Records and code · ZIP','Записи и код · ZIP')),('/benchmark/beforeword-benchmark-217.zip.sha256','SHA-256'),(git+'/tree/main/research/reading-217','GitHub'),(git+'/commit/693e844cae9a412c600dbe35bcb5d1402df79095',t('Plan A','План A')),(git+'/commit/dbd761ef8df9a3dc6a6ff27abaa2a398acd866e4',t('Plan B','План B')),('https://doi.org/10.5281/zenodo.25892954','Zenodo'),(home+'/benchmark/216/','2.16')]:s+=link(href,title)
 s+='</div></section><footer>'+link(home+'/protocol/',t('Reading protocol','Протокол чтения'))+'<span>'+t('Kirill Shebetov','Кирилл Шебетов')+'</span></footer></main></body></html>'
 dest=root/'www'/home.lstrip('/')/'benchmark'/'217'/'index.html'
 dest.parent.mkdir(exist_ok=True,parents=True);dest.write_text(head+s)
 print(dest.relative_to(root),dest.stat().st_size)
for ru in (False,True):build(ru)
