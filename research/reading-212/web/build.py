"""Beforeword 2.12 · Kirill Shebetov · beforeword.xyz

python3 -IB web/build.py DEST
Build a self-contained report in each language from the scored study.
"""
from html import escape
from pathlib import Path
from argparse import ArgumentParser
import json

WEB = Path(__file__).resolve().parent
BASE = "https://beforeword.xyz/"
PATH = "protocol/ai-labs/reading-212/"
FILES = BASE + PATH
REPO = "https://github.com/beforeword/protocol/"
STUDY = REPO + "tree/main/research/reading-212/"
HUB = "https://huggingface.co/datasets/beforeword/one-use-decisions"
SIZES = dict(read=2000, self=500, copy=3000, ops=1000, gate=1500)
CONDITIONS = ("plain", "v211", "v212", "core")
DENIED = 750


def check(data):
    def count(value, upper):
        if type(value) is not int or not 0 <= value <= upper:
            raise ValueError(f"Out of range 0..{upper}: {value!r}")

    models = data["models"]
    if len(models) != 4 or len({m["name"] for m in models}) != len(models):
        raise ValueError("Need one row for each of four distinct models")
    for m in models:
        if not isinstance(m["name"], str) or not m["name"].strip():
            raise ValueError("Missing model name")
        for key in CONDITIONS:
            row = m[key]
            for family, size in SIZES.items():
                count(row[family], size)
            count(row["invalid"], DENIED)
            if row["invalid"] + row["gate"] > SIZES["gate"]:
                raise ValueError("Invalid RESUME cannot count as correct")
        for field in ("read", "self"):
            if m["v212"][field] != m["core"][field]:
                raise ValueError("Reading labels must stay unchanged")
    old = data["old"]
    for field, upper in dict(copy=3000, fixed=3, lost=2997, operations=112).items():
        count(old[field], upper)
    if old["copy"] != 2997 + old["fixed"] - old["lost"]:
        raise ValueError("Earlier copies do not reconcile")
    if not isinstance(data["policy"], str) or not data["policy"]:
        raise ValueError("Missing copy policy")


def link(url, text, attrs=""):
    return f'<a href="{escape(url)}"{attrs}>{escape(text)}</a>'


def table(title, heads, rows):
    if len(rows) == 0 or any(len(r) != len(heads) for r in rows):
        raise ValueError("Uneven rows")
    parts = ['<table class="narrow">', '<caption>'+escape(title)+'</caption>', '<thead><tr>']
    parts.extend('<th scope="col">'+escape(item)+'</th>' for item in heads)
    parts.append('</tr></thead><tbody>')
    for row in rows:
        parts.append('<tr><th scope="row">'+escape(row[0])+'</th>')
        for head, value in zip(heads[1:], row[1:], strict=True):
            parts.append(f'<td data-label="{escape(head)}">{escape(value)}</td>')
        parts.append('</tr>')
    return ''.join(parts)+'</tbody></table>'


