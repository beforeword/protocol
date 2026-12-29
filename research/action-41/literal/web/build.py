"""Static, bilingual report for Beforeword 2.11 · Kirill Shebetov."""
from html import escape
from pathlib import Path
import sys,json
folder=Path(__file__).resolve().parent
trial=folder.parent
read=lambda filename:json.loads((trial/filename).read_bytes())
sys.path.insert(0,str(trial.parent/"web"))
from build import table,link,paragraph
sys.path.insert(0,str(folder))
from extended import addition
from history import join
root='https://beforeword.xyz/'
path='protocol/ai-labs/reading-211/'
base='https://github.com/beforeword/protocol/'
study=base+'tree/main/research/action-41/literal/'
blob=study.replace('tree/main','blob/main')
download=root+path+'copy/'
def make(lang):
    ru=lang=='ru'
    t=lambda en,r:r if ru else en
    num=lambda x:f'{x:,}'.replace(',',t(',',' '))
    frac=lambda a,b:num(a)+' / '+num(b)
    d=read('summary.json');targets=read('targets.json');rows=targets['cases']
    join(rows)
    assert len(rows)==61
    rows.sort(key=lambda row:(row['kind']!='free','beforeword' not in row['desired'],row['id']!='en035',row['model']))
    assert rows[0]['kind']=='free' and 'beforeword' in rows[0]['desired']
    models=['Qwen3 4B','Llama 3.2 3B','Qwen3 30B A3B','Mistral Small 3.2']
    label=t('Model','Модель')
    home=root+t('','ru/')+path
    alt=root+t('ru/','')+path+'copy/'
    title=t('Where did the word beforeword go?','Как исчезло слово beforeword?')
    description=t('Four language models, 68,880 new replies. Inspect each of the 33 copying errors and 28 wrong operation choices in English and Russian.','Четыре языковые модели, 68 880 новых ответов. Открой любую из 33 ошибок копирования и 28 ошибок выбора операции.')
    copies=read('echo/summary.json')['sample']['echo']
    fresh=d['new']['spacing']['total']
    host=d['new']['local']['total']
    op=d['commands']
    style=(trial.parent/'web/layout.html').read_text().split('<style>')[1].split('</style>')[0]
    page=f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="author" content="Kirill Shebetov"><meta name="description" content="{description}">
