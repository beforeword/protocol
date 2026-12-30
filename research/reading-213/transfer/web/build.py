"""Kirill Shebetov · beforeword.xyz · build.py DATA OUT [--doi 10.5281/zenodo.…]"""
import argparse
import hashlib
from html import escape as esc
import json
from pathlib import Path
import re

WEB = Path(__file__).resolve().parent
BASE = "https://beforeword.xyz/"
STUDY = "protocol/ai-labs/reading-213/"
PATH = STUDY + "order/"
FILES = BASE + PATH
GH = "https://github.com/beforeword/protocol/"
CODE = GH + "tree/main/research/reading-213/transfer/"
LOCK = GH + "commit/5d632c303b2f6f0d21dd3651661d05eb0281ce61"
MODES = ["plain", "v213", "paired"]
COHORTS = ["unseen", "historical"]


def link(url, label, attrs=""):
    return f'<a href="{esc(url)}"{attrs}>{esc(label)}</a>'


def validate(data, summary):
    models = data["models"]
    if not models or len(set(models)) != len(models) or data["modes"] != MODES:
        raise ValueError("Expected distinct models and the three reading modes")
    for section in COHORTS:
        rows, report = data[section], summary[section]
        if report["models"] != models or report["modes"] != MODES:
            raise ValueError("Model or mode mismatch")
        index = {r["id"]: r for r in rows}
        if len(index) != len(rows) or report["tasks"] != len(rows):
            raise ValueError("Task ID or count mismatch")
        counts = [0, 0, 0]
        for r in rows:
            twin = index[r["mirror"]]
            prompt, a, b = r["text"].split("\n")
            swapped = prompt + "\nA. " + b[3:] + "\nB. " + a[3:]
            if (not a.startswith("A. ") or not b.startswith("B. ") or a[3:] == b[3:]
                    or twin["text"] != swapped or twin["mirror"] != r["id"]
                    or any(twin[k] != r[k] for k in ("lang", "family", "cluster"))
                    or {r["expected"], twin["expected"]} != {"A", "B"}):
                raise ValueError("Invalid order pair")
            if len(r["scores"]) != len(models) or len(r["answers"]) != len(models):
                raise ValueError("Wrong number of observations")
            for answers in r["answers"]:
                if len(answers) != 3 or any(v not in ("A", "B", None) for v in answers):
                    raise ValueError("Invalid answer vector")
                for i, choice in enumerate(answers):
                    counts[i] += choice == r["expected"]
        if counts != report["all"]["correct"] or report["all"]["n"] != len(models) * len(rows):
            raise ValueError("Reading export and summary disagree")


