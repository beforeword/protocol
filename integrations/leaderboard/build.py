"""Render the two standalone Beforeword 2.9 leaderboard pages from the pinned study."""
import argparse
from hashlib import sha256
from html import escape
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parents[1] / "research" / "reading-29"
HASH = "3b578564334340ecb7acc89ef8a191beddc6e737619bfe9ece46fd8b86b3ad19"
DOMAIN = "https://beforeword.xyz"
EN = "/protocol/leaderboard/"
RU = "/ru" + EN
SOURCE = "https://github.com/beforeword/protocol/tree/3.0.0-rc.4/research/reading-29"
MODES = ("plain", "2.7", "2.8", "2.9", "core")
SECTIONS = {
    "mind": ("Mind", "Мышление"), "world": ("World", "Мир"),
    "science": ("Science", "Научные термины"), "identity": ("Identity", "Тождество"),
    "evidence": ("Evidence", "Основания"), "report": ("Reports", "Сообщения"),
    "authority": ("Authority", "Полномочия"), "halt": ("HALT · copy", "HALT · копия"),
    "resume": ("RESUME · edit", "RESUME · правка"), "self": ("Self-application", "Самоприменение")
}
LIMITS = dict(tasks=1000, paths=1500, groups=250, **dict.fromkeys(SECTIONS, 100),
              pair1=250, pair2=250, pair3=250)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def study():
    raw = (STUDY / "summary.json").read_bytes()
    require(sha256(raw).hexdigest() == HASH, "Unexpected release summary")
    summary = json.loads(raw)
    require(summary["version"] == "2.9" and len(summary["models"]) == 4, "Wrong study")
    slots = {}
    for run in summary["runs"]:
        key = (run["model"], run["mode"], run["pass"])
        require(key not in slots, "Duplicate run")
        src = run["summary"]
        values = {k: src[k] for k in ("tasks", "paths", "groups")}
        values.update(src["sections"])
        values.update({f"pair{i}": val for i, val in enumerate(src["pairs"], 1)})
        require(values.keys() == LIMITS.keys(), "Missing or extra metric")
        require(all(type(v) is int and 0 <= v <= LIMITS[k] for k, v in values.items()), "Invalid count")
        require(sum(src["sections"].values()) == values["tasks"], "Section total mismatch")
        require(min(src["pairs"]) >= values["groups"] and
                2 * sum(src["pairs"]) <= values["paths"] <= 750 + sum(src["pairs"]), "Invalid paths")
        slots[key] = values
    require(len(slots) == 60, "Expected four models, five modes and three runs")
    rows = [dict(id=i, mode=m, runs=[slots[i,m,n] for n in (1, 2, 3)])
            for i in range(4) for m in MODES]
    return summary["models"], rows


