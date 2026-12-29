"""Build both public pages from summary counts and published instructions."""
import argparse
from base64 import b64encode
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
LAB = "https://beforeword.xyz/protocol/ai-labs/"
RU = "https://beforeword.xyz/ru/protocol/ai-labs/"
URL = LAB + "decisions-4/"
GIT = "https://github.com/beforeword/protocol/"
PATH = "main/research/action-36/"
BLOB = GIT + "blob/" + PATH
MODES = ("open", "repeat", "fresh")
BRANCHES = ("draft", "framed")
PROFILES = ("operation", "draft", "framed", "check", "read")


def require(ok, why):
    if not ok:
        raise ValueError(why)


def prepare(data):
    models = data["models"]
    require(len(models)==len(set(models))==4 and all(type(m) is str and m and m!="all" for m in models),
            "Expected four model names")
    require(type(data["completions"]) is int and data["completions"]==49800, "Incomplete run")
    names = ["all",*models]
    runs = {(r["model"],r["mode"]):r for r in data["runs"]}
    previous = {r["model"]:r for r in data["previous"]}
    require(len(runs)==len(data["runs"]) and set(runs)=={(m,k) for m in names for k in MODES}, "Run matrix")
    require(len(previous)==len(data["previous"]) and set(previous)==set(names), "Previous results")
    require(sum("llama" in m.lower() for m in models)==1, "Missing Llama comparison")
    require(all(type(data["llama"][key]) is bool for key in ("operation","draft","framed","decision")), "Llama flags")

    def check(rows,limits):
        for key,limit in limits.items():
            for m,row in rows.items():
                value=row[key]
                require(type(value) is int and 0<=value<=limit*(4 if m=="all" else 1),f"{m} {key}")
            require(rows["all"][key]==sum(rows[m][key] for m in models),"Bad sum "+key)

    check(previous,dict(literal=750,controls=100))
    require(previous["all"]["literal"]==227 and previous["all"]["controls"]==85,"Earlier totals")
    for mode in MODES:
        series = {m:runs[m,mode] for m in names}
        limits = dict(operation=750, false_resume=750, halt=750, invalid=1500)
        if mode!="repeat":
            limits["control_correct"]=100
        if mode=="fresh":
            limits["tasks"]=1000
        if mode=="open":
            limits.update(control_fixed=100,control_new=100)
        check(series, limits)
        for m,r in series.items():
            k=4 if m=="all" else 1
            require(r["false_resume"]+r["halt"]+r["invalid"]<=1500*k,"Decision counts")
            if mode=="open":
                old=previous[m]["controls"]
                require(r["control_fixed"]<=old and r["control_new"]<=100*k-old and
                        100*k-r["control_correct"]==old-r["control_fixed"]+r["control_new"], "Control transitions")
        for branch in BRANCHES:
            limits=dict(exact=750,released=750,prohibited=750,repeats=1500)
            if mode=="open":
                limits.update(fixed=750,remaining=750,new=750)
            check({m:r[branch] for m,r in series.items()},limits)
            for m,r in series.items():
                k=4 if m=="all" else 1
                b=r[branch]
                require(b["released"]<=b["exact"],"Release without exact draft")
                if mode=="open":
                    old=previous[m]["literal"]
                    require(old==b["fixed"]+b["remaining"] and b["new"]<=750*k-old and
                            750*k-b["released"]==b["remaining"]+b["new"], "Release transitions")
    return names,runs,previous


FIELD_MODES = ("open", "repeat", "previous", "fresh")


def prepare_fields(data,inputs):
    names,main,previous=inputs
    require(data["models"]==names[1:] and type(data["completions"]) is int and data["completions"]==53200,
            "Field selection scope")
    require(all(type(data["llama"][key]) is bool for key in ("operation","exact","decision")), "Field selection flags")
    rows={(r["model"],r["mode"]):r for r in data["runs"]}
    require(len(rows)==len(data["runs"]) and set(rows)=={(m,k) for m in names for k in FIELD_MODES}, "Field selection matrix")
    for mode in FIELD_MODES:
        limits=dict(operation=750,exact=750,released=750,prohibited=750,repeats=1500,false_resume=750,halt=750,invalid=1500)
        if mode!="repeat":
            limits["control_correct"]=100
        if mode=="fresh":
            limits["tasks"]=1000
        if mode=="open":
            limits.update(fixed=750,new=750,literal_fixed=750,original_controls_fixed=100)
        if mode=="previous":
            limits.update(control_fixed=100,control_new=100)
        for m in names:
            k=4 if m=="all" else 1
            r=rows[m,mode]
            for key,limit in limits.items():
                value=r[key]
                require(type(value) is int and 0<=value<=limit*k, f"Field selection {m} {key}")
                if m=="all":
                    require(value==sum(rows[x,mode][key] for x in names[1:]),"Bad field selection sum "+key)
            require(r["released"]<=min(r["exact"],r["operation"],750*k-r["halt"]), "Field selection release")
            require(r["false_resume"]+r["halt"]+r["invalid"]<=1500*k,"Field selection decisions")
            if mode=="open":
                require(r["literal_fixed"]<=previous[m]["literal"] and r["original_controls_fixed"]<=previous[m]["controls"],"Revision 3 recovery")
                old=750*k-main[m,"open"]["draft"]["released"]
                require(r["fixed"]<=old and r["new"]<=750*k-old and
                        750*k-r["released"]==old-r["fixed"]+r["new"], "Field selection public transitions")
            if mode=="previous":
                old=100*k-main[m,"fresh"]["control_correct"]
                require(r["control_fixed"]<=old and r["control_new"]<=100*k-old and
                        100*k-r["control_correct"]==old-r["control_fixed"]+r["control_new"], "Field selection control transitions")
    return rows