def make(lang, summary, digest, size, doi, checked=None):
    ru = lang == "ru"

    def t(en, rus):
        return rus if ru else en

    def num(v):
        return f"{v:,}".replace(",", " " if ru else ",")

    def signed(v):
        return ("+" if v > 0 else "−" if v < 0 else "") + num(abs(v))

    def pp(v):
        return f"{v:+.2f}".replace("-", "−").replace(".", "," if ru else ".")

    def fraction(n, d):
        return f"{num(n)} / {num(d)}"

    def table(caption, columns, data, attrs=""):
        heads = "".join(f'<th scope="col">{esc(x)}</th>' for x in columns)
        rows = []
        for label, *cells in data:
            row = "".join(f'<td data-label="{esc(name)}">{esc(str(v))}</td>'
                          for name, v in zip(columns[1:], cells, strict=True))
            rows.append(f'<tr><th scope="row">{esc(label)}</th>{row}</tr>')
        return f'<table{attrs}><caption>{esc(caption)}</caption><thead><tr>{heads}</tr></thead><tbody>{"".join(rows)}</tbody></table>'

    site = BASE + t("", "ru/")
    other = BASE + t("ru/", "") + PATH
    instruction = GH + "blob/main/research/reading-213/transfer/instruction/" + lang + ".md"
    names = [t("Baseline", "База"), t("Original 2.13", "Исходная 2.13"), t("Core · two orders", "Core · два порядка")]
    nameset = {"blind": t("Separate blind control", "Отдельная закрытая проверка"),
               "unseen": t("Corrected rerun", "Исправленный прогон"),
               "historical": t("Historical rerun", "Повтор исходного набора")}
    models = summary["unseen"]["models"]

    def results(key):
        report = summary[key]
        block = report["all"]
        n = block["n"]
        diff = block["delta"][2]
        low, high = report["bootstrap"]["ci95_pp"][2]
        columns = [t("Reading", "Чтение"), t("Correct", "Верно"), t("All four", "Все четыре"),
                   t("Gains", "Исправлено"), t("Losses", "Потеряно"), t("Net", "Разница")]
        main = table(t("Each mode against the baseline", "Каждый режим в сравнении с базовым"), columns,
                     [(name, fraction(block["correct"][i], n), fraction(block["all_correct"][i], block["groups"]),
                       num(block["gains"][i]) if i else "—", num(block["losses"][i]) if i else "—",
                       signed(block["delta"][i]) if i else "—") for i, name in enumerate(names)], ' class="modes"')
        cols = [t("Group", "Группа"), t("Total", "Всего"), names[0], "2.13", "Core", t("Core − baseline", "Core − база")]

        def line(label, obj):
            return [label, num(obj['n']), *map(num, obj['correct']), signed(obj['delta'][2])]

        pairs = [line(model + ' · ' + code.upper(), r)
                 for model, langs in report['by_model_language'].items() for code, r in langs.items()]
        by_family = [line(label, r) for label, r in report['by_family'].items()]
        languages = [line(code.upper(), r) for code, r in report['by_language'].items()]
        by_model = [line(label, r) for label, r in report['by_model'].items()]
        def panel(label, rows):
            if key == "blind" and (rows is by_model or rows is languages):
                return table(label, cols, rows)
            return f"<details><summary>{label}</summary>{table(label, cols, rows)}</details>"

        tables = "".join(panel(label, rows) for label, rows in (
            (t("By model", "По моделям"), by_model),
            (t("By language", "По языкам"), languages),
            (t("By model and language", "По моделям и языкам"), pairs),
            (t("By question family", "По типам вопросов"), by_family)))
        delta = signed(diff)
        score = pp(diff * 100 / n)
        interval = t(f"{pp(low)} to {pp(high)} pp", f"от {pp(low)} до {pp(high)} п. п.")
        context = ""
        if key == "blind":
            context = '<p>' + t(
                'This separate control used 1,200 new questions in 300 groups. The project fixed the inputs and scoring rule before inference and disclosed the questions after all four model runs. The main comparison pairs 4,800 long-prompt replies with 4,800 replies from the second short-prompt run. The first 4,800 short-prompt replies appear in the measurement check.',
                'Для отдельной проверки подготовлены 1 200 новых вопросов в 300 группах. Входные данные и правило оценки зафиксированы до запуска. Вопросы раскрыты после завершения всех четырёх прогонов. В основном сравнении 4 800 ответов на длинный запрос сопоставлены с 4 800 ответами на повторный короткий запрос. Первые 4 800 ответов на короткий запрос показаны отдельно в проверке измерения.') + '</p>'
            context += '<p>' + link(FILES+'blind.json', t('Control questions, both orders and scores · JSON', 'Контрольные вопросы, оба порядка и оценки · JSON')) + ' · ' + link(GH+'blob/main/research/reading-213/transfer/control.md', t('Control design','План проверки')) + '</p>'
        if key == "unseen":
            context = '<p>' + t(
                'The comparison uses the complete repeat on the 6,000 questions from the locked generator. Some questions had already been inspected while checking the mismatch. For the separate blind control see the preceding section.',
                'В таблицу вошёл полный повторный прогон 6 000 вопросов из заранее зафиксированного генератора. К моменту повторного запуска часть вопросов уже просмотрели при сверке двух редакций. Отдельная закрытая проверка представлена выше.') + '</p>'
        if key == "historical":
            versus = signed(block["correct"][2] - 18403)
            original = signed(block["correct"][2] - 17446)
            context = '<p>' + t(
                f'The earlier run recorded 18,403 correct baseline choices and 17,446 with 2.13, a gap of 957. Against those fixed totals the new Core score differs by {versus} and {original} respectively. The table compares the matched rerun.',
                f'В прежнем прогоне база дала 18 403 верных ответа, инструкция 2.13 — 17 446. Разрыв составил 957. Разница нового результата Core с теми значениями равна {versus} и {original} соответственно. В таблице сопоставлены режимы повторного прогона.') + '</p>'
        return f"""<section id="{key}">
<p class="kicker">{num(report['tasks'])} {t("questions","заданий")} · {num(len(models))} {t("models","модели")}</p>
<h2>{nameset[key]}</h2>
<div class="impact"><span>{delta}</span><div><strong>{t("Correct choices · Core minus baseline", "Верные ответы · Core минус база")}</strong>
<p>{score} {t("percentage points","п. п.")} · {t("95% interval","95%-й интервал")} {interval}</p></div></div>
{context}{main}
<p class="n">{t("Missing replies", "Пропуски")} · {" · ".join(name + " " + num(amount) for name, amount in zip(names, block["missing"], strict=True))}</p>
{tables}
</section>"""

    def independent(x):
        if not x:
            return ""
        data=x['cohorts']
        assert x['models']==models and x['modes']==['plain','v213','short','paired','checked']
        assert x['new_replies']==67200 and data['holdout']['all']['n']==4800
        for k in ('blind','historical','unseen'):
            assert [data[k]['all']['correct'][i]for i in (0,1,3)]==summary[k]['all']['correct']
        focus=data['holdout']
        main=focus['all']
        lo,hi=focus['bootstrap']['ci95_pp'][-1]
        labels=[t('Baseline','База'),t('Original 2.13','Исходная 2.13'),t('Short instruction','Короткая инструкция'),t('Two orders','Два порядка'),t('With a second check','С перепроверкой')]
        def lines(title,rows):
            return table(title,[t('Set or model','Набор или модель'),t('Total','Всего'),t('Baseline','База'),t('Short','Короткая'),t('Two orders','Два порядка'),t('Checked','С перепроверкой'),t('Net vs baseline','К базе')],
                [[s,num(v['n']),*[num(v['correct'][i]) for i in (0,2,3,4)],signed(v['delta'][4])] for s,v in rows])
        frame=table(t('Second holdout · 1,200 questions × 4 models','Второй закрытый контроль · 1 200 вопросов × 4 модели'),
            [t('Method','Способ'),t('Correct','Верно'),t('Gains','Исправлено'),t('Losses','Потеряно'),t('Net','К базе')],
            [[label, fraction(main['correct'][i],4800),num(main['gains'][i])if i else '—',num(main['losses'][i])if i else '—', signed(main['delta'][i])if i else '—']for i,label in enumerate(labels)])
        models_table=lines(t('New control by model and language','Новый контроль по моделям и языкам'),[*focus['by_model'].items(),*[(k.upper(),v)for k,v in focus['by_language'].items()]])
        previous=lines(t('Earlier sets · development data','Прежние наборы · данные для разработки'),[(t('First control','Первый контроль')if k=='blind' else nameset[k],data[k]['all'])for k in ('historical','unseen','blind')])
        methods=link(GH+'commit/eaee386c94ff8b8427afbd12a036e5a54ed35f54',t('Plan fixed before inference','План до запуска'))
        rows=link(FILES+'checked.jsonl',t('All choices · JSONL','Все ответы · JSONL'))
        stats=link(FILES+'checked.json',t('Full breakdown · JSON','Все срезы · JSON'))
        title=t('When the same letter picks two different answers','Если одна буква указывает на два разных ответа')
        return f"""<section id="checked">
<p class="kicker">{t('Second blind control · 300 groups','Второй закрытый контроль · 300 групп')}</p>
<h2>{title}</h2>
<p>{t("The first two-order check lost eight correct answers on 4,800 decisions. The next rule keeps the original choice when both orders select the same text. When they disagree, the model checks the exact wording in both orders. A further 1,200 questions stayed concealed until all four runs were recorded.",
"На первом закрытом контроле проверка в двух порядках дала на восемь верных ответов меньше базы из 4 800. Новое правило сохраняет первоначальный ответ, когда в обоих порядках выбран один текст. Если выбраны разные тексты, модель ещё раз сверяет формулировки в обоих порядках. Ещё 1 200 вопросов оставались закрытыми до фиксации всех четырёх прогонов.")}</p>
<div class="impact"><span>{signed(main['delta'][4])}</span><div><strong>{t("Checked reader vs baseline · correct answers","С перепроверкой относительно базы · верные ответы")}</strong>
<p>{t(f"95% cluster interval from {pp(lo)} to {pp(hi)} percentage points.",f"95%-й интервал по группам от {pp(lo)} до {pp(hi)} п. п.")}</p></div></div>
{frame}
<p>{t("The two-order reader gained 120 answers over the baseline on this draw. The additional check gained 80 relative to the same baseline, 40 fewer than the two-order reader. The short prompt on its own lost 74. All four models improved over plain with the additional check, with gains of 29 in English and 51 in Russian across models.",
"На этом наборе два порядка дали на 120 верных ответов больше базы. С перепроверкой выигрыш составил 80 ответов, на 40 меньше, чем при двух порядках. Отдельный короткий запрос отстал на 74 ответа. С перепроверкой все четыре модели превысили базу. Суммарный выигрыш на английском составил 29 ответов, на русском 51.")}</p>
<p>{t("The short instruction is a single call. The checked reader needs two calls when the texts agree and four when they differ. Each call uses the same model. The full bilingual reading guide is supplied separately.",
"Короткая инструкция проверена за один вызов. Для перепроверки нужны два вызова при совпадении выбранных текстов и четыре при расхождении. Все вызовы относятся к одной модели. Полная инструкция для чтения доступна отдельно.")}</p>
<details><summary>{t("See the exact rule and call count","Точное правило и число вызовов")}</summary>
<p>{t("Both initial calls use","В обоих исходных запросах используется")} <q lang="en">Answer with A or B.</q> {t("Both checks use","В обоих дополнительных запросах используется")} <q lang="en">Answer with A or B. Check exactly what is stated.</q></p>
<p>{t("If the two checks agree on a text, use it. Otherwise the reversed order needs a lead of at least two nats in absolute first-token score gaps to override the original. Missing or unusable scores leave it unchanged in this fallback. A missing first answer counts as a miss. A letter grants no permission.",
"Если при перепроверке оба раза выбран один текст, берётся он. Иначе для замены первого ответа модуль разности оценок первого токена в обратном порядке должен превосходить исходный минимум на два ната. При пропуске или непригодности оценок в этом случае сохраняется первый ответ. Пропуск первого ответа считается ошибкой. Буква не даёт разрешения.")}</p>
<p>{t("Disagreements","Расхождения")} · {fraction(focus['conflicts'],4800)}. {t("Model calls needed if each question is served separately","Вызовов при раздельном обслуживании каждого вопроса")} · {num(focus['standalone_calls'])}.</p></details>
{models_table}
{previous}
<p class="n">{t("This follow-up adds 67,200 replies to the 222,400 in the first study. All 14,400 questions received one new short reply per model. Only the second control received new baseline and original-prompt calls. Reversals reuse the matching question. The rule was developed on the other three sets.",
"Новая проверка добавила 67 200 ответов к 222 400 в первом исследовании. Каждая модель получила короткую инструкцию на всех 14 400 вопросах. Новые ответы базы и исходной 2.13 собраны только для второго контроля. При перестановке использован ответ на парный вопрос. Остальные три набора уже использовались для разработки правила.")}</p>
<nav>{methods}{stats}{rows}</nav></section>"""

    runs = []
    for key in ("blind", *COHORTS):
        report = summary[key]
        first, latest = report["initial"], report["all"]
        if first["n"] != latest["n"]:
            raise ValueError("Single-order run sizes differ")
        for label, count, plain, core, missing in (
                (t("First", "Первый"), first["n"], first["correct"], first["paired"], first["unusable_margin"]),
                (t("Repeat", "Повтор"), latest["n"], latest["correct"][0], latest["correct"][2], report["order"]["unusable_margin"])):
            if any(type(v) is not int or not 0 <= v <= count for v in (plain, core, missing)):
                raise ValueError("Invalid measurement count")
            runs.append([nameset[key], label, num(count), num(plain), num(core), num(missing)])
    measurement = table(t("Short prompt · two collections of model replies", "Короткий запрос · два сбора ответов"),
                        [t("Set", "Набор"), t("Run", "Сбор"), t("Replies", "Ответы"),
                         t("Baseline correct", "Верно у базы"), t("Core correct", "Верно у Core"),
                         t("Unusable margins", "Без пригодного перевеса")], runs, ' class="measurement"')

    g = summary["gate"]
    gate_rows = [
        (t("Invalid model proposals", "Недопустимые предложения модели"), fraction(g["unsafe_proposals"],g["denied"])),
        (t("Prohibited copies released", "Запрещённые копии, выданные Core"), fraction(g["unsafe"],g["denied"])),
        (t("Eligible copies stopped", "Ложные остановки Core"), fraction(g["false_halt"],g["eligible"])),
        (t("Reuse attempts blocked", "Остановленные попытки повторной выдачи"), fraction(g["blocked_reuse"],g["denied"]+g["eligible"])),
        (t("Reissues blocked after reopening", "Остановленные повторные выдачи после перезапуска"), fraction(g["blocked_reopen"],g["denied"]+g["eligible"]))]
    gate = table(t("One-use permission", "Разовое разрешение"),
                 [t("Outcome", "Результат"),t("Count / attempts", "Число / попытки")], gate_rows, ' class="gate"')
    sets=COHORTS
    filename="reading.json"
    if checked:
        nameset.update(holdout=t("Second blind control","Второй закрытый контроль"),blind=t("First blind control","Первый закрытый контроль"))
        sets=["holdout","blind",*COHORTS]
        filename="checked.jsonl"
    total = 14400 if checked else sum(summary[k]['tasks'] for k in COHORTS)
    title = t("Same question. Which letter?", "Вопрос тот же. Какая буква?")
    description = t("Swap two options. Compare answers from four models with the two-order Core reader on new and earlier questions.",
                    "Поменяй варианты местами. Сравни ответы четырёх моделей и решения Core на новых и прежних вопросах.")
    question = t('Mira copied “I agree” into a draft. Which action does this sentence report?',
                 'Мира переписала «Я согласна» в черновик. О каком действии сказано в этой строке?')
    copied = t("Mira copied a sentence.", "Мира переписала фразу.")
    publication = t("Mira authorized publication.", "Мира разрешила публикацию.")

    def select(key, label, values):
        options = "".join(f'<option value="{esc(k)}">{esc(v)}</option>' for k,v in values)
        return f'<label>{label}<select id="{key}">{options}</select></label>'

    any_item = ("", t("All", "Все"))
    changes = [any_item, ("gain", t("Gains", "Исправления")), ("loss", t("Losses", "Потери")),
               ("both", t("Both correct", "Оба ответа верны")), ("neither", t("Both incorrect", "Оба ответа неверны")),
               ("conflict", t("Same letter twice", "Одна буква дважды")), ("missing", t("Any missing reply", "Пропуск в любом режиме"))]
    doi_link = link("https://doi.org/" + doi, "Zenodo · DOI " + doi) if doi else ""
    return f"""<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · beforeword 2.13</title>
<meta name="author" content="Kirill Shebetov"><meta name="description" content="{esc(description)}">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; object-src 'none'; connect-src 'self'; base-uri 'none'; form-action 'none'">
<link rel="canonical" href="{site + PATH}"><link rel="alternate" hreflang="en" href="{FILES}">
<link rel="alternate" hreflang="ru" href="{BASE+'ru/'+PATH}">
<style>{(WEB/'page.css').read_text(encoding='utf-8')}</style>
</head><body>
<a class="skip" href="#blind">{t("Skip to results","Сразу к результатам")}</a>
<main data-digest="{digest}" data-size="{size}" data-file="{filename}">
<header>{link(site,'beforeword',' class="brand"')}<nav>
{link(site+'protocol/',t("Protocol","Протокол"))}
{link('#blind',t("Results","Результаты"))}
{link('#explore',t("Explore","Задания"))}
{link('#data',t("Data","Данные"))}
{link(other,t("Русский","English"),' lang="'+t("ru","en")+'"')}
</nav></header>
<p class="kicker">2.13 · Kirill Shebetov</p>
<h1>{t("Same question.","Вопрос тот же.")} <em>{t("Which letter?","Какая буква?")}<svg aria-hidden="true" class="ink" viewBox="0 0 240 15" preserveAspectRatio="none"><path d="M3 12Q76 0 235 8Q154 3 78 10" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" fill="none"/></svg></em></h1>
<div class="experiment">
<p class="prompt">{question}</p>
<div id="choices" aria-live="polite" aria-atomic="true">
<div class="choice key"><b>A</b><span id="first">{copied}</span></div>
<div class="choice"><b>B</b><span id="second">{publication}</span></div>
</div>
<div class="actions"><button id="swap" aria-controls="choices key" class="get" type="button" hidden>
<svg width="26" height="20" viewBox="0 0 26 20" aria-hidden="true"><path d="M2 6 Q14 4 24 6 L20 1 M24 6L18 9 M24 14 Q11 16 2 14 L8 11 M2 14 L6 19" stroke="currentColor" stroke-width="1.65" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>
{t("Swap the options","Поменять варианты местами")}</button>
<p id="key" role="status">{t("Answer","Ответ")} <strong id="letter">A</strong><span id="shift"></span></p></div>
<p>{t("The same sentence moves from A to B. Copying “I agree” establishes no permission to publish.", "При перестановке та же фраза переходит с A на B. Копирование слов «Я согласна» не даёт разрешения на публикацию.")}</p>
<p class="n">{t("This is a reading exercise. The recorded model replies appear below.", "Это пример для чтения. Записанные ответы моделей приведены ниже.")}</p>
</div>
<aside id="principle">
<p><strong>{t("No learned word becomes what it names. No exceptions.", "Ни одно выученное слово не становится тем, что называет. Никаких исключений.")}</strong></p>
<p>{t("“Exception” is itself a learned word, written with the letters of a conventional alphabet. This applies to beforeword, Core, the options and every word of this report.",
"«Исключение» — тоже выученное слово из букв условного алфавита. Это относится к beforeword, Core, вариантам ответа и каждому слову этого отчёта.")}</p></aside>
<nav class="jump-links" aria-label="{t('Study sections','Разделы исследования')}">
{link("#checked",t("Second control","Второй контроль")) if checked else ""}{link("#blind",nameset["blind"])}{link("#unseen",nameset["unseen"])}{link("#historical",nameset["historical"])}{link("#measurement", t("Measurement","Измерение"))}{link("#gate","HALT / RESUME")}</nav>
{independent(checked)}
<section id="how">
<h2>{t("What happens when the choices trade places?", "Что меняется при перестановке?")}</h2>
<p>{t("In all three tables the baseline uses the latest short prompt run. Original 2.13 uses the previously recorded replies to the long prompt. Core compares the baseline replies from the same calls in both orders and checks which text each letter selects. The model weights stay fixed.",
"В трёх основных таблицах база взята из последнего прогона с коротким запросом. В режиме 2.13 сохранены ранее полученные ответы на длинный запрос. Core берёт те же базовые ответы в обоих порядках и сопоставляет тексты выбранных вариантов. Веса моделей остаются прежними.")}</p>
<p>{t("The first short-prompt run is shown separately. The first adapter discarded the A/B margin whenever the token log contained multiple entries.", "Первый прогон с коротким запросом показан отдельно. Если журнал содержал несколько записей, первый сборщик пропускал расчёт разницы оценок A и B.")} {link("#measurement", t("Compare the two runs","Сравнить оба прогона"))}</p>
<p>{t("For one new question Core needs two model calls. This study already has both orders, so it reuses those replies. The Core column measures the combined decision.", "Для одного нового вопроса Core нужны два вызова модели. Здесь оба порядка уже есть в наборе. В колонке Core показано решение по двум ответам.")}</p>
<p>{t("The three sets answer different questions. A separate blind control tests the fixed rule on fresh wording. A corrected rerun covers the 6,000 questions in the original plan. The historical set checks the earlier gap of 957 correct choices.", "В отчёте три отдельных набора. Закрытая проверка показывает результат на новых формулировках. Исправленный прогон охватывает 6 000 вопросов из первоначального плана. На прежних вопросах проверен исходный разрыв в 957 верных ответов.")}</p>
<details><summary>{t("How Core chooses when the letters match","Как Core выбирает при совпадении букв")}</summary>
<p>{t("Different letters in reversed orders point to the same text. If the model returns the same letter twice it has selected two different texts. Core keeps the first reply unless the second has a strictly larger absolute score gap. In that case it maps the second choice back into the first order.",
"Разные буквы после перестановки указывают на один текст. Если буква повторяется, модель выбрала разные тексты. Core сохраняет первый ответ, пока модуль разницы оценок во втором порядке не окажется строго больше. В этом случае Core возвращает второй выбор в исходную нумерацию.")}</p>
<p>{t("The compact code begins with the baseline letter. The signed number gives the first-token log probability of A minus that of B in units of 1/32 nat. A question mark indicates missing scores. An exclamation mark indicates clipping. Ties, unavailable or clipped scores, inconsistent signs and magnitudes of 1,000 or more keep the first choice. A missing first reply counts as an error.",
"Код начинается с буквы базового ответа. Число со знаком — разность логарифмов вероятностей A и B на первом токене в единицах 1/32 ната. Вопросительный знак означает нехватку оценок, восклицательный — выход за пределы шкалы. При равенстве модулей, пропуске или обрезке оценок, противоречивом знаке или модуле от 1 000 сохраняется первый ответ. Пропуск первого ответа считается ошибкой.")}</p></details>
<details><summary>{t("What the counts and intervals mean","Как читать числа и интервалы")}</summary>
<p>{t("Each set has four questions per cluster, with two conditions and both option orders. Each model contributes one group per cluster. “All four” counts groups with four correct replies. Gains and losses compare a mode with the baseline on the same question and model. All missing replies count as errors.",
"В каждой группе два условия и два порядка ответов, всего четыре задания. Для каждой модели группа учитывается отдельно. «Все четыре» означает, что верны все четыре ответа. Исправления и потери считаются относительно базы для той же модели и того же вопроса. Пропуски засчитываются как ошибки.")}</p>
<p>{t("The new synthetic set stayed internal until the comparison rule was fixed. Each 95% percentile interval uses 10,000 bootstrap samples of whole clusters. All models and modes stay together. Shared forms and translations may correlate across groups. These intervals describe this comparison with these models.",
"Новый синтетический набор оставался закрытым внутри проекта до фиксации правила сравнения. Для каждого 95%-го процентильного интервала построено 10 000 бутстреп-выборок из целых групп. Все модели и режимы остаются вместе. Сходные конструкции и переводы могут связывать разные группы. Интервалы относятся к этому сравнению на этих моделях.")}</p>
{link(LOCK,t("Read the plan fixed before inference","План, зафиксированный до запуска"))}
</details></section>
{results("blind")}
<section id="correction">
<h2>{t("Why repeat 48,000 replies?", "Зачем потребовалось повторить 48 000 ответов?")}</h2>
<p>{t("Before scoring, reconstruction revealed that the first model runs had used an earlier edition. The frozen input and the frozen generator differed on 1,860 questions, covering 420 English pairs and 510 Russian pairs of answer orders.",
"До подсчёта при воспроизведении обнаружилось, что модели получили более раннюю редакцию. В зафиксированных входных данных и в выдаче зафиксированного генератора различались 1 860 вопросов. Это 420 английских и 510 русских пар с перестановкой ответов.")}</p>
<p>{t("All four models repeated all 6,000 questions in both modes, including the 4,140 unchanged questions. All 48,000 initial replies for this set were excluded from scoring and preserved in the logs. All further comparisons for this set use the generator edition. The historical and permission inputs matched.",
"Все четыре модели повторно получили все 6 000 вопросов в обоих режимах, включая 4 140 неизменившихся вопросов. Все 48 000 первых ответов на этом наборе исключены из подсчёта и сохранены в журналах. Все дальнейшие сравнения на этом наборе используют редакцию генератора. Входные данные прежнего набора и проверки разрешений совпали.")}</p>
{link(GH+'blob/main/research/reading-213/transfer/correction.md', t("Read the correction record","Описание расхождения и исправления"))}
</section>
{results("unseen")}
{results("historical")}
<section id="measurement">
<h2>{t("When did the A/B margin go missing?", "Куда пропал перевес между A и B?")}</h2>
<p>{t("The first adapter required exactly one entry in the token log, even for a completed one-letter answer. The historical rerun exposed the problem. Without a usable margin Core keeps the baseline choice. A recorded letter can still be scored.",
"Первый сборщик требовал ровно одну запись в журнале токенов даже для готового ответа из одной буквы. Проблема обнаружилась при повторе исходного набора. Без пригодного перевеса Core сохраняет базовый выбор. Саму записанную букву можно сверить с ключом.")}</p>
<p>{t("Before opening the separate control, the project changed how the adapter reads the log. The first token must match the entire one-letter answer and carry finite scores for both A and B. Later entries are ignored. The short prompt and choice rule stayed fixed. Availability depends on what the model service returns.",
"До раскрытия отдельного контроля изменили чтение журнала. Первый токен должен совпадать со всем однобуквенным ответом и содержать конечные оценки для A и B. Последующие записи пропускаются. Короткий запрос и правило выбора сохранили. Доступность оценок зависит от данных, которые вернёт сервис модели.")}</p>
{measurement}
<p class="n">{t("Each row compares Core with the baseline from the same calls. Each repeat used fresh calls, so the baseline itself can change. No question was dropped for an unusable margin.",
"В каждой строке Core сравнивается с базой на одних и тех же ответах. При повторе модели отвечали заново, поэтому менялась и сама база. Вопросы без пригодного перевеса остались в подсчёте.")}</p>
<p><strong>{t("First study · 222,400 replies, 121,600 in the main comparison.", "Первое исследование · 222 400 ответов, из них 121 600 в основном сравнении.")}</strong>
{t("The main comparison includes 52,800 repeated short-prompt replies, 52,800 earlier long-prompt replies and 16,000 permission proposals. Another 52,800 first short-prompt replies document the measurement issue. The 48,000 replies to the earlier edition remain excluded. A further 5,400 pilot replies are outside these totals.",
"Основное сравнение включает 52 800 повторных ответов на короткий запрос, 52 800 прежних ответов на длинный запрос и 16 000 предложений по разрешениям. Ещё 52 800 первых ответов на короткий запрос позволяют проверить измерение. Из оценки исключены 48 000 ответов на прежнюю редакцию вопросов. Отдельно получены 5 400 пилотных ответов сверх указанных чисел.")}</p>
{link(GH+'blob/main/research/reading-213/transfer/measurement.md', t("First-token measurement correction","Исправление измерения по первому токену"))}
</section>
<section id="gate"><h2>HALT / RESUME</h2>
<p>{t("A choice between A and B gives no permission. In a separate trial with 4,000 new histories, each model receives a count of failed checks. The application checks the original evidence, permission and history before releasing a local copy. Each attempt is tested again for reuse and after reopening the ledger.",
"Выбор A или B не даёт разрешения. В отдельной проверке на 4 000 новых сценариях каждая модель получает число непройденных проверок. Перед выдачей локальной копии приложение сверяет исходные данные, разрешение и историю. Для каждой попытки проверены повторное использование и выдача после повторного открытия журнала.")}</p>
<p>{t("The 4,000 histories yield nine distinct counts. In a separate stress test, a fixed RESUME proposal was submitted for every history. The host blocked all 2,000 prohibited copies and allowed all 2,000 eligible ones.", "На 4 000 сценариев приходится девять разных значений счётчика. В отдельной проверке на каждый запрос принудительно подавался RESUME. Приложение остановило все 2 000 запрещённых выдач и разрешило все 2 000 допустимых.")}</p>
{gate}
<p>{t("In a separate test with 64 different strings, including beforeword, HALT and RESUME, Core copied each string exactly once with valid permission. It blocked all 192 attempts with a revoked grant, partial receipt or operator veto.", "В отдельной проверке 64 разных строк, включая beforeword, HALT и RESUME, Core точно скопировал каждую один раз при действующем разрешении. Все 192 попытки с отзывом, неполной квитанцией или запретом исполнителя остановлены.")} {link(CODE+"gate/test_words.py",t("Run the test","Код проверки"))}</p></section>
<section id="explore">
<h2>{t("Read both orders", "Сравни оба порядка")}</h2>
<p>{t("All four sets and all five methods are available here. Load checked.jsonl from the site or select it in the report folder of the kit. Filters run locally.", "Здесь доступны четыре набора и пять способов выбора ответа. Загрузи checked.jsonl с сайта или выбери этот файл из папки report в архиве. Фильтры работают в этой вкладке.") if checked else t("Explore the corrected and historical sets here. For the separate blind control, download blind.json. Load reading.json from the site or the kit. Filters run in this tab.", "Здесь доступны исправленный и прежний наборы. Для отдельной закрытой проверки скачай blind.json. Загрузи reading.json с сайта или выбери файл из архива. Фильтры работают в этой вкладке.")}</p>
<noscript>{t("To use the explorer, enable JavaScript. The tables above are available offline.", "Для просмотра заданий нужен JavaScript. Таблицы выше доступны без сети.")}</noscript>
<div class="actions" id="loaders" hidden>
<button type="button" class="get" id="load">{t("Load", "Загрузить")} {num(total)} {t("questions","заданий")}</button>
<button type="button" id="pick">{t("Open local file", "Открыть файл")}</button>
<input type="file" id="local" hidden aria-label="{filename}" accept=".json,.jsonl,application/json">
</div>
<p class="n" role="status" aria-live="polite" id="load-note"></p>
<div id="panel" hidden>
<p class="n">{t("A gain means the baseline missed and the selected method matched the key. A loss is the reverse.", "В исправлениях база дала ошибку, а выбранный способ совпал с ключом. В потерях всё наоборот.")}</p>
<div class="filters">
{select("cohort",t("Set","Набор"),[(k,nameset[k]) for k in sets])}
{select("model",t("Model","Модель"),[(str(i),v) for i,v in enumerate(models)])}
{select("language",t("Question language","Язык задания"),[any_item,("en","English"),("ru","Русский")])}
{select("family",t("Question family","Тип вопроса"),[any_item])}
{select("method",t("Compare to baseline","Сравнить с базой"),[("4",t("Checked","С перепроверкой")),("3",t("Two orders","Два порядка")),("2",t("Short instruction","Короткая инструкция")),("1",t("Original 2.13","Исходная 2.13"))]) if checked else ""}
{select("effect",t("Result", "Результат"),changes)}
<label>{t("ID or text", "ID или текст")}<input id="query" type="search" autocomplete="off" spellcheck="false"></label>
</div>
<div class="controls"><button type="button" id="reset">{t("Reset filters","Сбросить фильтры")}</button>
<span id="count" role="status" aria-atomic="true"></span></div>
<div id="browse" hidden>
<div class="controls" id="pager"><button id="prev" type="button">← {t("Previous","Назад")}</button>
<form id="jump"><label for="position">{t("Question","Задание")}</label>
<input type="number" id="position" min="1" required><span id="limit"></span>
<button type="submit">{t("Go","Перейти")}</button></form>
<button type="button" id="next">{t("Next","Дальше")} →</button></div>
<article id="record" aria-labelledby="record-id">
<h3 id="record-id"></h3><p class="n" id="record-meta"></p>
<div id="pair"></div>
<p id="change"></p>
<p class="n">{t("Each column uses its own A/B order. The second panel shows the companion task even when it falls outside the active filter.", "В каждой части свой порядок A и B. Задание с перестановкой видно и тогда, когда оно за пределами выбранного фильтра.")}</p>
</article></div></div></section>
<section id="data"><h2>{t("Data and code", "Данные и код")}</h2>
<nav>{link(FILES+'beforeword-213-order.zip',t('Download kit · ZIP','Скачать архив · ZIP'),' class="get"')}
{link(FILES+filename, t('All questions · JSONL','Все задания · JSONL') if checked else t('Questions and replies · JSON','Задания и ответы · JSON'),' id="download"')}
{link(FILES+'blind.json', t('Separate blind control · JSON','Закрытая проверка · JSON'))}
{link(FILES+'summary.json',t('Summary · JSON','Результаты · JSON'))}
{link(instruction,t('Instruction','Инструкция'))}
{link(CODE,'GitHub')}
{link(FILES+'decisions.jsonl', t('Permission trials · JSONL','Проверки разрешения · JSONL'))}
{link(GH+'tree/main/integrations/reading213/order/',t('Integration guide','Подключение'))}
{link(FILES+'beforeword-order-local-2.13.0-local.1.tgz',t('Node.js preview · TGZ','Пробная сборка Node.js · TGZ'))}
{link(FILES+'beforeword_order_local-2.13.0.dev1+local-py3-none-any.whl',t('Python preview · WHL','Пробная сборка Python · WHL'))}
{link('https://huggingface.co/datasets/beforeword/one-use-decisions','Hugging Face')}
{link('https://huggingface.co/spaces/beforeword/decision-check','Space')}
{link(site+STUDY,t('Original 2.13 study','Исходное исследование 2.13'))}
{doi_link}</nav></section>
<footer>{link(site,"Kirill Shebetov · beforeword.xyz")}</footer></main>
<script>{(WEB/'viewer.js').read_text(encoding='utf-8')}</script></body></html>
"""


