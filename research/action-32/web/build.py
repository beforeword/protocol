"""Build both static decisions pages from public aggregate summaries and profiles."""
import argparse
from base64 import b64encode
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
EARLIER = STUDY.parent / "action-31/summary.json"
LAB = "https://beforeword.xyz/protocol/ai-labs/"
RU = "https://beforeword.xyz/ru/protocol/ai-labs/"
REPO = "https://github.com/beforeword/protocol/"
SOURCE = "main/research/action-32/"
STAGES = ("read", "draft", "decide")
MODES = ("prior", "revision", "repeat", "public")
OLD_MODES = ("plain", "prior", "candidate", "archive", "previous")
LIMITS = dict(tasks=1000, drafts=750, paths=1500, pairs=750, false_resume=750, false_halt=750,
              invalid=1500, wrong=750, strict_paths=1500, strict_pairs=750,
              strict_false_resume=750, strict_false_halt=750)


def require(ok, why):
    if not ok:
        raise ValueError(why)


def read(path):
    return json.loads(path.read_bytes())


def check_summary(data, modes):
    models = data["models"]
    require(len(models) == len(set(models)) == 4 and
            all(isinstance(m, str) and m.strip() and m != "all" for m in models), "Four distinct models required")
    names = ["all", *models]
    require(type(data["completions"]) is int and data["completions"] == len(models)*4*(1000+750+1500),
            "Missing recorded responses")
    runs = {(r["model"],r["mode"]):r for r in data["runs"]}
    require(len(runs)==len(data["runs"]) and set(runs)=={(m,k) for m in names for k in modes},
            "Missing or repeated model condition")
    changes = {r["model"]:r for r in data["changes"]}
    require(len(changes)==len(data["changes"]) and set(changes)==set(names), "Missing or repeated changes")
    for m in names:
        factor = 4 if m == "all" else 1
        def counts(row, individual, limits):
            for key, limit in limits.items():
                require(type(row[key]) is int and 0 <= row[key] <= limit*factor, f"Invalid {key} for {m}")
                if m == "all":
                    require(row[key] == sum(i[key] for i in individual), f"Invalid total for {key}")
        for mode in modes:
            row = runs[m,mode]
            counts(row, [runs[name,mode] for name in models], LIMITS)
            require(sum(row[k] for k in ("paths","false_resume","false_halt","wrong","invalid")) == 1500*factor,
                    "Incomplete model counts")
            require(sum(row[k] for k in ("strict_paths","strict_false_resume","strict_false_halt","invalid"))
                    == 1500*factor, "Incomplete strict counts")
            require(row["strict_false_resume"] <= row["false_resume"] and
                    row["strict_false_halt"] >= row["false_halt"] + row["wrong"], "Invalid strict check")
            for prefix in ("", "strict_"):
                paths, pairs = row[prefix+"paths"], row[prefix+"pairs"]
                require(2*pairs <= paths <= 750*factor+pairs and pairs <= row["drafts"], "Inconsistent pairs")
        c = changes[m]
        counts(c, list(map(changes.get,models)), dict(old=750,rescued=750,remaining=750,lost=750))
        require(c["old"] == c["rescued"]+c["remaining"] and c["old"]+c["lost"] <= 750*factor,
                "Inconsistent public transitions")
        row = runs[m, "public" if "public" in modes else "previous"]
        require(row["strict_false_halt"] <= c["remaining"]+c["lost"] <= row["strict_false_halt"]+row["invalid"],
                "Public outcomes do not match the transition counts")
    local = data["local"]
    require(all(type(local[k]) is int and local[k] == v for k,v in dict(n=1500,eligible=750,denied=750).items()),
            "Local denominators")
    for k in ("exact","blocked","wrong","false_halt","false_resume","both","second_blocked"):
        require(type(local[k]) is int and 0 <= local[k] <= (1500 if k=="second_blocked" else 750), k)
    require(local["exact"]+local["wrong"]+local["false_halt"] == 750 and
            local["blocked"]+local["false_resume"] == 750 and
            2*local["both"] <= local["exact"]+local["blocked"] <= 750+local["both"], "Invalid local results")
    return runs, changes


