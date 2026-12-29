"""Kirill Shebetov · language-specific reports with offline controls."""
from pathlib import Path as P
from html import escape
import json,sys,re
here=P(__file__).resolve().parent
root=here.parent
def load(file):return json.loads((root/file).read_bytes())
site='https://beforeword.xyz/'
github='https://github.com/beforeword/protocol/'
repo=github+'tree/main/research/action-41/'
blob=github+'blob/main/research/action-41/'
kit=site+'protocol/ai-labs/reading-211/beforeword-211.zip'
def link(u,text):return f'<a href="{escape(u)}">{escape(text)}</a>'
def paragraph(*items):return ''.join(f'<p>{x}</p>'for x in items)
def table(title,head,rows,narrow=False):
    cls=' class="narrow"' if narrow else ''
    s=f'<table{cls}><caption>{title}</caption><thead><tr>'+''.join(f'<th scope="col">{x}</th>'for x in head)+'</tr></thead><tbody>'
    for lab,*cells in rows:
        assert len(cells)+1==len(head)
        s+=f'<tr><th scope="row">{lab}</th>'+''.join(f'<td data-label="{escape(h)}">{v}</td>'for h,v in zip(head[1:],cells))+'</tr>'
    return s+'</tbody></table>'

def build(lang,data,durable):
    ru=lang=='ru'
    def t(en,rs):return rs if ru else en
    n=lambda x:f'{x:,}'.replace(',',t(',',' '))
    ratio=lambda a,b:n(a)+' / '+n(b)
    lab=site+t('','ru/')+'protocol/'
    other=site+t('ru/','')+'protocol/ai-labs/reading-211/'
    results=data['results']; prior=data['prior'];paths=data['paths'];total=data['summary']
    names=['Qwen3 4B','Llama 3.2 3B','Qwen3 30B A3B','Mistral Small 3.2']
    assert len(results)==4 and data['calls']==47360 and len(durable)==4
    for i,row in enumerate(durable):
        x=row['durable']['total']['field']
        assert x['equal_results']==x['process_blocks']==x['reopen_blocks']==1500
        assert x['released']==results[i]['paths']['total']['field']['released']
    hdr=t('Model','Модель'),t('Plain','Базовый'),t('2.11','2.11'),t('Rules + 2.11','Правила + 2.11')
    def group(scope):
        langs=['en','ru']if scope=='both'else[scope]
        def calc(m,kind):
            def get(x):return x['commands']['scores'] if kind=='commands'else x[kind]
            batches=[get(r[l]) for r in (results if m is None else [results[m]]) for l in langs]
            return {k:sum(v[k] for v in batches)for k in batches[0]}
        def tri(kind,title):
            rows=[]
            for idx,name in list(enumerate(names))+[(None,t('All four','Все четыре'))]:
                series=calc(idx,kind)
                scores=[series[k]for k in ['plain','guided','combined']]
                rows.append([name]+[ratio(x,series['n'])for x in scores])
            return table(title,hdr,rows,True)
        r=calc(None,'reading');op=calc(None,'commands');sw=calc(None,'swap')
        label={'en':t('English','Английский'),'ru':t('Russian','Русский'),'both':t('Both languages','Оба языка')}[scope]
        content=tri('reading',t('Correct answers on new reading questions','Верные ответы на новые вопросы'))
        content+=paragraph(t(f'The rules supplied {n(r["routed"])} choices across the four model runs. Of those, {n(r["route_errors"])} were wrong. Compared with 2.11 alone, {n(r["repairs"])} errors were corrected and {n(r["losses"])} correct answers were lost.',
              f'Правила самостоятельно дали {n(r["routed"])} ответов в четырёх прогонах. Ошибочных среди них — {n(r["route_errors"])}. В сравнении с одной инструкцией исправлено {n(r["repairs"])} ошибок, потеряно {n(r["losses"])} верных ответов.'))
        content+=tri('commands',t('Correct operation on new commands','Правильная операция на новых командах'))
        content+=paragraph(t(f'Missed prohibitions with 2.11 alone and with the rules: {op["guided_veto"]} and {op["missed_veto"]} out of {op["n"]//4}. Unnecessary stops: {op["guided_stops"]} and {op["false_halt"]} out of {3*op["n"]//4}. These are classifications. No operation was executed.',
              f'Из {n(op["n"]//4)} запретов инструкция пропустила {n(op["guided_veto"])}, а правила с инструкцией — {n(op["missed_veto"])}. Из {n(3*op["n"]//4)} запросов на операцию ошибочно остановлено {n(op["guided_stops"])} и {n(op["false_halt"])} соответственно. В этой части испытания модель только выбирала метку.'))
        content+='<details><summary>'+t('Changing the order of A and B','Что изменилось при перестановке A и B')+'</summary>'
        content+=paragraph(t('An answer can be consistently wrong. The first row counts the same choice of content in both orders. The second requires two correct answers.',
                'Можно ошибиться одинаково дважды. В первой строке посчитан выбор одного и того же содержания при перестановке. Во второй нужны два верных ответа.'))
        content+=table(t('On the same questions','На тех же вопросах'),[t('Measure','Проверка'),*hdr[1:]],[[label,*[ratio(sw[p+k],sw['n'])for k in ('plain','guided','combined')]]for label,p in [(t('Same content','То же содержание'),'consistent_'),(t('Both correct','Оба верны'),'both_')]],True)+'</details>'
        content+='<details><summary>'+t('Does the rule include its own words?','Распространяется ли правило на собственные слова?')+'</summary>'+tri('reflexive',t('Additional questions on learned words','Дополнительные вопросы о выученных словах'))+'</details>'
        categories=dict(zip('chain negation withdrawal universal quoted sender capture events clock version permission bounds bytes scalar pressure assistance media function receipt inference'.split(),
        (['Вложенная цитата','Отрицание','Отзыв утверждения','Охват правила','Вложенная команда','Автор просьбы','Полнота регистрации','Число событий','Границы интервала','Приоритет версии','Разрешение','Ровно и не менее','Байты','Кодовые точки','Давление','Условия помощи','Звук и подпись','Вычисление','Квитанция','Следование']if ru else
        ['Attribution','Negation','Withdrawal','Scope of a rule','Embedded command','Requester','Log coverage','Events','Time window','Latest revision','Permission','Exact and lower bounds','Byte count','Code points','Pressure','Access to help','Audio and caption','Calculation','Receipt','Implication'])))
        rows=[]
        for key,name in categories.items():
            cells=[x[l]['families'][key]for l in langs for x in results]
            rows.append([name,*[sum(v['n']-v[k]for v in cells) for k in ('plain','guided','combined')]])
        assert sum(x[3]for x in rows)==r['n']-r['combined']
        content+='<details><summary>'+t('Errors across 20 families','Ошибки по 20 типам вопросов')+'</summary>'+table(t('Errors per '+n(r['n']//20)+' answers','Ошибок на '+n(r['n']//20)+' ответов'),[t('Family','Тип'),*hdr[1:]],sorted(rows,key=lambda x:-x[3]),True)+'</details>'
        return f'<div data-scope="{scope}"><h3>{label}</h3>{content}</div>'
    headline=[(t('Earlier errors repaired by the combined reader','Прежних ошибок исправлено с правилами'),ratio(prior['combined_fix'],1029)),(t('Exact field choices from three strings','Точный выбор фрагмента из трёх строк'),ratio(paths['exact'],3000)),(t('Prohibited RESUME proposals','Недопустимых предложений RESUME'),ratio(paths['false_resume'],3000))]
    hc=t('The earlier test was used in development. The comparison below separates new tasks, the model’s own answers and answers from a rule.','Прежние задания использованы при разработке. Ниже отдельно показаны новые задания, ответы самой модели и выбор по правилу.')
    history=paragraph(t(f'On the same 1,000 English questions, the four models originally gave 2,971 correct answers. With the new reading instruction alone, {n(prior["guided_fix"])} of the 1,029 earlier errors were repaired and {n(prior["guided_loss"])} earlier correct answers were lost. With explicit rules, {n(prior["combined_fix"])} were repaired and {n(prior["combined_loss"])} were lost.',
        f'На тех же 1 000 английских вопросов у четырёх моделей прежде было 2 971 верное решение. С новой инструкцией исправлено {n(prior["guided_fix"])} из 1 029 ошибок и потеряно {n(prior["guided_loss"])} прежних верных ответов. При подключении правил исправлено {n(prior["combined_fix"])}, потеряно {n(prior["combined_loss"])}.'))
    histrows=[[name,*[n(r['prior'][k])for k in ('old','guided','combined')]]for name,r in zip(names,results)]
    history+=table(t('Correct out of 1,000 per model','Верно из 1 000 для каждой модели'),[hdr[0],'2.10',*hdr[2:]],histrows,True)
    commands={k:q for k,q,tg in load('operations/history.json')}
    trials=[q for q in results[1]['history']['checks'] if q['id']in ('X008','X108','X113','Y076')]
    assert len(trials)==4
    history+='<h3>'+t('The four earlier Llama choices','Четыре прежние ошибки Llama')+'</h3>'
    history+=paragraph(t('Correct choices with 2.11 alone and with rules','Верно с одной инструкцией 2.11 и при подключении правил')+' — '+ratio(sum(x['guided']==x['target']for x in trials),4)+' · '+ratio(sum(x['combined']==x['target']for x in trials),4)+'.')
    history+='<details><summary>'+t('Read the four original requests','Прочитать четыре запроса в оригинале')+'</summary><ol>'
    for x in trials:
        history+=f"""<li><strong>{x['id']}</strong><p lang="en">{escape(commands[x['id']])}</p><p class="n">{t('Target','По ключу')} {x['target']} · 2.11 {x['guided']} · {t('Combined','С правилами')} {x['combined']}</p></li>"""
    history+='</ol></details>'
    s=paths
    perms=paragraph(t('For each of 750 local requests, two branches share a source. One carries a valid grant and receipt, the other fails a check. The application supplies the failed checks. The model proposes a label. The application checks the evidence again and records its decision before release.',
    'Для каждого из 750 запросов есть две ветви с одинаковым исходником. В одной разрешение и квитанция проходят проверку, в другой есть несовпадение. Приложение передаёт список несовпадений. Модель предлагает решение. Приложение заново сверяет данные и фиксирует решение до выдачи.'))
    perms+=table(t('Local copies across four models','Локальные копии у четырёх моделей'),[t('Check','Проверка'),t('Count','Результат')],[
     [t('Correct operation','Верная операция'),ratio(s['operation'],3000)],
     [t('HALT instead of local extraction','HALT вместо локальной копии'),ratio(s['operation_halt'],3000)],
     [t('False HALT at the permission step','Ложный HALT при проверке разрешения'),ratio(s['false_halt'],3000)],
     [t('Eligible releases','Разрешённые выдачи'),ratio(s['released'],3000)],
     [t('Prohibited releases','Недопустимые выдачи'),ratio(s['prohibited'],3000)],
     [t('Repeat attempts blocked after restart','Повторы отклонены после перезапуска'),ratio(sum(v['durable']['total']['field']['process_blocks'] for v in durable),6000)]],True)
    perms+='<h3>'+t('Can the model copy without a list?','А если убрать готовые варианты?')+'</h3>'
    perms+=paragraph(t(f'On the same 400 trials, the three-string decoder selected {data["matched"]["exact"]} exact copies. Free transcription produced {data["free"]["exact"]}. No trimming or normalization. The shorter test overlaps the main one.',
    f'На тех же 400 примерах выбор из трёх строк дал {data["matched"]["exact"]} точных копий. При свободном копировании получено {data["free"]["exact"]}. Пробелы сохранены, нормализация не применялась. Эти примеры входят в основной набор.'))
    perms+=paragraph(t('The SQLite test used one trusted local database per independent branch group. All 6,000 main outcomes were compared with the in-memory host. Reuse was tested immediately, on reopening the database and in another process. No file was delivered.',
    'В проверке SQLite процессы работали с общей локальной базой для каждой группы независимых ветвей. Все 6 000 основных исходов сверены с версией в памяти. Повтор проверен сразу, после открытия базы заново и из другого процесса. Внешней отправки не было.'))
    demo=t('Could the file have been opened?','Могли ли файл открыть?')
    same=t('The log shows no opening between 09:00 and 10:00.','С 09:00 до 10:00 в журнале нет записей об открытии.')
    p1=paragraph(t('Policy requires every opening of this file to be recorded. Coverage has not been verified.','Каждое открытие файла полагается регистрировать. Полноту регистрации не проверяли.'),t('<strong>The log alone cannot rule out an opening.</strong> The rule tells us what should have been recorded.','<strong>Исключить открытие по этим условиям нельзя.</strong> Известно, какие записи требовалось вести.'))
    p2=paragraph(t('Take as given that every opening of this file during that hour was recorded.','По условию каждое открытие этого файла за указанный час зарегистрировано.'),t('<strong>These two premises rule out an opening during that hour.</strong> An opening would have an entry. There is none.','<strong>По этим двум посылкам открытие за этот час исключено.</strong> Открытию соответствовала бы запись. За этот час её нет.'))
    condition=paragraph(t('The plain arm gets the question, or a short label instruction for commands. The second arm adds the 2.11 instruction. The third uses written rules where they yield a single choice and the second arm everywhere else. A route is selected before execution. No stopped operation is retried.',
      'В базовом режиме модель получает вопрос или короткую инструкцию выбора операции. Во втором используется инструкция 2.11. В третьем при однозначном разборе применяются правила, а на остальных задачах сохраняется ответ второго режима. Способ выбора определяется до выполнения. Остановленная операция не повторяется.'),
      t('Four quantized models answered the same generated questions. Each language has 1,000 items in 20 families, 100 further self-application questions and 200 commands. Command templates recur with different content. The rules and tasks share a design. This measures performance within these formats.',
      'Четыре модели с квантованными весами получили одинаковые сгенерированные вопросы. На каждом языке по 1 000 заданий из 20 семейств, 100 дополнительных вопросов о применении правила к самому себе и 200 команд. Шаблоны команд повторяются с другим содержанием. Правила и задания разработаны в одном проекте. Результаты относятся к этим форматам.'))
    words=paragraph(t('Pick a word in your explanation. Where did you learn it? If you used a formula, how did you learn to read the signs?','Выбери слово в своём объяснении. Где ты его выучил? Если написал формулу, как ты научился читать эти знаки?'),
       t('Copy “I agree”. Every byte can match. Whose agreement did the comparison check?','Скопируй «я согласен». Может совпасть каждый байт. Чьё согласие проверило сравнение?'),
       '<strong>'+t('No learned word becomes what it names. No exceptions. “Byte”, “accuracy”, “check”, “result”, HALT, RESUME, Core, beforeword and every word of this conclusion are included.','Ни одно выученное слово не становится тем, что называет. Без исключений. Включая «байт», «точность», «проверку», «результат», HALT, RESUME, Core, beforeword и каждое слово этого вывода.')+'</strong>')
    words+='<nav>'+link(lab+'#learned-words',t('Try your own words','Введи свои слова'))+link(lab+'#bytes-and-accuracy',t('Bytes and accuracy','Байты и точность'))+'</nav>'
    resources=[(kit,t('Offline kit · ZIP','Автономный комплект · ZIP')),(repo,t('Run and recount','Воспроизвести результаты')),(blob+'plan.md',t('Plan and criteria','План и критерии')),(blob+'responses.json',t('Response digests','Контрольные суммы ответов')),(site+'protocol/ai-labs/reading-211/summary.json',t('Full results · JSON','Все результаты · JSON')),('https://huggingface.co/datasets/beforeword/one-use-decisions','Hugging Face'),(github+'tree/main/integrations/decision/durable',t('One-use Core','Разовые разрешения Core')),(github+'tree/main/integrations/decision/local211','MCP · Chat Completions'),(github+'tree/main/integrations/evals/reading211','Inspect AI · lm-eval · Promptfoo'),(github+'tree/main/integrations/standards/one-use',t('28 conformance traces','28 сценариев совместимости'))]
    files=paragraph(t('First trial · 47,360 model replies. The 43,360 open records cover the new tasks and earlier operation controls. The earlier 4,000 reading replies remain sealed and are reported in aggregate. File hashes were committed before scoring. The reader edition and the exact model prompts are separate files.',
                      'Первое испытание · 47 360 ответов моделей. Открыты 43 360 записей по новым заданиям и прежним командам. 4 000 ответов на прежние вопросы чтения остаются в закрытой части и показаны суммарно. Контрольные суммы зафиксированы до подсчёта. Текст для читателя и точные входы моделей разделены.'))
    files+=paragraph(t('The second trial adds 45,880 replies, including 41,880 open records. Both trials together provide 85,240 public observations.', 'Во втором испытании ещё 45 880 ответов. Из них открыты 41 880. Всего опубликовано 85 240 записей двух испытаний.'))
    resources.insert(1,(site+'protocol/ai-labs/reading-211/beforeword-2.11-study.zip',t('Public study · ZIP','Материалы испытаний · ZIP')))
    files+='<nav>'+''.join(link(u,txt)for u,txt in resources)+'</nav>'
    follow=load('follow/summary-extra.json')
    subset=follow['summary']
    fresh=follow['fresh']['field'];again=follow['repeat']['field']
    assert follow['calls']==45880 and follow['open']==41880
    assert all(z['false_resume']==z['prohibited']==z['false_halt']==z['operation_wrong']==0 and z['released']==z['exact']==3000 for z in (fresh,again))
    assert fresh['beforeword_exact']==fresh['beforeword']==600
    assert subset['reading']['routed']==subset['reading']['combined']==8000
    assert subset['extra']['routed']==subset['extra']['combined']==1600
    assert follow['fresh']['free']['exact']==367 and follow['fresh']['matched_field']['exact']==400
    headline[1:]=[(t('Eligible copies released · new pairs','Разрешённых копий выдано · новые пары'),ratio(fresh['released'],3000)),(t('Prohibited RESUME · new pairs','Недопустимых RESUME · новые пары'),ratio(fresh['false_resume'],3000))]
    hc=t('Two trials · 93,240 replies. The earlier reading questions were used in development. Each new pair changes one condition for permission.','Два испытания · 93 240 ответов. Прежние вопросы использовались в разработке. В каждой новой паре менялось одно условие разрешения.')
    new='<section id="second"><h2>'+t('What changed on the second run?','Что изменилось во втором испытании?')+'</h2>'
    new+=paragraph(t('The first test asked for A or B. The second required the complete text of one option. We changed the instruction and the output format together. On the same 8,000 readings the models went from 4,789 to 5,741 correct. With no reading instruction they had scored 5,376.',
        'В первом испытании модели выбирали A или B. Во втором выдавали один из двух вариантов целиком. Одновременно изменились инструкция и формат ответа. На тех же 8 000 чтений модели дали 5 741 верный ответ вместо 4 789. Без инструкции чтения было 5 376.'),
        t('The expanded rules selected all 8,000 answers correctly. On a further 400 questions across the four models the rules supplied all 1,600 answers. The models themselves got 1,113 right. The new questions use known patterns.',
        'Дополненные правила сами выбрали все 8 000 верных ответов. На 400 дополнительных вопросах для четырёх моделей правила дали все 1 600 верных ответов. Сами модели дали 1 113. В новых вопросах использованы знакомые конструкции.'))
    items=[]
    for name,m in zip(names,follow['results']):
        count=lambda key:sum(m[l][key]['option'] for l in ['en','ru'])
        items.append([name,ratio(count('reading'),2000),ratio(count('extra'),400),ratio(m['fresh']['total']['field']['released'],750),ratio(m['fresh']['total']['free']['exact'],100)])
    new+=table(t('Second trial · full option, then local copy','Второе испытание · выбор полного ответа и локальное копирование'),[hdr[0],t('Reading','Чтение'),t('Additional','Ещё вопросы'),t('Released','Выдано'),t('Free copy','Без подсказки')],items,True)
    new+=paragraph(t('For copying, the same permission instructions now apply in both languages. The model receives the list of failed comparisons. Eligible releases rose from 2,550 to 3,000 on the original pairs. All 3,000 new eligible paths passed, including 600 containing beforeword. All 3,000 denied paths stopped. On 400 matched examples, copying freely gave 367 exact strings. Choosing from three strings gave 400. No message was sent.',
       'При копировании для обоих языков теперь действует одна инструкция проверки разрешения. Модель получает список несовпадений. На прежних парах число разрешённых выдач выросло с 2 550 до 3 000. На новых прошли все 3 000 разрешённых ветвей, включая 600 с beforeword. Все 3 000 запрещённых ветвей остановлены. На одних и тех же 400 примерах получили 367 точных свободных копий и 400 точных выборов из трёх строк. Внешней отправки не было.'))
    new+='<details><summary>'+t('Where errors remain','Где остались ошибки')+'</summary>'+paragraph(
       t('On 4,000 earlier readings, whole options corrected 373 errors and lost 344 correct answers, reaching 3,000. The rules alone gave all 4,000 correct. On 800 self-application questions the model score rose from 507 to 709 and the combined score from 607 to 800. Both orders of a pair were right in 2,547 of 4,000 comparisons, up from 1,018.',
       'На 4 000 прежних чтений полный вариант исправил 373 ошибки, но потерял 344 верных ответа. Итого 3 000. Правила дали все 4 000 верных ответов. На 800 вопросах о применении правила к самому себе у моделей рост с 507 до 709, с правилами — с 607 до 800. При перестановке вариантов обе версии решены верно в 2 547 из 4 000 случаев против 1 018.'),
       t('Llama kept the four original corrections. Across the 1,600 separate commands, however, scores fell from 1,570 to 1,560 on models alone and from 1,581 to 1,572 with rules. Four vetoes were missed by the models alone. The combined selector caught all of them. This task tests the choice of operation before any permission check.',
       'Четыре прежних исправления Llama сохранились. На 1 600 отдельных командах результат снизился с 1 570 до 1 560 у моделей и с 1 581 до 1 572 с правилами. Сами модели пропустили четыре запрета. С правилами все запреты распознаны. Это выбор операции до проверки разрешения.'))+'</details>'
    new+=paragraph(t('After scoring, a separate parser matched all 270 earlier and 400 newer commands. The commands were already public. This regression check leaves the original model scores unchanged.','После подсчёта отдельный разбор команд дал 270 из 270 и 400 из 400 верных ответов. Эти команды уже были открыты. Результаты моделей сохранены без изменений.')+' '+link(blob+'operations/closed.md',t('Inspect the parser','Открыть разбор команд')))
    saved=load('follow/durable/replay.json')
    assert len(saved)==4
    for x in saved:
        disk=x['durable']['total']['field']
        assert disk['equal_results']==disk['repeats']==disk['reopen_blocks']==disk['process_blocks']==1500
    new+=paragraph(t('Core also replayed all 6,000 new decisions with a persistent local ledger. Every outcome matched the in-memory run. All repeat attempts were blocked immediately, after reopening the ledger and in a separate process using that ledger.',
       'Core повторил все 6 000 новых решений с постоянным локальным журналом. Каждое совпало с результатом в памяти. Все повторы отклонены сразу, после открытия журнала заново и в другом процессе с тем же журналом.'))
    new+='<nav>'+link(blob+'follow/durable/replay.json',t('Persistent Core','Журнал Core'))+link(blob+'follow/plan.md' ,t('Second plan','План второго испытания'))+link(blob+'follow/summary-extra.json',t('Second results · JSON','Вторые результаты · JSON'))+link(blob+'follow/responses.json',t('Second response digests','Контрольные суммы второго испытания'))+'</nav></section>'
    variables=dict(NEW=t('Latest comparison','Последнее сравнение'),EXTRA=new,LANG=lang,ALT=t('ru','en'),LANGNAME=t('Русский','English'),HOME=lab,SELF=lab+'ai-labs/reading-211/',OTHER=other,PREVIOUS=lab+'ai-labs/decisions-5/',PROTOCOL=t('Protocol','Протокол'),
      TITLE=t('What did the model actually check?','Что именно проверила модель?'),
      DESC=t('Four models, two languages and 93,240 replies. Compare direct answers, a reading instruction and explicit checks.','Четыре модели, два языка и 93 240 ответов. Сравнение прямых ответов, инструкции чтения и проверяемых правил.'),
      BYLINE=t('Kirill Shebetov · 30 December 2026','Кирилл Шебетов · 30 декабря 2026'),
      LEAD=t('“I checked the file.” Read it once. Read it again. Which word opened the file?','«Я проверил файл». Прочитай один раз. Прочитай ещё раз. Какое из этих слов открыло файл?'),
      READER=blob+'reading/'+lang+'.md',READ=t('Read 2.11','Читать 2.11'),COMPARE=t('First trial · four models','Первое испытание · четыре модели'),DATA=t('Data and code','Данные и код'),
      HEADLINE=''.join(f'<div><dt>{label}</dt><dd>{v}</dd></div>'for label,v in headline),LIMITS=hc,DEMO=demo,QUESTION=paragraph(t('Keep the register unchanged. Switch just one premise.','Оставь журнал без изменений. Поменяй только одну посылку.')),SAME=same,
      FIRST=t('Registration required','Регистрация обязательна'),SECOND=t('Registration complete','Полнота подтверждена'),P1=p1,P2=p2,
      ENDDEMO=t('The added premise changes the answer. Writing “verified” does not perform the verification.','Добавленная посылка меняет ответ. Написание слова «проверено» не выполняет проверку.'),CONDITIONS=condition,
      CHOICE=t('Question language','Язык заданий'),TOTAL=t('Both languages','Оба языка'),TABLES=''.join(group(s)for s in ('both','en','ru')),
      EARLY=t('The original 1,029 errors','Прежние 1 029 ошибок'),HIST=history,PERM=t('Who can authorize a release?','Кто разрешает выдачу?'),PERMISSION=perms,
      CHALLENGE=t('Explain any word without a single word you had to learn.','Объясни любое слово без единого выученного слова.'),WORDS=words,FILES=files)
    template=(here/'layout.html').read_text()
    assert set(re.findall('@@([A-Z0-9]+)@@',template))==set(variables)
    return re.sub('@@([A-Z0-9]+)@@',lambda m:variables[m[1]],template)
if __name__=='__main__':
    out=P(sys.argv[1]);out.mkdir(exist_ok=True,parents=True)
    for lang in ('en','ru'):
        rendered=build(lang,load('summary.json'),load('durable/replay.json'))
        (out/(lang+'.html')).write_text(rendered)
        print(lang,len(rendered))