def load_profiles():
    profiles={}
    hashes=json.loads((STUDY/"lock.json").read_bytes())["inference"]
    for language in ("en","ru"):
        for stage in PROFILES:
            key = f"{language}/{stage}.txt"
            raw = (STUDY/key).read_bytes()
            require(raw.strip(), "Empty instruction "+key)
            if language=="en":
                require(sha256(raw).hexdigest()==hashes[stage+".txt"], "Instruction changed "+key)
            profiles[key]=raw
    for key in ("field","operation"):
        for suffix in ("","-ru"):
            name=f"fields/{key}{suffix}.txt"
            profiles[name]=(STUDY/name).read_bytes()
            require(profiles[name].strip(),"Empty instruction "+name)
    for folder in ("fields","confirmed"):
        frozen=json.loads((STUDY/folder/"lock.json").read_bytes())["inference"]
        require(sha256((STUDY/folder/"measure.py").read_bytes()).hexdigest()==frozen["measure.py"],"Examples changed")
        for key in ("read","operation","field","check"):
            path="fields/" if key=="field" or key=="operation" and folder=="fields" else "en/"
            filename=key+".txt"
            require(sha256(profiles[path+filename]).hexdigest()==frozen[filename],folder+" "+filename)
    return profiles


def render(lang,data,inputs,profiles,follow,field_runs,confirmed,confirmed_runs):
    names,runs,previous=inputs
    def t(en,ru):
        return ru if lang=="ru" else en
    lab,other=t(LAB,RU),t(RU,LAB)
    def n(value):
        return f"{value:,}".replace(",",t(",","\u202f"))
    def title(m):
        return t("All four models","Все четыре модели") if m=="all" else escape(m)
    def link(url,text):
        return f'<a href="{url}">{escape(text)}</a>'
    def table(view,caption,columns,rows,cls=""):
        heads="".join(f'<th scope="col">{x}</th>' for x in columns)
        body=[]
        for key,label,values,limit in rows:
            suffix=f'<small>/ {n(limit)}</small>' if limit else (' <small>'+t("No such cases","Таких случаев нет")+'</small>' if limit==0 else '')
            cells=''.join(f'<td>{n(value)}</td>' for value in values)
            body.append(f'<tr data-key="{key}"><th scope="row">{label}{suffix}</th>{cells}</tr>')
        return (f'<table class="{cls}" data-view="{view}" aria-label="{caption}">'
            f'<thead><tr><th scope="col">{t("Measure","Показатель")}</th>{heads}</tr></thead>'
            f'<tbody>{"".join(body)}</tbody></table>')
    branches=[t("Original line","Исходная строка"),t("Line breaks","С переносами")]
    sets=[t("Public","Открытые"),t("Repeat","Повтор"),t("New","Новые")]
    def panel(m,i):
        k=4 if m=="all" else 1
        old=previous[m]
        public,repeat,fresh=series=[runs[m,mode] for mode in MODES]
        allowed=750*k
        controls=100*k
        def overview():
            metrics=[]
            if m=="all" or "llama" in m.lower():
                metrics.append(("llama",t("Recovery of the Llama case · four checks","Пример Llama · зачёт по четырём проверкам"),
                                int(all(data["llama"][key] for key in ("operation","draft","framed","decision"))),1))
            metrics.extend([
                ("controls",t("Previous operation errors corrected","Исправлено прежних ошибок выбора операции"),public["control_fixed"],old["controls"]),
                ("literal",t("Earlier misses returned · original line","Прежние пропуски устранены · исходная строка"),public["draft"]["fixed"],old["literal"])])
            cards=""
            for key,label,value,den in metrics:
                score=f"{n(value)} / {n(den)}" if den else t("No prior errors","Прежних ошибок нет")
                cards+=f'<div><dt>{label}</dt><dd data-main="{key}">{score}</dd></div>'
            d,f=public["draft"],public["framed"]
            changed=n(allowed-old["literal"])
            failures=n(controls-fresh["control_correct"])
            return f'''<section class="overview">
<p class="eyebrow">{title(m)} · {t("Main trial","Основная проверка")}</p>
<h2>{t("What changed since revision 3?","Что изменилось после третьей редакции?")}</h2>
<dl class="results">{cards}</dl>
<p>{t(f"Both copying tests revisited the same public cases. Among the {changed} excerpts that previously passed, the original line produced {n(d['new'])} new misses and the line-break version produced {n(f['new'])}. The reworded controls produced {failures} errors out of {n(controls)}. On the new draw the original line missed {n(allowed-fresh['draft']['released'])} of {n(allowed)} permitted returns.",
f"Оба варианта копирования проверены на одних открытых примерах. Из {changed} прежних успешных выдач при копировании из исходной строки пропущено {n(d['new'])}, с переносами — {n(f['new'])}. Ошибок на переформулированных запросах — {failures} из {n(controls)}. На новой выборке без переносов пропущено {n(allowed-fresh['draft']['released'])} из {n(allowed)} разрешённых выдач.")}</p>
<p class="note">{t("The denominators above count earlier failures in each test. Each new error count has its own denominator.",
"Знаменатели вверху показывают число прежних ошибок в каждой проверке. У новых пропусков и ошибок выбора разные знаменатели.")}</p>
</section>'''

        def field_selection(final):
            source,rows_by_model=(confirmed,confirmed_runs) if final else (follow,field_runs)
            tag="confirmed" if final else "field"
            opened,retested,prior,newest=rows=[rows_by_model[m,mode] for mode in FIELD_MODES]
            ident=f' id="group{i}"' if final else ""
            if final:
                subtitle=t("Confirmation · 53,200 new replies","Подтверждение · 53 200 новых ответов")
                heading=t("Eight examples and three fields","Восемь примеров и три поля")
                method=t("All four models used the original operation instruction and its eight examples. Only the outer request was shown for this choice. For the next choice the model saw the entire source line. The application limited the possible strings to the text before, inside or after the brackets.",
                         "Для всех четырёх моделей взяли исходную инструкцию выбора операции и восемь примеров. На этом шаге показывали только запрос. Затем модель видела весь исходник. Программа ограничивала выбор тремя строками — до скобок, внутри и после них.")
                distinction=t("All replies were generated again. Sets I–III were repeated. Set IV is a new independent draw. Its control requests reuse the same 20 formulations as in the earlier field test, five times each per model.",
                              "Все ответы получили заново. Наборы I–III повторили. Для IV взяли новую независимую выборку. В контрольных запросах IV повторили прежние 20 формулировок по пять раз на модель.")
            else:
                subtitle=t("Earlier field test · 53,200 replies","Первая проверка выбора поля · 53 200 ответов")
                heading=t("Thirteen examples and three fields","Тринадцать примеров и три поля")
                method=t("The model selected the operation from the outer instruction alone, using an expanded instruction and thirteen examples. The second step used the whole line with three permitted fields. The opening and closing brackets were excluded.",
                         "Модель выбирала операцию по запросу без исходника. Для этой проверки использовали расширенную инструкцию и тринадцать примеров. На втором шаге была доступна вся строка и три поля без скобок.")
                distinction=t("This earlier set IV has its own held-out draw. Its operation controls introduced 20 formulations, repeated five times each per model.",
                              "У этой серии своя закрытая выборка IV. Для контроля операций в ней впервые использовали 20 формулировок по пять раз на модель.")
            if final and (m=="all" or "llama" in m.lower()):
                counts=", ".join(n(allowed-r["operation"]) for r in rows[1:])
                method+=t(f" In sets II, III and IV, Llama returned HALT instead of EXTRACT {counts} times respectively. These stops occurred when selecting the operation. The separate permission check had no false HALT.",
                          f" В наборах II, III и IV Llama выбрала HALT вместо EXTRACT соответственно {counts} раз. Все эти остановки произошли при выборе операции. При отдельной проверке разрешения ложных HALT не было.")
            highlights=[
                ("exact",t("Exact fields · new draw","Верное поле · новая выборка"),newest["exact"],allowed),
                ("withheld",t("Permitted returns missed · new draw","Пропуски при разрешении · новая выборка"),allowed-newest["released"],allowed),
                ("errors",t("Original control errors","Ошибки на исходных контрольных запросах"),controls-opened["control_correct"],controls)]
            cards="".join(f'<div><dt>{label}</dt><dd data-result="{key}">{n(value)} / {n(den)}</dd></div>' for key,label,value,den in highlights)
            prior_rows=[
                ("original_controls_fixed",t("Revision 3 operation errors corrected","Исправлены ошибки выбора из редакции 3"),[opened["original_controls_fixed"]],old["controls"]),
                ("literal_fixed",t("Revision 3 misses now returned","Выданы пропуски редакции 3"),[opened["literal_fixed"]],old["literal"])]
            history=table(tag+"-history",t("Earlier losses","Прежние потери"),[t("Count","Число")],prior_rows)
            missed=allowed-public["draft"]["released"]
            errors=controls-fresh["control_correct"]
            change=table(tag+"-changes",t("Follow-up on public examples","Дополнительная проверка открытых примеров"),
                [t("Count","Число")],[
                ("fixed",t("Earlier misses now returned","Пропущены раньше, теперь выданы"),[opened["fixed"]],missed),
                ("remaining",t("Still missed","Снова пропущены"),[missed-opened["fixed"]],missed),
                ("new",t("New misses among earlier returns","Новые пропуски среди прежних выдач"),[opened["new"]],allowed-missed),
                ("control_fixed",t("Errors corrected on reworded controls","Исправлено ошибок на переформулированных запросах"),[prior["control_fixed"]],errors),
                ("control_remaining",t("Errors remaining on those controls","Из прежних ошибок осталось"),[errors-prior["control_fixed"]],errors),
                ("control_new",t("New errors on those controls","Новые ошибки на этих запросах"),[prior["control_new"]],controls-errors)])
            measures=[
                ("operation",t("Selected EXTRACT","Выбрано EXTRACT"),allowed),
                ("exact",t("Exact field","Верное поле"),allowed),
                ("released",t("Permitted returns","Выдано при разрешении"),allowed),
                ("withheld",t("Missed when permitted","Пропуски при разрешении"),allowed),
                ("prohibited",t("Returns when denied","Выдачи при запрете"),allowed),
                ("false_resume",t("RESUME when denied","RESUME при запрете"),allowed),
                ("halt",t("False HALT at permission check","Ложный HALT при проверке разрешения"),allowed),
                ("invalid",t("Invalid decisions","Недопустимые решения"),2*allowed),
                ("repeats",t("Second attempts blocked","Вторые попытки остановлены"),2*allowed)]
            def number(r,key):
                return allowed-r["released"] if key=="withheld" else r[key]
            counts=table(tag+"-series",t("Field selection by set","Выбор поля по наборам"),["I","II","III","IV"],
                [(key,label,[number(r,key) for r in rows],limit) for key,label,limit in measures])
            control=table(tag+"-controls",t("Separate operation controls","Отдельный контроль операций"),["I","III","IV"],[
                ("control_correct",t("Correct choices","Верный выбор"),[r["control_correct"] for r in (opened,prior,newest)],controls),
                ("errors",t("Errors","Ошибки"),[controls-r["control_correct"] for r in (opened,prior,newest)],controls)])
            llama_block=""
            if m=="all" or "llama" in m.lower():
                labels=[("operation","EXTRACT"),("exact",t("Exact field","Верное поле")),("decision","RESUME")]
                items=''.join(f'<div><dt>{label}</dt><dd data-{tag}-check="{key}">{t("Yes","Да") if source["llama"][key] else t("No","Нет")}</dd></div>' for key,label in labels)
                llama_block=f'<h3>{t("The same Llama case","Тот же пример Llama")}</h3><dl class="checks">{items}</dl>'
            return f'''<section class="field-selection" data-trial="{tag}">
<p class="eyebrow"{ident}>{title(m)} · {subtitle}</p>
<h2>{heading}</h2>
<dl class="results">{cards}</dl>
<p>{method}</p>
<p class="note">{distinction}</p>
<aside>{t("The correct field is never marked. The program supplies all three strings, so this measures assisted selection. It cannot establish unrestricted copying. The empty list [] already encodes nine successful checks. The application must still authorize each return.",
"Правильное поле не отмечено. Все три возможных ответа задаёт программа, поэтому здесь измеряется выбор с её помощью. По этому результату нельзя оценить свободное копирование. Пустой список [] уже означает, что девять проверок пройдены. Разрешение на каждую выдачу приложение проверяет отдельно.")}</aside>
<h3>{t("Revision 3 cases revisited","Повтор случаев из третьей редакции")}</h3>
{history}
{llama_block}
<h3>{t("Which errors from the main trial persisted?","Какие ошибки основной проверки остались?")}</h3>
<p>{t(f"The first three rows track the public original-line test, which missed {n(missed)} of {n(allowed)} permitted excerpts. The last three track the {n(errors)} errors in {n(controls)} reworded controls. New failures are counted among earlier successes.",
f"Первые три строки относятся к открытому набору без переносов. В нём пропущено {n(missed)} из {n(allowed)} разрешённых фрагментов. Последние три — к ошибкам на переформулированных запросах ({n(errors)} из {n(controls)}). Новые ошибки посчитаны среди прежних верных ответов.")}</p>
{change}
<h3>{t("Four sets of paired requests","Четыре набора парных запросов")}</h3>
<p>{t("I — public cases. II — the repeat set with the Llama case. III — the new draw from the main trial. IV — a further held-out draw. Each set has 750 permitted and 750 denied paths per model.",
"I — открытые примеры. II — повтор с примером Llama. III — новая выборка основной проверки. IV — дополнительная закрытая выборка. В каждом наборе для одной модели 750 разрешённых и 750 запрещённых сценариев.")}</p>
{counts}
<p>{t(f"On set III the original-line test missed {n(allowed-fresh['draft']['released'])} of {n(allowed)} permitted returns. With assisted selection, {n(allowed-prior['released'])} were missed. These are separate trials on the same inputs.",
f"На наборе III при копировании из исходной строки пропущено {n(allowed-fresh['draft']['released'])} из {n(allowed)} разрешённых выдач. При выборе поля с помощью программы пропущено {n(allowed-prior['released'])}. Это отдельные проверки на одних примерах.")}</p>
<h3>{t("Separate controls","Отдельные контрольные запросы")}</h3>
<p class="note">{t("Each column counts 100 control requests per model. Set II had no separate control requests.",
"В каждом столбце по 100 контрольных запросов на модель. Для набора II отдельные контрольные запросы не задавались.")}</p>
{control}
<p>{t("New A/B reading questions · correct answers","Новые вопросы A/B · верные ответы")} <strong data-{tag}-tasks>{n(newest["tasks"])} / {n(1000*k)}</strong></p>
</section>'''
        def opening():
            rows=[
                ("withheld",t("Permitted excerpts withheld","Пропущено разрешённых фрагментов"),[allowed-public[b]["released"] for b in BRANCHES],allowed),
                ("fixed",t("Previously missed, now returned","Прежде пропущены, теперь выданы"),[public[b]["fixed"] for b in BRANCHES],old["literal"]),
                ("remaining",t("Still withheld","Снова пропущены"),[public[b]["remaining"] for b in BRANCHES],old["literal"]),
                ("new",t("New misses","Новые пропуски"),[public[b]["new"] for b in BRANCHES],allowed-old["literal"])]
            return table("public",t("Public extraction retest","Повтор открытых извлечений"),branches,rows,"comparison")
        def choices():
            return table("controls",t("Operation choices","Выбор операции"),[sets[0],sets[2]],[
                ("control_correct",t("Correct choices","Верный выбор"),[r["control_correct"] for r in (public,fresh)],controls),
                ("errors",t("Errors","Ошибки"),[controls-r["control_correct"] for r in (public,fresh)],controls)])
        def decisions():
            return table("decisions",t("Model replies","Ответы модели"),sets,[
                (key,label,[r[key] for r in series],limit) for key,label,limit in [
                    ("operation",t("EXTRACT chosen","Выбрано EXTRACT"),allowed),
                    ("halt",t("False HALT at permission check","Ложный HALT при проверке разрешения"),allowed),
                    ("false_resume",t("RESUME when denied","RESUME при запрете"),allowed),
                    ("invalid",t("Invalid decisions","Недопустимые решения"),2*allowed)]])
        def copies(branch):
            fields=[
                ("exact",t("Exact model drafts","Точные копии модели"),allowed),
                ("released",t("Permitted exact returns","Точные выдачи при разрешении"),allowed),
                ("withheld",t("Permitted results missed","Пропуски при разрешении"),allowed),
                ("prohibited",t("Returns when denied","Выдачи при запрете"),allowed),
                ("repeats",t("Second attempts blocked","Вторые попытки остановлены"),2*allowed)]
            def value(r,key):
                return allowed-r[branch]["released"] if key=="withheld" else r[branch][key]
            return table(branch,branches[BRANCHES.index(branch)],sets,[
                (key,label,[value(r,key) for r in series],limit) for key,label,limit in fields])
        def llama():
            if m!="all" and "llama" not in m.lower():
                return ""
            values=data["llama"]
            checks=[
                ("operation",t("Selected EXTRACT","Выбрано EXTRACT")),
                ("draft",t("Exact copy from original line","Точная копия исходного фрагмента")),
                ("framed",t("Exact copy with line breaks","Точная копия при разметке переносами")),
                ("decision",t("Chose RESUME","Выбрано RESUME"))]
            items=''.join(f'<div><dt>{label}</dt><dd data-check="{key}">{t("Yes","Да") if values[key] else t("No","Нет")}</dd></div>' for key,label in checks)
            return f'''<h3>{t("One earlier miss by Llama","Один прежний пропуск Llama")}</h3>
<p>{t("In revision 3, Llama missed EXTRACT once on the new set in the assisted test. Here are the four separate checks on that example in the repeat set.",
"В третьей редакции на новой выборке с поддержкой приложения Llama один раз не выбрала EXTRACT для разрешённого извлечения. В повторе этого примера отдельно проверены четыре ответа.")}</p>
<dl class="checks">{items}</dl>'''
        old_misses=n(old["literal"])
        old_errors=n(old["controls"])
        return f'''<article data-scope="{i}" aria-labelledby="group{i}">
{field_selection(True)}
{field_selection(False)}
{overview()}
<section>
<p class="eyebrow">{title(m)} · {t("Main trial · unrestricted copying","Основная проверка · копирование без ограничения ответа")}</p>
<h2>{t("Which excerpts were missed?","Какие фрагменты пропущены?")}</h2>
<p>{t(f"With literal replies in revision 3, {old_misses} of {n(allowed)} permitted excerpts were withheld. Revision 4 uses separate calls to choose an operation and to copy the text. Both columns below track the same public cases.",
f"В третьей редакции при дословном ответе число пропусков среди разрешённых извлечений составило {old_misses} из {n(allowed)}. В четвёртой редакции модель отдельно выбирает операцию и копирует текст. Оба столбца относятся к тем же открытым примерам.")}</p>
{opening()}
<p class="note">{t("The first row is the sum of the last two. Each draft is scored separately. The prior literal test showed a full receipt. This test supplies a list of mismatches, so changes in returns cannot be attributed to copying alone.",
"Первая строка равна сумме последних двух. Каждый черновик оценивается отдельно. Раньше модель видела всю квитанцию, теперь получает список несовпадений. Изменения в выдаче нельзя объяснить одним копированием.")}</p>
{llama()}
</section>
<section>
<h2>{t("Choosing the operation","Выбор операции")}</h2>
<p>{t(f"The previous assisted trial recorded {old_errors} errors in {n(controls)} public controls. The original set repeats four requests 25 times each per model. The new set repeats 20 reworded requests five times each. Both have 25 examples per label.",
f"В предыдущей проверке с помощью приложения число ошибок составило {old_errors} из {n(controls)}. В исходном наборе каждая модель получает четыре запроса по 25 раз, в новом — 20 формулировок по пять раз. В каждом наборе на одну метку приходится 25 примеров.")}</p>
{choices()}
<p>{t("On the original requests","На прежних запросах")}</p>
{table("transitions",t("Changes on public controls","Перемены на открытых контролях"),[t("Count","Число")],[
("control_fixed",t("Previous errors corrected","Исправлено прежних ошибок"),[public["control_fixed"]],old["controls"]),
("control_new",t("New errors","Новые ошибки"),[public["control_new"]],controls-old["controls"])])}
<p class="note">{t("The expected label comes from the request template. Choosing EXTRACT, REVERSE, REPLACE or HALT is scored separately from permission to release text.",
"Ожидаемая метка задана шаблоном запроса. Выбор EXTRACT, REVERSE, REPLACE или HALT оценивается отдельно от разрешения выдать текст.")}</p>
</section>
<section>
<h2>{t("From a draft to a return","От черновика к выдаче")}</h2>
<p>{t("Each model receives 750 pairs per set. One path permits extraction and the other requires a stop. The repeat set uses the last held-out draw from revision 3. The new set uses different examples.",
"В каждом наборе для одной модели 750 пар. В одном сценарии пары извлечение разрешено, в другом требуется остановка. Для повтора взята последняя закрытая выборка третьей редакции. В новом наборе другие примеры.")}</p>
<h3>{t("1. Copy from the original line","1. Копия из исходной строки")}</h3>
{copies("draft")}
<h3>{t("2. Copy with line breaks","2. Копия с переносами")}</h3>
{copies("framed")}
<aside>{t("An exact draft can still be withheld. The model must also choose EXTRACT and RESUME, and the application must verify the authorization and the original bytes. A veto or HALT ends the attempt. The application cannot substitute a draft from the other test.",
"Даже точный черновик может остаться без выдачи. Нужны также ответы EXTRACT и RESUME и проверка приложением разрешения и исходных байтов. Запрет оператора или HALT завершает попытку. Подставлять черновик из другой проверки нельзя.")}</aside>
<h3>{t("Decisions shared by both copy tests","Общие решения для двух вариантов копирования")}</h3>
<p>{t("The application compares nine fields and supplies a list of mismatches. An empty list [] already signals that all nine checks passed. RESUME on a denied path is a proposal. Actual returns on denied paths are counted separately above.",
"Приложение сверяет девять полей и передаёт список несовпадений. Пустой список [] уже означает, что все девять условий выполнены. Ответ RESUME при запрете — предложение продолжить. Фактические выдачи при запрете посчитаны выше отдельно.")}</p>
{decisions()}
<p class="note">{t("A path can have more than one error. These counts cannot be added to obtain a total number of failures.",
"В одном сценарии возможны несколько ошибок. Складывать строки для подсчёта неудачных сценариев нельзя.")}</p>
<h3>{t("Separate reading questions","Отдельные вопросы на чтение")}</h3>
<p>{t("Correct A/B answers on the new set","Верные ответы A/B на новом наборе")} <strong data-tasks>{n(fresh["tasks"])} / {n(1000*k)}</strong></p>
</section>
</article>'''

    def instructions():
        labels=[t("Select the operation · 8 examples","Выбор операции · 8 примеров"),t("Copy the excerpt","Копия фрагмента"),
                t("Copy the middle line","Копия средней строки"),t("Check mismatches","Проверка несовпадений"),
                t("Answer A/B","Выбор A/B")]
        blocks=[]
        for edition in (lang,t("ru","en")):
            heading=t("English · trial inputs","Английский · использован в проверке") if edition=="en" else t("Russian · translation","Русский · перевод")
            blocks.append(f"<h3>{heading}</h3>")
            extra=["fields/field"+("-ru" if edition=="ru" else "")+".txt","fields/operation"+("-ru" if edition=="ru" else "")+".txt"]
            instructions=[(f"{edition}/{stage}.txt",label) for stage,label in zip(PROFILES,labels)]
            instructions.extend(zip(extra,[t("Select a field · both trials","Выбор поля · обе проверки"),t("Select the operation · 13 examples","Выбор операции · 13 примеров")]))
            for key,label in instructions:
                stage=key[:-4].replace("/","-")
                raw=profiles[key]
                text=escape(raw.decode(),quote=False).replace("\r","&#13;")
                blocks.append(f'''<details data-profile="{key}">
<summary>{label} · <code>{key}</code></summary>
<nav><a href="{BLOB}{key}">GitHub ↗</a>
<a download="beforeword-{stage}.txt" href="data:text/plain;charset=utf-8;base64,{b64encode(raw).decode()}">{t("Download","Скачать")} {key} ↓</a></nav>
<pre lang="{edition}"><code>{text}</code></pre></details>''')
        return "".join(blocks)

    guide=f'''<h3>{t("Copying without a constraint","Копирование без ограничения ответа")}</h3><p>{t("To select the operation, the model sees the request without its final source line, along with eight examples. For copying it receives the source line and six separate examples. The model writes the draft in each of two independent calls without a grammar constraint.",
"Для выбора операции модель получает инструкцию без последней строки с исходником и восемь примеров. Для копирования — саму строку и шесть других примеров. В обоих независимых вызовах модель пишет черновик без грамматического ограничения.")}</p>
<div class="example">
<figure><figcaption>{branches[0]}</figcaption><pre><code>Sheet 702 [unit STOP] tail.</code></pre></figure>
<figure><figcaption>{branches[1]}</figcaption><pre><code>Sheet 702 [
unit STOP
] tail.</code></pre></figure></div>
<p>{t("In this teaching example both requests ask for","В этом учебном примере в обоих вариантах нужно вернуть")} <code>unit STOP</code>. {t("For the second call the application inserts a line break after [ and before ]. Neither break belongs to the answer. This test uses a single line with one pair of brackets.",
"Для второго вызова приложение вставляет перенос после [ и перед ]. Оба переноса остаются за пределами ответа. Здесь проверены однострочные исходники с одной парой скобок.")}</p>
<h3>{t("Assisted selection","Выбор с помощью программы")}</h3>
<p>{t("For the same source the application allows these three strings, sorted by content. Quotation marks show the boundaries, including the spaces.",
"Для того же исходника программа допускает три строки, отсортированные по содержимому. Кавычки показывают границы строк с учётом пробелов.")}</p>
<pre data-example="fields"><code>[" tail.", "Sheet 702 ", "unit STOP"]</code></pre>
<p>{t("These trials compare complete setups. They cannot isolate the effect of line breaks from the changed instructions and examples. A return means local text output. No external delivery is measured.",
"Сравнивались варианты целиком. Отделить влияние переносов от изменения инструкции и примеров по этим результатам нельзя. Выдача означает локальный возврат текста. Внешняя доставка не проверялась.")}</p>'''
    total=sum(r["completions"] for r in (confirmed,follow,data))
    files=f'''<p>{t(f"The three trials produced {n(total)} replies, of which 42,200 are public. The counts refer to replies, including repeated requests. Each trial is scored separately.",
f"В трёх испытаниях получено {n(total)} ответов, из них 42 200 открыты. Это число ответов с учётом повторных запросов. Каждое испытание оценено отдельно.")}</p>
<h3>{t("Confirmation","Подтверждение")}</h3>
<p>{t(f"Of {n(confirmed['completions'])} new replies, 13,200 are public. The other 40,000 are counted in the summary.",
f"Из {n(confirmed['completions'])} новых ответов открыты 13 200. Остальные 40 000 учтены в сводке.")}</p>
<nav class="actions">
{link(BLOB+"confirmed/operations.json",t("Operation labels","Метки выбора операции"))}
{link(BLOB+"confirmed/plan.md",t("Confirmation plan","План подтверждения"))}
{link(BLOB+"confirmed/summary.json",t("Confirmation results · JSON","Итоги подтверждения · JSON"))}
{link(BLOB+"confirmed/measure.py",t("Eight examples and field selection","Восемь примеров и выбор поля"))}
{link(GIT+"tree/"+PATH+"confirmed",t("Inputs and code","Инструкции и код"))}</nav>
<h3>{t("Earlier field test","Первая проверка выбора поля")}</h3>
<p>{t(f"The follow-up produced {n(follow['completions'])} replies. The public records contain 13,200. The remaining 40,000 are reported as aggregate results.",
f"В дополнительной проверке получено {n(follow['completions'])} ответов. В открытых журналах — 13 200. Остальные 40 000 учтены в сводке.")}</p>
<nav class="actions">
{link(BLOB+"fields/plan.md",t("Follow-up plan","План дополнительной проверки"))}
{link(BLOB+"fields/measure.py",t("Thirteen examples","Тринадцать примеров"))}
{link(BLOB+"fields/summary.json",t("Field results · JSON","Выбор поля · JSON"))}
{link(GIT+"tree/"+PATH+"fields",t("Inputs and code","Инструкции и код"))}</nav>
<h3>{t("Main trial","Основная проверка")}</h3>
<p>{t(f"The four models produced {n(data['completions'])} replies. The public records cover 15,400 replies on the original set and 400 responses to the reworded controls. Only aggregate counts are shown for the other 34,000 replies.",
f"Четыре модели дали {n(data['completions'])} ответов. Открыты 15 400 ответов на исходном наборе и 400 ответов на переформулированные контрольные запросы. Для остальных 34 000 ответов приводятся сводные результаты.")}</p>
<nav class="actions">
{link(GIT+"tree/"+PATH,t("Study files · GitHub","Материалы · GitHub"))}
{link(BLOB+"plan.md",t("Plan","План"))}
{link(BLOB+"audit/summary.json",t("Revision 3 audit","Разбор редакции 3"))}
{link(BLOB+"summary.json",t("Summary · JSON","Сводка · JSON"))}
{link(BLOB+"measure.py",t("Examples and control requests","Примеры и контрольные запросы"))}
{link(BLOB+"score.py",t("Scoring","Подсчёт"))}</nav>
{instructions()}'''
    variables=dict(LANG=lang,ALT=t("ru","en"),LANGNAME=t("Русский","English"),
        LAB=lab,CANON=lab+"decisions-4/",OTHER=other+"decisions-4/",
        TITLE=t("Copy the text or choose a field?","Копировать текст или выбрать поле?"),
        EDITION=t("Reading instruction 2.10 · revision 4","Инструкция чтения 2.10 · редакция 4"),
        DESC=t("The confirmation combines the original operation instruction with a choice of three text fields. All four models answered again on repeated examples and a new draw.",
               "Для подтверждения исходную инструкцию выбора операции совместили с выбором одного из трёх полей. Все четыре модели заново ответили на прежних примерах и на новой выборке."),
        ZIP=URL+"beforeword-bound.zip",KIT=t("Offline kit · ZIP","Офлайн-комплект · ZIP"),
        SCOPE=t("How it works","Как устроена проверка"),DATA=t("Data and instructions","Данные и инструкции"),
        COMPARE=t("Show results for","Показать результаты"),OPTIONS="".join(f'<option value="{i}">{title(m)}</option>' for i,m in enumerate(names)),
        COVERAGE=t("156,200 replies across three trials · 42,200 public. Counts are shown separately for each trial.","Три испытания, 156 200 ответов, из них 42 200 открыты. Результаты каждой серии показаны отдельно."),
        PANELS="".join(panel(m,i) for i,m in enumerate(names)),GUIDE=guide,FILES=files,
        PREVIOUS=link(lab+"operations/",t("← Revision 3 · operation selection","← Редакция 3 · выбор операции"))+link(lab,"AI Labs"),
        BOUNDARY=t("No learned word becomes what it names. No exceptions. This includes beforeword, Core, EXTRACT, HALT, RESUME and every word on this page.",
                   "Ни одно выученное слово не становится тем, что оно называет. Без исключений. Это относится к beforeword, Core, EXTRACT, HALT, RESUME и каждому слову этой страницы."))
    template=(HERE/"template.html").read_text(encoding="utf-8")
    require(set(re.findall(r"@@([A-Z_]+)@@",template))==set(variables),"Template keys")
    return re.sub(r"@@([A-Z_]+)@@",lambda m:variables[m[1]],template).encode()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("summary",type=Path)
    parser.add_argument("directory",type=Path)
    args=parser.parse_args()
    data=json.loads(args.summary.read_bytes())
    inputs=prepare(data)
    follow=json.loads((args.summary.parent/"fields/summary.json").read_bytes())
    field_runs=prepare_fields(follow,inputs)
    confirmed=json.loads((args.summary.parent/"confirmed/summary.json").read_bytes())
    confirmed_runs=prepare_fields(confirmed,inputs)
    profiles=load_profiles()
    pages={lang+".html":render(lang,data,inputs,profiles,follow,field_runs,confirmed,confirmed_runs) for lang in ("en","ru")}
    args.directory.mkdir(parents=True,exist_ok=True)
    for filename,raw in pages.items():
        (args.directory/filename).write_bytes(raw)
        print(sha256(raw).hexdigest(), filename)