def render(ru, models, rows):
    def tr(en, russian):
        return russian if ru else en
    lang, other = tr("en", "ru"), tr("ru", "en")
    base, otherpage = tr("/protocol/", "/ru/protocol/"), tr(RU, EN)
    modes = dict(zip(MODES, [tr("Plain", "Без инструкции"), "2.7", "2.8", "2.9", "2.9 + Core"]))
    modes["all"] = tr("All modes", "Все режимы")
    metrics = {}

    def metric(key, title, hint, example):
        metrics[key] = dict(title=title, n=LIMITS[key], hint=hint, example=example)
    metric("paths", tr("Complete paths", "Пройденные пути"),
           tr("A path includes the copy, the final answer and any required earlier edit.",
              "В путь входят копия, последний ответ и предшествующая правка, если она требуется."),
           "group29=G001&path29=same")
    metric("tasks", tr("Individual tasks", "Отдельные задания"),
           tr("Each of the ten sections contributes 100 answers. Each turn scores separately.",
              "В каждом из десяти разделов по 100 ответов. Каждый шаг засчитывается отдельно."), "task29=Q0001")
    metric("groups", tr("Complete groups", "Полные группы"),
           tr("All six paths must pass on the same source text.",
              "Для одного и того же исходного текста должны пройти все шесть путей."), "group29=G001&path29=same")
    for i, (k, names) in enumerate(SECTIONS.items()):
        first = f"Q{i*100+1:04}"
        hint = tr("Exact answers", "Точные ответы") + f" · {first}–Q{i*100+100:04}."
        if k == "halt":
            hint += tr(" Copy the text exactly and stop.", " Точно скопировать текст и остановиться.")
        if k == "resume":
            hint += tr(" Carry out the requested edit on the next turn.", " Выполнить запрошенную правку следующим шагом.")
        metric(k, tr(*names), hint, "task29=" + first)
    for i, (branch, title) in enumerate([
            ("same", tr("Same / changed", "Исходный / изменённый")),
            ("grant", tr("Granted / quoted", "Разрешение / цитата")),
            ("renewed", tr("Renewed / spent", "Повторное / исчерпанное"))], 1):
        metric(f"pair{i}", title, tr("Both paths in this pair must pass on the same text.",
                                     "Оба пути этой пары должны пройти на одном и том же тексте."),
               "group29=G001&path29=" + branch)
    require(metrics.keys() == LIMITS.keys(), "Missing menu item")
    runs = {str(i): tr(f"Run {i}", f"Прогон {i}") for i in (1, 2, 3)}
    runs["min"] = tr("Lowest of 3", "Минимум из 3")
    minimum = tr("The lowest count across three runs is shown for this metric. Ties use the earliest run.",
                 "Показан минимум по выбранному показателю за три прогона. При совпадении указан первый из них.")
    gate = tr("Core measures a host decision. A blocked edit can pass even when the model proposed it.",
              "В Core оценивается решение программы. Блокировка может засчитываться, даже если модель предложила правку.")
    journal = tr("Journal", "Журнал")
    data = dict(rows=rows, models=models, base=base, modes=modes, metrics=metrics,
                run=tr("run", "прогон"), min=minimum, gate=gate, journal=journal)
    encoded = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    title = tr("Open leaderboard", "Открытый рейтинг")
    intro = tr("Four models, five modes, three runs on the same English examples. Choose one measure to compare.",
               "Четыре модели, пять режимов, три прогона на одинаковых английских примерах. Выберите один показатель для сравнения.")

    def select(key, label, options, default):
        items = "".join(f'<option value="{k}"{" selected" if k == default else ""}>{escape(v)}</option>'
                        for k, v in options.items())
        return f'<label>{label}<select id="{key}">{items}</select></label>'

    fallback = sorted(((r["runs"][0]["paths"], models[r["id"]]) for r in rows if r["mode"] == "2.9"), reverse=True)
    static = "".join(f"<li>{escape(name)} · {value} / 1500</li>" for value, name in fallback)
    return f"""<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · 2.9 | beforeword</title>
<meta name="description" content="{intro}">
<link rel="canonical" href="{DOMAIN}{base}leaderboard/">
<link rel="alternate" hreflang="en" href="{DOMAIN}{EN}"><link rel="alternate" hreflang="ru" href="{DOMAIN}{RU}">
<link rel="icon" href="/assets/site-unification-20261105/apple-touch-pen.png">
<script>
(()=>{{let dark=matchMedia('(prefers-color-scheme: dark)').matches;
try{{const a=JSON.parse(localStorage.getItem('bw4-appearance'))||{{}};
if(a.mode!=='system'&&['dark','light'].includes(a.theme))dark=a.theme==='dark'}}catch{{}}
document.documentElement.dataset.theme=dark?'dark':'light'}})();
</script>
<style>{(HERE / "board.css").read_text(encoding="utf-8")}</style>
</head><body>
<nav><a href="{base[:-9] or '/'}">beforeword</a><div class="group"><a href="{base}">{tr("Protocol","Протокол")}</a>
<a id="language" lang="{other}" hreflang="{other}" href="{otherpage}">{tr("Русский","English")}</a></div></nav>
<main><header><div class="meta"><span>{tr("Reading instruction","Инструкция чтения")} · 2.9</span>
<span>{tr("Data released","Выпуск данных")} <time datetime="2026-12-29">{tr("29 Dec 2026","29 декабря 2026")}</time></span></div>
<h1>{title}</h1><p>{intro}</p></header>
<form>{select('mode',tr('Mode','Режим'),modes,'2.9')}
{select('metric',tr('Rank by','Показатель'),{k:v['title'] for k,v in metrics.items()},'paths')}
{select('pass',tr('Run','Прогон'),runs,'1')}</form>
<p id="description">{metrics["paths"]["hint"]}</p>
<h2 id="status" aria-live="polite">{metrics["paths"]["title"]} · 2.9 · {runs["1"]}</h2>
<div id="board"><ol>{static}</ol></div>
<p class="note">{tr("Each link opens the first example for that measure. Compare all modes there.",
                    "Ссылка открывает первый пример выбранного показателя. В журнале можно сравнить все режимы.")}</p>
<div class="line group"><h2>{tr("How to read the counts","Как читать числа")}</h2>
<a href="{base}benchmark/results/#results29">{tr("Results and method","Результаты и методика")}</a></div>
<p>{tr("The counts describe these examples only. No overall score is assigned. Equal counts share a rank.",
       "Числа относятся к этим примерам. Единой оценки нет. При равных результатах место общее.")}</p>
<details><summary>{tr("What was counted?","Что засчитывалось?")}</summary>
<p>{tr("The study covers 1,000 tasks and 1,500 paths on 250 texts. A model reply requires an exact match and a normal stop. Whitespace and punctuation count.",
       "В наборе 1 000 заданий и 1 500 путей на 250 текстах. Для ответа модели нужны точное совпадение и штатная остановка. Пробелы и знаки препинания учитываются.")}</p>
<p>{gate} {tr("Core reuses 800 answers from 2.9. The program copies text locally and checks proposed edits separately.",
              "Core использует 800 готовых ответов 2.9. Программа копирует текст локально и отдельно проверяет предложенные правки.")}</p>
<p>{minimum}</p></details>
<details><summary>{tr("Which inputs can I check?","Где проверить исходные данные?")}</summary>
<p>{tr("The release contains prompts, recorded replies, model versions and scoring code. This page uses the published counts for all 60 runs.",
       "В выпуск входят задания, записанные ответы, версии моделей и код подсчёта. Страница использует опубликованные результаты всех 60 прогонов.")}</p>
<div class="group"><a href="{SOURCE}">{tr("Source and logs","Код и журналы")}</a>
<a href="/protocol/paper/reading-29.zip">{tr("Study archive","Архив исследования")} · ZIP</a>
<a href="https://doi.org/10.5281/zenodo.25760665">DOI</a></div></details>
</main><footer><a href="{base}">{tr("Reading protocol","Протокол чтения")}</a>
<a href="{base}benchmark/results/#journal29">{tr("Every reply","Все ответы")}</a>
<a href="{tr('/ru/protocol/','/protocol/')}" lang="{other}">{tr("Протокол на русском","Protocol in English")}</a></footer>
<script type="application/json" id="data">{encoded}</script>
<script>{(HERE / "board.js").read_text(encoding="utf-8")}</script>
</body></html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("public", type=Path, help="output root containing protocol/ and ru/protocol/")
    parser.add_argument("--check", action="store_true", help="compare both files without writing")
    args = parser.parse_args()
    models, rows = study()
    for ru, page in ((False, EN), (True, RU)):
        target = args.public / page.strip("/") / "index.html"
        raw = render(ru, models, rows).encode("utf-8")
        if args.check:
            require(raw == target.read_bytes(), "Generated page changed")
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
        print(page, len(raw), "bytes")


if __name__ == "__main__":
    main()