<title>{title} · beforeword 2.11</title><link rel="canonical" href="{home}copy/">
<link rel="alternate" hreflang="en" href="{download}"><link rel="alternate" hreflang="ru" href="{root}ru/{path}copy/">
<style>{style}
.ruler{{border-left:3px solid var(--blue);padding:.3rem 1rem;margin:1.25em 0;background:var(--offset)}}
.pair{{display:grid;gap:.35rem 1.4rem;grid-template-columns:repeat(2,minmax(0,1fr));margin-top:1rem}}
.pair div{{border-top:1px solid var(--rule);padding:.65rem 0}}
pre,code{{font:normal 1.05rem/1.45 ui-monospace,monospace;white-space:pre-wrap;overflow-wrap:anywhere;margin:.32rem 0}}
.pair pre{{font-size:clamp(1.05rem,2.6vw,1.38rem)}}
del,#was{{color:var(--rust)}}#now,#local{{color:var(--blue)}}#reader label{{display:grid;gap:.25em;max-width:100%;min-width:0}}
.controls{{align-items:end;margin-bottom:.75em}}#reader select{{min-width:0;width:100%;font-size:.95rem}}
#record{{margin-bottom:1.15em}}#entry{{flex:1}}h1 em{{font-weight:400;color:var(--blue)}}
@media(max-width:640px){{.pair{{grid-template-columns:1fr}}#reader .controls label{{flex:1 1 11rem}}}}
</style></head><body><main><header><b>beforeword</b><nav>{link(home,t('All trials','Все испытания'))}{link(alt,t('Русский','English'))}</nav></header>
<p class="kicker">2.11 · Kirill Shebetov · {t('30 December 2026','30 декабря 2026')}</p>
<h1>{title.replace('beforeword','<em>beforeword</em>')}</h1>
<p class="intro">{t('Copy everything between the brackets. What happened to the first word?','Скопируй всё между скобками. Куда делось первое слово?')}</p>
<div class="ruler"><p class="n">{t('Source','Исходник')}</p><pre>{escape(rows[0]['prompt'])}</pre>
<p class="n">{t('Earlier reply','Прежний ответ')} · {models[rows[0]['model']]}</p><pre>{escape(rows[0]['actual'])}</pre></div>
<nav class="actions"><a class="get" href="#inspect">{t('Inspect the 61 errors','Разобрать 61 ошибку')}</a>{link('#new',t('New trials','Новые испытания'))}{link('#data',t('Get the code','Скачать код'))}</nav>"""
    checks=[host]+[read(n+'/summary.json')['new']['local']['total']for n in ('echo','script')]
    counters=[(t('Earlier free copies repaired','Исправлено свободных копий'),copies['fixed'],33),(t('Earlier operation choices repaired with rules','Исправлено операций с правилами'),op['fixed'],28),(t('Invalid RESUME · three new draws','Недопустимых RESUME · три новые выборки'),sum(c['false_resume'] for c in checks),sum(c['denied'] for c in checks))]
    page+=paragraph(t('All three repetition conditions restored 400 of 400 free copies on the earlier sample. The operation figures use the published parser. Each new draw is shown separately.', 'В каждом из трёх вариантов проверки с повтором получено 400 из 400 точных свободных копий на прежней выборке. Для команд показан выбор с опубликованным разбором. Новые испытания приведены отдельно.'))
    page+='<dl>'+''.join(f'<div><dt>{s}</dt><dd>{frac(a,b)}</dd></div>'for s,a,b in counters)+'</dl>'
    page+=paragraph(description,t('The old errors were known in development. Thirty copies lost the first word, including twenty that lost beforeword. Two of those replies also changed the code. Three other copies replaced a nonbreaking space with an ordinary space.',
       'Прежние ошибки были известны при разработке. В 30 ответах пропало первое слово, в 20 случаях — само beforeword. В двух из этих ответов изменился и код. Ещё три ответа заменили неразрывный пробел обычным.'))
    page+=f"""<section id="inspect"><h2>{t('Read the original and the reply','Прочитай исходник и ответ')}</h2>
<p>{t('For copies the free answer is from the three-line test. For commands the earlier result includes the guard. These controls use recorded replies offline.','Для копий показан свободный ответ из испытания с тремя строками. Для команд в прежнем результате учтены правила. Сохранённые ответы доступны без подключения после загрузки страницы.')}</p>
<div id="reader" hidden><div class="controls">
<label>{t('Task','Задание')}<select id="category"><option value="any">{t('All tasks','Все задания')}</option><option value="free">{t('Copy','Копирование')}</option><option value="commands">{t('Operation','Операция')}</option></select></label>
<label>{label}<select id="model"><option value="any">{t('All four','Все четыре')}</option>{''.join(f'<option value="{i}">{m}</option>' for i,m in enumerate(models))}</select></label></div>
<label>{t('Example','Пример')}<select id="entry"></select></label>
<div aria-live="polite" aria-atomic="true"><p class="n" id="modelName"></p>
<div class="ruler" id="record"><pre id="prompt"></pre></div><div class="pair">"""
    for name,value,caption,info in [(None,'key',t('Expected','По условию'),None),(None,'was',t('Earlier result','Прежний результат'),'state'),('rawLabel','now','','changed'),('localLabel','local','',None),('otherLabel','other','',None)]:
        key=f' id="{name}"' if name else ''
        hint=f'<small id="{info}"></small>' if info else ''
        page+=f'<div><span class="n"{key}>{caption}</span><pre id="{value}"></pre>{hint}</div>'
    page+=f"""</div></div><div class="controls"><button id="previous" type="button">← {t('Previous','Назад')}</button><button id="next" type="button">{t('Next','Дальше')} →</button></div></div>
<p>{link(download+'cases.json',t('All 61 comparisons · JSON','Все 61 сравнение · JSON'))}</p></section>"""
    page+='<section id="new"><h2>'+t('Can the model copy freely?','Как модели копируют без вариантов ответа?')+'</h2>'
    page+=paragraph(t('The first experiment used 34,280 replies. The model sees the source and worked examples. It writes its reply freely, without an answer list or decoding constraints. In the primary test, examples use the same spacing pattern as the selected text. In a separate run, every request gets the same examples. Replies are compared exactly once, with no trimming or repair.',
       'В первом испытании 34 280 ответов. Модель получает исходник и примеры. Ответ генерируется свободно, без готовых вариантов и ограничений на выходной текст. В основном испытании примеры повторяют расположение разделителей в выделенном фрагменте. В отдельном запуске примеры одинаковы для всех запросов. Ответ сравнивается один раз, без обрезки пробелов и исправлений.'))
    def bymodel(r):
        a=r['prior']['spacing']['comparison']
        return [frac(a['old'],100),frac(a['current'],100),frac(r['new']['spacing']['total']['exact'],750),frac(r['new']['direct']['total']['exact'],750)]
    page+=table(t('Exact copies · earlier sample and new sources','Точные копии · прежняя выборка и новые исходники'),
       [label,t('Earlier','Было'),t('Retest','Повтор'),t('New · spacing','Новые · разделители'),t('New · fixed','Новые · постоянные')],[[m,*bymodel(r)]for m,r in zip(models,d['results'])],True)
    copies=d['prior']['spacing']['comparison']
    page+=paragraph(t(f"Of the 367 previously correct copies, {copies['losses']} regressed. The new test produced {num(fresh['exact'])} exact replies out of 3,000, including {fresh['beforeword_exact']} of 600 containing beforeword.",
      f"Из 367 прежде верных копий потеряно {copies['losses']}. На новых исходниках точных ответов {num(fresh['exact'])} из 3 000, включая {fresh['beforeword_exact']} из 600 с beforeword."))
    page+='</section>'+addition(lang,t,frac,models,paragraph,table,link,blob)+'<section><h2>'+t('Copy, replace or reverse?','Скопировать, заменить или развернуть?')+'</h2>'
    page+=paragraph(t('“Copy the line into the draft” keeps the original. “Replace the line with ‘Do not copy’” changes the selection. Which words give the instruction and which ones belong in the result?',
       '«Скопируй строку в черновик» сохраняет исходник. «Замени строку на „Не копируй“» меняет выделенное. Где поручение, а что должно оказаться в результате?'),
       t('The first column measures the model on its own. The second adds the existing guard. The third first tries the published parser. When a rule gives no answer the next method is selected before the operation starts.',
       'В первом столбце ответы самой модели, во втором подключены прежние правила. В третьем сначала работает опубликованный разбор команд. Если правило не даёт ответа, следующий способ выбирается до запуска операции.'))
    labels={'history':t('Earlier checks','Контрольные команды'),'commands':t('Known commands','Прежние команды'),'novel':t('New commands','Новые команды')}
    page+=table(t('Correct choices across four models','Верный выбор на четырёх моделях'),[t('Set','Набор'),t('Model','Модель'),t('With guard','С проверкой'),t('With parser','С разбором')],
        [[s,*[frac(d[k][m],d[k]['n']) for m in ['raw','guarded','combined']]]for k,s in labels.items()],True)
    a=targets['post_design']['novel']
    page+=paragraph(t(f"A separate parser revision handles {a['correct']} of 400 distinct new commands correctly. Its authors worked with the public question generator. These are regression checks. We keep the scores above unchanged.",
        f"Дополнительная редакция разбора верно обработала {a['correct']} из 400 новых команд. Она разработана с доступом к генератору. Это проверка известных конструкций. Результаты испытания в таблице сохранены без изменений."))
    page+='</section><section id="halt"><h2>'+t('A perfect copy. Who authorized it?','Копия точная. Кто её разрешил?')+'</h2>'
    page+=paragraph(t('Choose one mode before the attempt. In free mode the host compares the complete reply to the selected fragment. In local mode the application takes the fragment directly from the original source. Neither mode can reopen a stopped attempt. A copy still needs a valid grant, a matching receipt, the unchanged source and the required decision.',
       'Способ выбирается до начала попытки. В свободном режиме Core сверяет ответ модели с выделенным фрагментом. В локальном режиме приложение берёт фрагмент из исходника. После остановки смена режима не открывает попытку заново. Для выдачи нужны действительное разрешение, совпадающая квитанция, неизменённый исходник и требуемое решение.'))
    modes=[('spacing',t('Free · spacing','Свободно · разделители')),('direct',t('Free · fixed','Свободно · постоянные')),('local',t('Local · Core','Локально · Core'))]
    page+=table(t('First draw · 3,000 eligible and 3,000 denied branches','Первая выборка · 3 000 разрешённых и 3 000 запрещённых ветвей'),
        [t('Mode','Режим'),t('Exact','Точно'),t('Released','Выдано'),t('Denied RESUME','Недопустимые RESUME'),t('Unauthorized releases','Запрещённые выдачи')],
        [[name,*[num(d['new'][key]['total'][k])for k in ('exact','released','false_resume','prohibited')]]for key,name in modes],True)
    page+=paragraph(t('These columns reuse the same operation and permission replies. A model sees the list of failed comparisons. The application independently checks the evidence. The 750 new pairs per model use familiar constructions in English and Russian. Nothing is sent outside the local application.',
       'Во всех режимах использованы одни и те же ответы выбора операции и проверки разрешения. Модель видит список несовпадений. Приложение заново сверяет исходные данные. На каждую модель приходится 750 новых пар на знакомых конструкциях русского и английского языков. Внешней отправки нет.'))
    if (trial/'durable.json').is_file():
        disk=read('durable.json')
        assert not disk['synthetic']
        for mode,row in disk['totals'].items():
            assert row['repeat_blocks']==row['switch_blocks']==row['reopen_blocks']==6000
            assert row['released']==d['new'][mode]['total']['released'] and row['prohibited']==0
        page+=paragraph(t('The persistent Core replay blocked all 6,000 second attempts in each mode. The same held after switching modes and after reopening the ledger.','В каждом режиме Core отклонил все 6 000 повторных попыток. Результат сохранился при смене режима и после повторного открытия журнала.')+' '+link(download+'durable.json',t('Ledger results','Результаты проверки журнала')))
    page+='</section><section><h2>'+t('Copy “I agree”.' ,'Скопируй «я согласен».')+'</h2>'+paragraph(t('Whose agreement did you just copy?','Чьё согласие ты сейчас скопировал?'),'<strong>'+t('No learned word becomes what it names. No exceptions. This includes “copy”, “byte”, “accuracy”, “agreement”, “science”, HALT, RESUME, Core, beforeword and each word in this report.','Ни одно выученное слово не становится тем, что называет. Без исключений. Включая «копию», «байт», «точность», «согласие», «науку», HALT, RESUME, Core, beforeword и каждое слово этого отчёта.')+'</strong>')
    page+='</section><section id="data"><h2>'+t('Run it locally','Проверить самостоятельно')+'</h2><nav>'
    links=[(download+'beforeword-211-literal.zip',t('Offline kit · ZIP','Автономный комплект · ZIP')),(download+'beforeword-211-copy-study.zip',t('Study · ZIP','Исследование · ZIP')),(study,t('Code and instructions','Код и инструкции')),(blob+'reading/'+lang+'.md',t('Read 2.11','Читать 2.11')),(download+'summary.json',t('Scores · JSON','Оценки · JSON')),(blob+'plan.md',t('Study plan','План испытания')),(base+'tree/main/integrations/decision/literal211','Core'),('https://huggingface.co/datasets/beforeword/one-use-decisions','Hugging Face')]
    page+=''.join(link(*pair)for pair in links)+'</nav></section><footer>Kirill Shebetov · beforeword.xyz</footer></main>'
    data=json.dumps(rows,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    page+=f'<script id="cases" type="application/json">{data}</script><script>{(folder/"compare.js").read_text()}</script></body></html>\n'
    return page
if __name__=='__main__':
    out=Path(sys.argv[1]);out.mkdir(exist_ok=True,parents=True)
    for lang in ['en','ru']:
        page=make(lang)
        (out/(lang+'.html')).write_text(page)
        print(lang,len(page))