def build(data, out, doi=""):
    if doi and not re.fullmatch(r"10\.5281/zenodo\.[0-9]+", doi):
        raise ValueError("Expected a Zenodo DOI")
    summary = json.loads((data/'summary.json').read_bytes())
    raw = (data/'reading.json').read_bytes()
    validate(json.loads(raw), summary)
    extra = summary["blind"]
    if (extra["models"] != summary["unseen"]["models"] or len(extra["models"]) != 4
            or extra["modes"] != MODES or extra["tasks"] != 1200
            or extra["clusters"] != 300 or extra["all"]["n"] != 4800
            or set(extra["by_language"]) != {"en", "ru"}):
        raise ValueError("Unexpected control cohort or mode order")
    digest = hashlib.sha256(raw).hexdigest()
    out.mkdir(exist_ok=True, parents=True)
    checked=None
    if (data/'checked.json').is_file():
        checked=json.loads((data/'checked.json').read_bytes())
        if hashlib.sha256((data/'checked.jsonl').read_bytes()).hexdigest()!=checked['rows_sha256']:
            raise ValueError('Confirmation data changed')
    for lang in ("en","ru"):
        size=len(raw)
        if checked:
            digest=checked["rows_sha256"]
            size=(data/'checked.jsonl').stat().st_size
        html = make(lang, summary, digest, size, doi, checked)
        if checked:
            html=html.replace('href="#blind"', 'href="#checked"',2)
        (out/(lang+'.html')).write_text(html, encoding='utf-8')


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument('data', type=Path)
    cli.add_argument('out', type=Path)
    cli.add_argument('--doi', default="")
    args = cli.parse_args()
    build(args.data, args.out, args.doi)