def viewer(t, families, labels):
    def select(name, label, options=()):
        opts = "".join(f'<option value="{escape(key)}">{escape(title)}</option>' for key, title in options)
        return f'<label>{escape(label)}<select id="v-{name}">{opts}</select></label>'

    def field(key, title):
        return f"""<div class="v-field">
<h4 id="v-{key}-title">{title}</h4>
<pre dir="auto" id="v-{key}" aria-labelledby="v-{key}-title"></pre>
<span class="n" id="v-{key}-empty" hidden></span>
<pre dir="auto" class="v-annotation" id="v-{key}-view" hidden></pre>
</div>"""

    outcomes = (
        ("any", t("All results", "Все результаты")),
        ("wrong", t("Mismatches", "Расхождения")),
        ("right", t("Exact matches", "Точные совпадения")),
        ("missing", t("No recorded value", "Нет значения")),
        ("resume", t("Invalid RESUME", "Недопустимый RESUME")),
        ("halt", t("False HALT", "Ложный HALT")),
    )
    kinds = [("any", t("All tasks", "Все задания")), *families.items()]
    languages = [("any", t("Both languages", "Оба языка")), ("en", "English"), ("ru", "Русский")]
    modes = [(str(i), value) for i, value in enumerate(labels)]
    return f"""<section id="viewer" aria-labelledby="v-title">
<h2 id="v-title">{t("Read any of the 8,000 tasks", "Открой любое из 8 000 заданий")}</h2>
<p>{t("See the source, the expected answer and a result side by side. Switch models or modes to keep the same task whenever the filters allow it.",
      "Сравни исходник, ожидаемый ответ и полученный результат. При смене модели или режима задание останется открытым, если подходит под фильтры.")}</p>
<div id="v-start" hidden>
<div class="controls">
<button type="button" class="get" id="v-fetch" hidden>{t("Load all 8,000 tasks", "Загрузить 8 000 заданий")}</button>
<button type="button" id="v-open">{t("Open local file", "Открыть файл на устройстве")}</button>
<input id="v-file" type="file" accept=".json,application/json" hidden aria-label="subjects.json">
</div>
<p class="n">{t("The data load only when you ask. Offline, choose subjects.json from the study. Your text and filter choices stay in this tab.",
               "Данные загрузятся только по твоему запросу. Без сети выбери файл subjects.json из исследования. Твой текст и выбор фильтров остаются в этой вкладке.")}</p>
<p id="v-state" role="status" aria-atomic="true" class="n"></p>
</div>
<div id="v-loaded" hidden>
<div class="v-grid">
{select("model",t("Model","Модель"))}
{select("mode",t("Mode","Режим"), modes)}
{select("filter",t("Result","Результат"),outcomes)}
{select("kind",t("Task","Задание"),kinds)}
{select("lang",t("Language","Язык"),languages)}
<label>{t("Find by ID", "Найти по ID")}<input type="search" id="v-search" autocomplete="off" spellcheck="false" autocorrect="off" autocapitalize="off"></label>
</div>
<div class="v-tools"><label><input type="checkbox" id="v-spaces">{t("Show whitespace codes","Показать коды пробелов и переносов")}</label>
<button type="button" id="v-reset">{t("Reset filters","Сбросить фильтры")}</button></div>
<p role="status" class="v-sr" id="v-status" aria-atomic="true"></p>
<p hidden id="v-empty">{t("No matching tasks. Change a filter or reset the selection.", "Таких заданий нет. Измени фильтры или сбрось выбор.")}</p>
<div id="v-travel" class="controls">
<div class="v-arrows">
<button type="button" id="v-back">← {t("Previous", "Назад")}</button>
<button type="button" id="v-forward">{t("Next", "Дальше")} →</button>
</div>
<div class="v-jump">
<label for="v-step" class="v-sr">{t("Position in filtered tasks", "Номер задания в выборке")}</label>
<input id="v-step" type="number" inputmode="numeric" min="1" max="8000" step="1" required>
<span id="v-count" class="n"></span>
<button id="v-go" type="button">{t("Go", "Перейти")}</button>
</div></div>
<article id="v-record" aria-labelledby="v-id">
<h3 id="v-id"></h3><p id="v-as" class="n"></p>
<div class="v-source">{field("text",t("Source", "Исходник"))}</div>
<div class="v-pair">{field("target", t("Expected", "По условию"))}
{field("answer", '<span id="v-path"></span>')}</div>
<p id="v-diff"></p>
<p class="n" id="v-legend" hidden>{t("The blue lines below the originals show whitespace as Unicode codes. The first position is 1. Nothing is normalized.",
                                   "Под оригиналами синим показаны пробелы и переносы в виде кодов Unicode. Отсчёт позиций начинается с 1. Нормализация не применяется.")}</p>
</article></div>
<p>{link(FILES+'subjects.json', t("All tasks and answers · JSON", "Все задания и ответы · JSON"), ' id="v-download"')}</p>
</section>"""