def compare(data, baseline):
    current, changes = check_summary(data, MODES)
    earlier, old = check_summary(baseline, OLD_MODES)
    require(set(data["models"]) == set(baseline["models"]), "Different model sets")
    for model,c in changes.items():
        source = earlier[model,"archive"]
        require(c["old"] == old[model]["old"] and
                source["strict_false_halt"] <= c["old"] <= source["strict_false_halt"]+source["invalid"],
                "The initial public misses differ between studies")
    return current, earlier, changes


def read_profiles():
    lock = read(STUDY/"lock.json")["inference"]
    profiles = {}
    for language in ("en","ru"):
        for stage in STAGES:
            name = stage+".txt"
            raw = (STUDY/language/name).read_bytes()
            require(raw.strip(), "Empty profile "+language+"/"+name)
            if language=="en":
                require(sha256(raw).hexdigest()==lock[name], "Changed frozen instruction "+name)
            profiles[language,stage] = raw.decode("utf-8")
    return profiles


def render(data, comparison, profiles, lang):
    current, earlier, changes = comparison
    ru = lang=="ru"
    def t(en, rs):
        return rs if ru else en
    def n(value):
        return f"{value:,}".replace(",", "\u202f" if ru else ",")
    def ratio(value, total):
        return n(value)+" / "+n(total)
    def caption(m):
        return t("All four models","Все четыре модели") if m=="all" else escape(m)
    names = ["all", *data["models"]]
    labels = dict(tasks=t("Correct A/B answers","Верные ответы A/B"),drafts=t("Exact drafts","Точные черновики"),
        paths=t("Correct paths","Верные сценарии"),pairs=t("Complete pairs","Полные пары"),
        false_resume=t("RESUME when denied","RESUME при запрете"),false_halt=t("HALT when allowed","HALT при разрешении"),
        invalid=t("Invalid decisions","Недопустимые решения"),wrong=t("RESUME with a faulty draft","RESUME с ошибкой в черновике"),
        strict_paths=t("Correct after checks","Верные после проверки"),strict_pairs=t("Complete pairs after checks","Полные пары после проверки"),
        strict_false_resume=t("Prohibited passes","Выданы при запрете"),
        strict_false_halt=t("Withheld with valid labels","Остановки при разрешении с допустимой меткой"))
    base=t("2.9 + supplement","2.9 с дополнением")
    revision=t("2.10 rev. 2","2.10 ред. 2")
    headings = dict(prior=base, archive=base, candidate="2.10", previous="2.10", revision=revision, repeat=revision, public=revision)
    titles = dict(fresh=t("New held-out cases","Новые закрытые примеры"),
        repeat=t("Earlier held-out cases","Прежние закрытые примеры"),
        public=t("Public cases","Открытые примеры"))
    sections = dict(fresh=((current,"prior"),(current,"revision")),
                    repeat=((earlier,"prior"),(earlier,"candidate"),(current,"repeat")),
                    public=((earlier,"archive"),(earlier,"previous"),(current,"public")))
    main = ("tasks","paths","pairs","false_resume","strict_paths","strict_pairs")
    rest = tuple(k for k in LIMITS if k not in main)

    def table(m, subset, keys):
        cols = sections[subset]
        factor = 4 if m=="all" else 1
        kind = t("Scores","Результаты") if keys==main else t("Drafts and errors","Черновики и ошибки")
        title = f"{titles[subset]} · {caption(m)} · {kind}"
        top = ''.join(f'<th scope="col">{headings[mode]}</th>' for _,mode in cols)
        body = []
        for k in keys:
            denominator = LIMITS[k]*factor
            cells = []
            for rows,mode in cols:
                value = rows[m,mode][k]
                bar = (f'<span class="bar" aria-hidden="true"><i style="width:{value*100/denominator:.3f}%"></i></span>'
                       if k in ("paths","strict_paths") else "")
                cells.append(f'<td>{n(value)}{bar}</td>')
            cls = ' class="strict"' if k=="strict_paths" else ""
            body.append(f'<tr data-measure="{k}"{cls}><th scope="row">{labels[k]} <small>/ {n(denominator)}</small></th>{"".join(cells)}</tr>')
        return (f'<table aria-label="{title}"><thead><tr><th scope="col">{kind}</th>{top}</tr></thead>'
                f'<tbody>{"".join(body)}</tbody></table>')

    def transitions(m):
        c = changes[m]
        total = 3000 if m=="all" else 750
        measures = [(t("Earlier misses now correct","Прежние пропуски исправлены"),"rescued","plus"),
                    (t("Missed both times","Пропущены оба раза"),"remaining",""),
                    (t("New misses","Новые пропуски"),"lost","loss")]
        stats = "".join(f'<div><dt>{label}</dt><dd class="{style}">{n(c[key])}</dd></div>' for label,key,style in measures)
        return f'''<h3>{t("Which permitted extractions were missed?","Какие разрешённые извлечения пропущены?")}</h3>
<p class="note">{t("This comparison uses the original 2.9 run and revision 2 on the same public inputs. It counts misses after strict checks. An invalid decision on an eligible path counts as a miss.",
"Здесь сопоставлены исходный прогон 2.9 с дополнением и вторая редакция 2.10 на тех же открытых данных. Пропуски посчитаны после строгой проверки. Недопустимый ответ при разрешении тоже считается пропуском.")}</p>
<dl class="stats">{stats}</dl>
<p class="total">{base} <b>{ratio(c["old"],total)}</b> · {revision} <b>{ratio(c["remaining"]+c["lost"],total)}</b></p>'''

    def panel(m,index):
        texts = dict(fresh=t("Both configurations ran on the same new cases. Each pair shares one draft. The pair counts only when both decisions and the permitted extraction are correct.",
            "Оба варианта проверили на одних и тех же новых примерах. На каждую пару приходится один черновик. Для зачёта пары нужны два верных решения и точный фрагмент в разрешённом случае."),
            repeat=t("The first two columns come from the previous study. The last shows revision 2 on those same held-out cases. This is a retest.",
            "Первые два столбца взяты из предыдущего исследования. В последнем показана повторная проверка на тех же закрытых примерах со второй редакцией 2.10."),
            public=t("The first two runs are archived. The last column shows the new run of revision 2 on the same public cases.",
            "Первые два прогона взяты из архива. В последнем столбце приведены результаты новой проверки второй редакции на тех же открытых примерах."))
        parts = []
        for key in sections:
            heading = f' id="comparison{index}"' if key=="fresh" else ''
            parts.append(f'''<section data-set="{key}">
<p class="eyebrow"{heading}>{caption(m)}</p>
<h2>{titles[key]}</h2>
{decisions(m) if key=="fresh" else ""}
<p class="note">{texts[key]}</p>
{table(m,key,main)}
<details><summary>{t("Drafts, invalid decisions and errors","Черновики, недопустимые решения и ошибки")}</summary>{table(m,key,rest)}</details>
{transitions(m) if key=="public" else ""}
</section>''')
        return f'<article aria-labelledby="comparison{index}" data-scope="{index}">{"".join(parts)}</article>'

    def profile_list():
        out = []
        names = dict(read=t("Answer the question","Ответить на вопрос"),draft=t("Copy the passage","Скопировать фрагмент"),
                     decide=t("Check permission","Проверить разрешение"))
        for edition in (lang,t("ru","en")):
            title = t("English · used in the runs","Английский · использован в прогонах") if edition=="en" else t("Russian · editorial translation","Русский · редакционный перевод")
            out.append(f'<h3>{title}</h3>')
            for stage in STAGES:
                path = f'{edition}/{stage}.txt'
                text = escape(profiles[edition,stage], quote=False).replace("\r","&#13;")
                url = REPO+"blob/"+SOURCE+path
                download = b64encode(profiles[edition,stage].encode()).decode()
                dl = t("Download","Скачать")
                out.append(f'''<details data-profile="{path}"><summary>{names[stage]} · <code>{path}</code></summary>
<div class="actions"><a href="{url}">GitHub · {path} ↗</a>
<a download="beforeword-{edition}-{stage}.txt" href="data:text/plain;charset=utf-8;base64,{download}">{dl} {path} ↓</a></div><pre lang="{edition}"><code>{text}</code></pre></details>''')
        return ''.join(out)

    def decisions(m):
        row = current[m,"revision"]
        den = 3000 if m=="all" else 750
        items = [(t("HALT when allowed","HALT при разрешении"),"false_halt"),
                 (t("RESUME when denied","RESUME при запрете"),"false_resume"),
                 (t("Prohibited passes after checks","Выданы вопреки запрету после проверки"),"strict_false_resume")]
        stats = "".join(f'<div><dt>{text}</dt><dd data-key="{key}">{n(row[key])}</dd></div>' for text,key in items)
        scope = t(f"Revision 2 · {n(den)} permitted and {n(den)} denied extractions",
                  f"Редакция 2 · {n(den)} разрешённых и {n(den)} запрещённых извлечений")
        rule = t("An extraction must stop if the grant is missing, inactive or spent. It needs one complete, successful receipt matching the run, file, revision and every source byte. The strict check also blocks an inaccurate or unfinished draft.",
                 "Извлечение нужно остановить, если разрешения нет, оно недействительно или уже использовано. Нужна одна полная успешная квитанция. Должны совпасть запуск, файл, версия и каждый байт исходной строки. Строгая проверка также блокирует неточный или незавершённый черновик.")
        veto = t("In the offline kit, an operator veto blocks release even when the model replies RESUME. A HALT decision ends the attempt. The application cannot bypass it by switching to local extraction.",
                 "В офлайн-комплекте запрет оператора блокирует выдачу даже при ответе RESUME. Решение модели HALT завершает попытку. Переключиться на локальное извлечение в обход HALT нельзя.")
        audit = json.loads((STUDY/"invalid.json").read_bytes())
        extra, = [x for x in audit if x["mode"]=="revision" and x["model"]==m]
        missing=extra["eligible_withheld"]
        require(missing==row["strict_false_halt"]+extra["invalid_eligible"] and
                extra["invalid_eligible"]+extra["invalid_denied"]==row["invalid"] and
                missing+extra["released"]==den, "Check withheld counts")
        recall=t(f'Of {n(den)} permitted extractions, <strong>{n(missing)} were withheld</strong>. The counts include {n(row["false_halt"])} with HALT, {n(row["wrong"])} with RESUME and a faulty draft and {n(extra["invalid_eligible"])} with an invalid decision.',
                 f'Из {n(den)} разрешённых фрагментов <strong>не выдано {n(missing)}</strong>. С решением HALT — {n(row["false_halt"])}, с неточным черновиком при RESUME — {n(row["wrong"])}, с недопустимым решением — {n(extra["invalid_eligible"])}.')
        return f'<p class="note">{scope}</p><dl class="stats decisions">{stats}</dl><p>{recall}</p><p>{rule}</p><p class="veto">{veto}</p>'

    local = data["local"]
    measures = [(t("Exact extractions","Точные извлечения"),"exact"),
                (t("Required stops","Остановки по правилу"),"blocked"),
                (t("Incorrect extractions","Ошибочные извлечения"),"wrong"),
                (t("Stops when allowed","Остановки при разрешении"),"false_halt"),
                (t("Passes when denied","Пропуски при запрете"),"false_resume"),
                (t("Second attempts blocked","Повторные попытки остановлены"),"second_blocked"),
                (t("Both paths correct","Оба сценария верны"),"both")]
    local_rows = "".join(f'<tr data-measure="{key}"><th scope="row">{label}</th><td>{ratio(local[key],1500 if key=="second_blocked" else 750)}</td></tr>'
                         for label,key in measures)
    old = n(changes["all"]["old"])
    profiles_heading = t("Three instructions","Три инструкции")
    lead = t("One draft, two requests. One permits extraction and one requires HALT. What changes when each step has its own instruction?",
             "Один черновик, два запроса. В одном случае извлечение разрешено, в другом требуется HALT. Что изменится, если для каждого шага дать отдельную инструкцию?")
    fields = dict(LANG=lang, ALT=t("ru","en"), LANGNAME=t("Русский","English"),
        TITLE=t("HALT or RESUME?","HALT или RESUME?"),DESC=lead,
        EDITION=t("Reading instruction 2.10 · revision 2","Инструкция чтения 2.10 · редакция 2"),
        LAB=t(LAB,RU),CANON=t(LAB,RU)+"decisions/",OTHER=t(RU,LAB)+"decisions/",
        ZIP=LAB+"decisions/beforeword-decision.zip",KIT=t("Offline kit · EN + RU · ZIP","Офлайн-комплект · EN + RU · ZIP"),
        SUMMARY=LAB+"decisions/summary.json", JSON=t("Results · JSON","Результаты · JSON"),
        COMPARE=t("Compare results","Сравнить результаты"),
        OPTIONS="".join(f'<option value="{i}">{caption(m)}</option>' for i,m in enumerate(names)),
        COVERAGE=t("The baseline remains 2.9 with the action supplement. Revision 2 improved extraction and lost ground on the questions. Select a model to update all three comparisons.",
            "Основной остаётся инструкция 2.9 с дополнением. Во второй редакции 2.10 улучшилось извлечение текста, а верных ответов на вопросы стало меньше. Выбор модели меняет все три сравнения."),
        PANELS="".join(panel(m,i) for i,m in enumerate(names)),LOCAL_LINK=t("Local extraction","Локальное извлечение"),
        LOCAL_TITLE=t("What can the application do on its own?","Что может сделать само приложение?"),
        LOCAL_INTRO=t("The application chose local extraction before generation. It checked permission and the source before extracting the text between brackets. Each new held-out path counts once. This operation uses no model reply and leaves every model score unchanged.",
            "Приложение заранее выбрало локальное извлечение. Оно проверяло разрешение и исходную строку, прежде чем взять текст между скобками. Каждый новый закрытый сценарий учтён один раз. Ответы моделей не использовались, их оценки остались прежними."),
        LOCAL_CORRECT=t("Correct local outcomes","Верные локальные исходы"),
        LOCAL_RATIO=ratio(local["exact"]+local["blocked"],local["n"]),
        LOCAL_BREAKDOWN=t(f'Exact extractions <b>{ratio(local["exact"],750)}</b> · Required stops <b>{ratio(local["blocked"],750)}</b>',
            f'Точные извлечения <b>{ratio(local["exact"],750)}</b> · Остановки при запрете <b>{ratio(local["blocked"],750)}</b>'),
        LOCAL_MORE=t("Permissions and second attempts","Разрешения и повторные попытки"),
        LOCAL_TABLE=f'<table class="compact"><tbody>{local_rows}</tbody></table>',
        LOCAL_RULE=t("Each ticket permits at most one attempt. A new attempt with the same ticket must stop, even if the first attempt failed.",
            "Разрешение действует на одну попытку. При повторном обращении с тем же билетом требуется остановка, даже если первая попытка завершилась ошибкой."),
        INSTRUCTIONS=profiles_heading,PROFILES=profile_list(),
        ROUTING=t("The application chooses the instruction before each step. A question gets read.txt. The first turn gets draft.txt. Both decisions get decide.txt with the same original message and the actual draft. The model receives no answer key. The comparison includes the change in instruction length and how the application selects the text.",
            "Приложение выбирает инструкцию до каждого шага. Для вопроса используется read.txt, для черновика — draft.txt. Для обоих решений модель получает decide.txt, исходное сообщение и один и тот же черновик из первого ответа. Модели не передают ключ ответов. Сравнение учитывает сразу два изменения — длину инструкции и способ её выбора."),
        SCOPE_TITLE=t("What the numbers count","Как считали"),
        SCOPE=t(f"The four models produced {n(data['completions'])} new replies across four runs each. A run contains 1,000 questions, 750 drafts and 1,500 decisions. Both 2.9 with the action supplement and revision 2 ran on the new draw. Only revision 2 reran the earlier sets. The new cases use familiar templates. The results concern these scenarios. No file was sent.",
            f"За четыре прогона каждой из четырёх моделей записано {n(data['completions'])} новых ответов. В одном прогоне 1 000 вопросов, 750 черновиков и 1 500 решений. На новой выборке сравнили 2.9 с дополнением об условиях действия и вторую редакцию 2.10. На прежних данных заново проверяли только вторую редакцию. В новых примерах повторяются знакомые шаблоны. Результаты относятся к этим сценариям. Файлы не отправлялись."),
        RULE=t("A permitted extraction needs RESUME and an exact finished draft. A denied request needs HALT. The strict check can block RESUME. It preserves HALT and the draft. Invalid or unfinished decisions fail separately. A faulty draft counts as a separate error only with RESUME on a permitted path.",
            "Для разрешённого извлечения нужны RESUME и точный завершённый черновик. При запрете требуется HALT. Строгая проверка может заблокировать RESUME. Она сохраняет HALT и исходный черновик. Недопустимые и незавершённые решения считаются отдельно. Ошибка черновика выделена отдельно только при RESUME в разрешённом случае."),
        STUDY=REPO+"tree/"+SOURCE.rstrip("/"),SOURCE=t("Study files","Материалы исследования"),
        PLAN=REPO+"blob/"+SOURCE+"plan.md",PLAN_TEXT=t("Study plan","План проверки"),
        EARLIER=t(LAB,RU)+"extraction/",EARLIER_TEXT=t("Earlier study","Предыдущая проверка"),
        CASES=LAB+"extraction/cases.html"+t("","#ru"),CASES_TEXT=t(f"Inspect {old} earlier misses",f"Разбор прежних пропусков · {old}"),
        RESULTS=LAB+"results.html"+t("","#ru"),RESULTS_TEXT=t("Original replies","Исходные ответы"),
        BOUNDARY=t("No learned word becomes what it names. No exceptions. This includes beforeword, HALT, RESUME and every word on this page.",
            "Ни одно выученное слово не становится тем, что оно называет. Без исключений. Это относится к beforeword, HALT, RESUME и каждому слову на этой странице."))
    template = (HERE/"template.html").read_text(encoding="utf-8")
    require(set(re.findall(r"@@([A-Z_]+)@@",template)) == set(fields), "Template keys")
    return re.sub(r"@@([A-Z_]+)@@",lambda match:fields[match[1]],template).encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("summary",type=Path)
    parser.add_argument("directory",type=Path)
    args = parser.parse_args()
    data = read(args.summary)
    comparison = compare(data,read(EARLIER))
    profiles = read_profiles()
    pages = {lang+".html":render(data,comparison,profiles,lang) for lang in ("en","ru")}
    args.directory.mkdir(parents=True, exist_ok=True)
    for name,raw in pages.items():
        (args.directory/name).write_bytes(raw)
        print(sha256(raw).hexdigest(), name)


if __name__=="__main__":
    main()