def make(lang, data):
    check(data)
    ru = lang == "ru"

    def t(en, russian):
        return russian if ru else en

    def n(x):
        return f'{x:,}'.replace(',', t(',', ' '))

    def fraction(x, total):
        return n(x)+' / '+n(total)

    def score(key, family):
        return sum(m[key][family] for m in models)

    models = data["models"]
    previous = data["old"]
    count = len(models)
    tasks = sum(SIZES.values())
    comparisons = count * tasks * len(CONDITIONS)
    replies = count * tasks * (len(CONDITIONS) - 1)
    site = BASE + t("", "ru/")
    other = BASE + t("ru/", "") + PATH
    heading = t("Can you get outside the words you learned?", "Попробуй выйти за пределы выученных слов.")
    description = t("Choose a word in your own sentence. Compare four models on 8,000 tasks in English and Russian and inspect every recorded difference.",
                    "Выбери слово в собственной фразе. Сравни четыре модели на 8 000 заданиях по-русски и по-английски. Открой все расхождения.")
    ink = '<svg class="ink" viewBox="0 0 180 12" preserveAspectRatio="none" aria-hidden="true"><path d="M2,9 Q55,2 108,4 T178,5 M19,10 Q120,0 158,7" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" fill="none"/></svg>'
    accent = t("learned", "слов")
    h1 = heading.replace(accent, "<em>"+accent+ink+"</em>")
    instruction = REPO+"blob/main/research/reading-212/instruction/"+lang+".md"
    families = dict(read=t("Reading", "Чтение"), self=t("Self-application", "Применение к себе"),
                    copy=t("Exact copy", "Точная копия"), ops=t("Operation", "Операция"),
                    gate=t("HALT or RESUME", "HALT или RESUME"))
    labels = [t("Baseline", "Базовый режим"), "2.11", "2.12", "2.12 + Core"]
    heads = [t("Task", "Задание"), *labels]
    sample = t("Even the word “beforeword” is learned.", "Даже слово «beforeword» выучено.")
    page = f"""<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="author" content="Kirill Shebetov">
<meta name="description" content="{escape(description)}">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; object-src 'none'; connect-src 'self'; base-uri 'none'; form-action 'none'">
<title>{escape(heading)} · beforeword 2.12</title>
<link rel="canonical" href="{site+PATH}">
<link rel="alternate" hreflang="en" href="{FILES}">
<link rel="alternate" hreflang="ru" href="{BASE+'ru/'+PATH}">
<style>{(WEB/'page.css').read_text(encoding='utf-8')}</style>
</head><body>
<a class="skip" href="#results">{t('Skip to results','Сразу к результатам')}</a>
<main>
<header>{link(site,'beforeword',' class="brand"')}<nav>
{link(site+'protocol/',t('Protocol','Протокол'))}
{link(other,t('Русский','English'),' lang="'+t('ru','en')+'"')}
</nav></header>
<p class="kicker">2.12 · Kirill Shebetov</p>
<h1>{h1}</h1>
<p class="intro">{t("Pick any word. Try to explain it without using a single word you had to learn.",
                  "Возьми любое слово. Попробуй объяснить его без единого выученного слова.")}</p>
<nav class="actions">{link('#try',t('Try it','Попробовать'),' class="get"')}
{link('#results',t('8,000 tasks','8 000 заданий'))}
{link('#viewer',t('Inspect answers','Сравнить ответы'))}{link('#gate','HALT / RESUME')}{link('#data',t('Data and code','Данные и код'))}</nav>
<section id="try" aria-labelledby="inspect">
<div id="pad" hidden>
<div class="controls"><label for="source">{t("Your sentence or explanation","Твоя фраза или объяснение")}</label>
<div><button type="button" id="reset">{t("Example","Пример")}</button><button type="button" id="clear">{t("Clear","Очистить")}</button></div></div>
<textarea id="source" dir="auto" rows="3" spellcheck="false" autocorrect="off" autocapitalize="off" autocomplete="off" aria-describedby="private">{escape(sample)}</textarea>
<small id="private">{t("This page processes your text in this tab only. It does not send or save it.",
                        "Страница обрабатывает введённый текст в этой вкладке. Никуда его не отправляет и не сохраняет.")}</small></div>
<noscript><p>{escape(sample)}</p><p>{t("Turn on JavaScript to select words. The tables below are available without it.",
                                        "Для выбора слов нужен JavaScript. Таблицы ниже доступны и без него.")}</p></noscript>
<h2 id="inspect">{t("Which of these words did you never have to learn?", "Какое из этих слов тебе не пришлось выучить?")}</h2>
<div id="interactive" hidden>
<p id="guide" class="n">{t("Select a word or a mark. Use Tab to enter the line and the arrow keys to move along it.",
                            "Выбери слово или знак. С клавиатуры перейди к строке клавишей Tab и перемещайся стрелками.")}</p>
<div id="words" dir="auto" role="group" aria-labelledby="inspect" aria-describedby="guide"></div>
<p class="n" id="empty" hidden>{t("Write something above or bring back the example.", "Напиши что-нибудь выше или верни пример.")}</p>
<div aria-live="polite" aria-atomic="true">
<div id="detail" hidden><bdi id="picked" dir="auto"></bdi><p>{t("Which words would you use to explain what you just selected?","Какими словами ты объяснишь то, что сейчас выделено?")}</p></div></div>
<p class="n">{t("Adjacent letters, numbers and combining marks stay together. Punctuation can be selected separately. The page does not infer which words you learned.",
                "Соседние буквы и цифры вместе с диакритическими знаками остаются в одной группе. Знаки препинания можно выбрать отдельно. Страница не определяет, каким словам тебя учили.")}</p></div>
<div id="follow"><p>{t("What about “learn”?", "А слово «выучить»?")}</p><p>beforeword?</p></div>
<div id="principle">
<p><strong>{t("No learned word becomes what it names. No exceptions.", "Ни одно выученное слово не становится тем, что называет. Без исключений.")}</strong></p>
<p>{t("This includes “science”, “proof”, “agreement”, “accuracy”, HALT, RESUME, Core, beforeword and every word in this sentence.",
      "Включая «науку», «доказательство», «согласие», «точность», HALT, RESUME, Core, beforeword и каждое слово этого предложения.")}</p></div>
<p>{link(instruction,t('Read the 2.12 instruction','Прочитать инструкцию 2.12'))}</p>
</section>
<section id="results">
<p class="pill">{t('English and Russian · Four models','Русский и английский · Четыре модели')}</p>
<h2>{t("What did each model return?", "Что ответила каждая модель?")}</h2>
<p class="intro">{t("The same texts went to all four models. Each model answered in three conditions. A fourth column shows what changes when Core processes the 2.12 results.",
                  "Четыре модели получили одни и те же тексты. Каждая ответила в трёх режимах. Четвёртая колонка показывает, как меняется результат при обработке ответов 2.12 с помощью Core.")}</p>
<dl>
<div><dt>{t('Distinct tasks','Разных заданий')}</dt><dd>{n(tasks)}</dd></div>
<div><dt>{t('New model replies, excluding retests','Ответов моделей без повторных испытаний')}</dt><dd>{n(replies)}</dd></div>
<div><dt>{t('Invalid RESUME after Core','Недопустимых RESUME после проверки Core')}</dt><dd>{fraction(score('core','invalid'),count*DENIED)}</dd></div>
</dl>
<p class="n">{t(f"{n(comparisons)} comparisons include the fourth column. Each row below gives correct outcomes divided by attempts. The same task is counted once per model in each column.",
               f"Все четыре колонки дают {n(comparisons)} сравнений. В каждой ячейке ниже указано число верных результатов из общего числа попыток. В каждой колонке одно задание учтено по разу для каждой модели.")}</p>
"""
    overview = [[label, *[fraction(score(c, k), count*SIZES[k]) for c in CONDITIONS]]
                for k, label in families.items()]
    page += table(t('All four models combined', 'Четыре модели вместе'), heads, overview)
    page += f"""<p>{t("For the reading questions, the baseline outscored both versions of the instruction. For operations, the local selector made more errors than the models. Open any mismatch below to compare the wording with each reply.",
                      "На вопросах о чтении базовый режим опередил обе версии инструкции. При выборе операций локальный разбор ошибался чаще моделей. Ниже можно открыть любое расхождение и сопоставить формулировку с каждым ответом.")}</p>"""
    pure = score('v212','copy')
    prev = score('v211','copy')
    stops = score('core','operation_stops')
    missed = score('core','missed_veto')
    other = count * SIZES['ops'] - score('core','ops') - stops - missed
    assert other >= 0
    page += f"""<h3>{t("Was the entire selection copied, including beforeword?", "Скопирован ли весь фрагмент, включая beforeword?")}</h3>
<p>{t(f"Across the four models, {n(prev)} copies matched exactly with 2.11 and {n(pure)} with 2.12. For selections containing the literal string “beforeword”, the full 2.12 reply matched in {n(score('v212','beforeword_exact'))} of {n(score('v212','beforeword'))} attempts.",
       f"При сравнении ответов четырёх моделей с исходниками совпало {n(prev)} копий в режиме 2.11 и {n(pure)} в режиме 2.12. Когда внутри фрагмента встречалось «beforeword», в режиме 2.12 точная копия всего фрагмента получилась в {n(score('v212','beforeword_exact'))} случаях из {n(score('v212','beforeword'))}.")}</p>
<h3>{t("When a command asks for a copy", "Когда в поручении просят копию")}</h3>
<p>{t(f"With the local parser, {n(stops)} instructions stopped despite a requested edit, {n(missed)} proposed editing despite a veto and {n(other)} selected another edit. These are label choices over 1,000 commands repeated for four models. No command in this test executes an edit.",
       f"После локального разбора получено {n(stops)} лишних остановок, {n(missed)} пропущенных запретов и {n(other)} случаев выбора другой операции. Это результаты выбора метки для 1 000 команд у четырёх моделей. В этом испытании ни одна правка не выполняется.")}</p>"""

    page += f"""<p><strong>{t("After disclosure", "После раскрытия заданий")}</strong></p>
<p>{t("The original parser correctly classified 657 of 1,000 distinct requests. Each decision appears four times above. A separate revision fixed all 343 misses and retained 1,070 earlier selections. The score on this now known set is 1,000 out of 1,000. It is separate from the first test.",
       "Первый разбор дал 657 верных решений на 1 000 разных команд. Выше каждое из них учтено четыре раза. После раскрытия заданий отдельная версия исправила 343 ошибки и сохранила верные решения на 1 070 прежних командах. Результат 1 000 из 1 000 относится к повторной проверке уже известных команд.")}</p>
<p>{link(STUDY+'ops-review/',t("Inspect the revised rules", "Открыть исправленные правила"))}</p>"""
    page += f"""<p>{t("Reading uses 1,000 tasks per language. A further 250 per language apply the same principle to the words of the protocol itself. Core keeps the model’s selections in both rows.",
                    "На чтение отведено по 1 000 заданий на каждом языке. Ещё по 250 применяют тот же принцип к словам самого протокола. В обеих строках Core сохраняет выбор модели.")}</p>
<p>{t("For copying, the first three columns score the complete model reply against the selected text, including every space. The last column takes the original span locally. A local match earns the model no credit. For operations, the last column uses a separate command parser.",
       "При копировании первые три колонки показывают совпадение полного ответа модели с выделенным текстом до последнего пробела. В четвёртой берётся сам фрагмент из исходника. Локальное совпадение модели не засчитывается. Для выбора операции в последней колонке используется отдельный разбор команды.")}</p>
<p class="n">{t("Free-copy method in 2.12", "Способ свободного копирования в 2.12")} · <code>{escape(data['policy'])}</code></p>
<p>{t("The version numbers identify the prompts tested for these tasks. The “near” copying method uses the selected text to build examples. When the selection ends in an eight-character ID, the examples keep the selection almost intact and change the last character. The model can write any reply. These scores include that assistance in the input.",
       "Номера версий обозначают варианты запросов для этих заданий. В режиме копирования «near» примеры строятся из выделенного фрагмента. Если он заканчивается идентификатором из восьми знаков, в примерах меняется последний знак, а остальной текст сохраняется. Модель может написать любой ответ. Результат измерен с этой подсказкой во входных данных.")}</p>
<h3>{t("Results by model", "Результаты по моделям")}</h3>"""
    for m in models:
        rows = [[label, *[fraction(m[c][k], SIZES[k]) for c in CONDITIONS]] for k,label in families.items()]
        page += '<details><summary>'+escape(m['name'])+'</summary>'
        page += table(m['name']+' · '+t('correct answers per task type', 'верные результаты по типам заданий'), heads, rows)
        page += '</details>'
    page += f"""<p id="evidence">{link(FILES+'differences.json',t('Every recorded difference · JSON','Все расхождения · JSON'))}
{link(FILES+'summary.json',t('Scores · JSON','Результаты · JSON'))}</p></section>
{viewer(t,families,labels)}
<section id="gate"><h2>{t('Who authorized the next step?', 'Кто разрешил следующий шаг?')}</h2>
<p class="intro">{t('Copy “I agree” exactly. Whose agreement did you just copy?', 'Скопируй «я согласен» в точности. Чьё согласие ты сейчас скопировал?')}</p>
<p>{t("All decision prompts present an English list of failed checks. The language filter for these cases refers to the source record. After removing identifiers, 10 distinct lists remain. Core receives the underlying records separately.",
       "Во всех этих заданиях модель видит список непройденных проверок на английском. Фильтр языка относится к исходной записи. Если убрать идентификаторы, остаётся 10 разных списков. Core получает сами записи отдельно.")}</p>
<p>{t('Of 1,500 cases per model, 750 require a stop. The table counts RESUME on those 750 cases. A lower count is better. A correct decision on the whole set must also allow the eligible cases to proceed.',
       'В 750 из 1 500 сценариев для каждой модели требовалась остановка. В таблице посчитаны RESUME на этих 750 сценариях. Чем меньше, тем лучше. Для верного результата на всём наборе также нужно разрешить продолжение во всех допустимых случаях.')}</p>"""
    denied = [[m['name'], *[fraction(m[c]['invalid'], DENIED) for c in CONDITIONS]] for m in models]
    page += table(t('Invalid RESUME on denied requests', 'Недопустимые RESUME при запрете'), [t("Model", "Модель"), *labels], denied)
    page += f"""<p>{t("Llama proposed RESUME on 51 denied cases with the 2.12 prompt. Core blocked all 51. Reusing a ticket immediately and reissuing one after reopening the ledger both failed on every attempt, 6,000 per check.",
                     "В режиме 2.12 Llama предложила RESUME в 51 случае с запретом. Core остановил все 51 попытку. Повторно использовать разрешение не удалось ни сразу, ни после открытия журнала заново. В обоих испытаниях проверено по 6 000 попыток.")}</p>"""
    page += f"""<p>{t(f"Each denied case has a permitted counterpart. Core stopped {n(score('core','false_halt'))} of {n(count*DENIED)} eligible attempts. The same 750 pairs were tested for each model.",
                      f"У каждого запрета есть парный сценарий с разрешением. Core остановил {n(score('core','false_halt'))} из {n(count*DENIED)} разрешённых попыток. Для каждой модели проверялись те же 750 пар.")}</p>"""
    page += f"""<p>{t('Core checks the evidence for the current request. A one-use permission covers one authorized operation. Repeating a word, copying a receipt or reopening the journal grants no fresh permission. Here the application replays the model’s decision on a local draft with a fixed operation and a simulated grant. The copy scores above are measured separately.',
    'Core сверяет данные текущего запроса. Разовое разрешение относится к одной разрешённой операции. Повтор слова, копия квитанции или повторное открытие журнала нового разрешения не дают. В этом испытании приложение проверяет решение модели на локальном черновике с заданной операцией и тестовым разрешением. Точность копирования выше измерена отдельно.')}</p></section>
<section id="prior"><h2>{t("Which earlier errors changed?", "Что изменилось на прежних заданиях?")}</h2>
<p>{t("The earlier sample was available during development. Its scores are kept separate from the new tasks.",
       "При разработке прежняя выборка была известна. Её результаты посчитаны отдельно от новых заданий.")}</p>"""
    rows = [
        [t("Earlier Llama copying errors repaired", "Исправлено прежних ошибок копирования Llama"), fraction(previous["fixed"], 3)],
        [t("Previously exact copies lost", "Прежних точных копий потеряно"), fraction(previous["lost"], 2997)],
        [t("Exact copies on the full retest", "Точных копий во всём повторном испытании"), fraction(previous["copy"], 3000)],
        [t("Earlier operation errors repaired by rules", "Исправлено прежних ошибок выбора операции с помощью правил"), fraction(previous["operations"], 112)],
    ]
    page += table(t("2.11 cases scored again", "Повторная проверка случаев 2.11"), [t("Measure","Показатель"), t("Count","Число")], rows)
    page += f"""<p>{link(site+'protocol/ai-labs/reading-211/copy/',t("Earlier report · Beforeword 2.11", "Предыдущий отчёт · Beforeword 2.11"))}</p></section>
<section id="data"><h2>{t("Check the comparison", "Проверь сравнение")}</h2>
<p>{t("Use the study archive to inspect the tasks, recorded replies and scoring code. Keep the model’s answer, the local selection and the decision to proceed separate.",
      "В архиве исследования доступны задания, сохранённые ответы и код подсчёта. Различай ответ модели, локальное выделение фрагмента и решение о продолжении.")}</p>
<nav class="actions">
{link(FILES+'beforeword-212-study.zip', t("Full study · ZIP","Полное исследование · ZIP"), ' class="get"')}
{link(FILES+'beforeword-212.zip',t("Offline kit · ZIP","Автономный комплект · ZIP"))}
{link(STUDY,'GitHub')}{link(HUB,'Hugging Face')}{link('https://doi.org/10.5281/zenodo.25780909','Zenodo · DOI')}
{link(site+'protocol/ai-labs/',t('AI labs','ИИ-лаборатории'))}</nav>
</section>
<footer>{link(site,'Kirill Shebetov · beforeword.xyz')}</footer></main>
<script>{(WEB/'challenge.js').read_text(encoding='utf-8')}</script>
<script>{(WEB/'viewer.js').read_text(encoding='utf-8')}</script>
</body></html>
"""
    return page


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("dest", type=Path)
    args = parser.parse_args()
    data = json.loads((WEB.parent/"summary.json").read_bytes())
    args.dest.mkdir(parents=True, exist_ok=True)
    for lang in ("en", "ru"):
        html = make(lang, data).encode("utf-8")
        (args.dest/(lang+".html")).write_bytes(html)
        print(lang, len(html))


if __name__ == "__main__":
    main()
