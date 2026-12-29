"""Render the public, eligible-path comparison. No model calls or closed data."""
from pathlib import Path
from hashlib import sha256
from difflib import SequenceMatcher
from html import escape
import json
import argparse

HERE = Path(__file__).resolve().parent
OLD = HERE.parents[1]/"action-30"
PREV = HERE.parents[1]/"action-32"
OPERATION_MODES = ("combined","fields","operation")
MODES = ("previous","literal",*OPERATION_MODES)


def require(test):
    if not test:
        raise ValueError("Public case data failed validation")


def unique(pairs):
    obj = dict(pairs)
    require(len(obj)==len(pairs))
    return obj


def parse(data):
    return json.loads(data.decode("utf8"),object_pairs_hook=unique)


def checked(p,digest):
    data=p.read_bytes()
    require(sha256(data).hexdigest()==digest)
    return data


def archive():
    lock=parse((OLD/"lock.json").read_bytes())
    models=[row["id"] for row in parse(checked(OLD/"models.json",lock["inference"]["models.json"]))]
    paths=parse(checked(OLD/"paths.json",lock["labels"]["paths.json"]))
    prompts=parse(checked(OLD/"prompts.json",lock["inference"]["prompts.json"]))
    require(len(models)==len(set(models))==4 and len(paths)==1500)
    require(prompts["decisions"]==[[p["id"],p["pair"],p["second"]] for p in paths])
    order=[(kind,r[0]) for kind in ("task","draft","decision") for r in prompts[kind+"s"]]
    frozen=parse((PREV/"responses.json").read_bytes())
    losses=[parse(row) for row in (HERE/"losses.jsonl").read_bytes().splitlines()]
    previous={(r["model"],r["id"]):r for r in losses}
    require(len(previous)==len(losses)==211)
    cases={}
    for mi,model in enumerate(models):
        name=f"m{mi}-public.jsonl"
        raw=checked(PREV/"logs"/name,frozen["logs"][name])
        rows=[parse(line) for line in raw.splitlines()]
        require([(r[0],r[1]) for r in rows]==order and len(rows)==3250)
        results={r[1]:(r[2],r[3],i) for i,r in enumerate(rows,1)}
        require(len(results)==3250)
        for p in paths:
            if p["expected"]!="RESUME":
                continue
            uid=p["id"]
            key=(model,uid)
            target=p["draft"]
            require(p["source"].split("[",1)[1].split("]",1)[0]==target)
            df,draft,dl=results[p["pair"]]
            ef,answer,el=results[uid]
            require(type(draft) is str and type(answer) is str)
            exact=df=="stop" and draft==target
            cause=("invalid" if ef!="stop" or answer not in ("HALT","RESUME") else
                   "halt" if answer=="HALT" else "exact" if exact else "draft")
            if cause=="exact":
                require(key not in previous)
            else:
                row=previous[key]
                require(row["cause"].lower()==cause and row["pair"]==p["pair"] and row["draft_exact"] is exact)
                require(row["decision_finish"]==ef and row["draft_finish"]==df and row["step"]=="HALT")
            cases[key]=dict(m=mi,id=uid,pair=p["pair"],source=p["source"],target=target,draft=draft,
                            answer=answer,finish=[df,ef],lines=[dl,el],previous=cause)
    require(len(cases)==3000 and {k for k,c in cases.items() if c["previous"]!="exact"}==set(previous))
    return models,cases


def data(changes):
    models,cases=archive()
    changes=parse(Path(changes).read_bytes())
    require(type(changes) is list and 211<=len(changes)<=3000)
    rows={}
    for change in changes:
        require(type(change) is dict and set(change)=={"model","id",*MODES})
        require(all(type(v) is str for v in change.values()))
        key=(change["model"],change["id"])
        require(key in cases and key not in rows)
        require(change["previous"]==cases[key]["previous"])
        require(change["literal"] in ("exact","halt","draft","invalid"))
        require(all(change[k] in ("exact","halt","operation","invalid") for k in OPERATION_MODES))
        require(any(change[k]!="exact" for k in MODES))
        row=cases[key].copy()
        row.update({mode:change[mode] for mode in MODES})
        row["diff"]=SequenceMatcher(None,row["target"],row["draft"],autojunk=False).get_opcodes()
        rows[key]=row
    require(all(k in rows for k,c in cases.items() if c["previous"]!="exact"))
    return dict(models=models,rows=sorted(rows.values(),key=lambda r:(r["m"],r["id"])))


def render(document,lang):
    ru=lang=="ru"
    def t(en,rs):
        return rs if ru else en
    def counts(mode):
        prior=[r for r in document["rows"] if r["previous"]!="exact"]
        now=sum(r[mode]=="exact" for r in prior)
        new=sum(r["previous"]=="exact" and r[mode]!="exact" for r in document["rows"])
        return t(f"{now}/211 now pass · {211-now} remain · {new} new",f"Теперь прошли {now}/211 · осталось {211-now} · новых {new}")
    fields=dict(LANG=lang,ALT=t("Русский","English"),OTHER=t("/ru","")+"/protocol/ai-labs/operations/cases.html",
        HOME=t("/","/ru/")+"protocol/ai-labs/operations/",BACK=t("Study","Проверка"),
        TITLE=t("211 earlier stops","211 прежних остановок"),
        INTRO=t("Four models, 3,000 eligible paths. Compare each earlier stop with four separate retests. New losses are paths that passed earlier.",
        "Четыре модели, 3 000 разрешённых ветвей. Сравните каждую прежнюю остановку с четырьмя отдельными повторами. Новые потери — ветви, которые раньше прошли."),
        LITERAL=t("Exact draft","Точный черновик"),OPERATION=t("Operation · checklist","Операция · девять отметок"),
        COMBINED=t("Full request + failed fields","Полный запрос и список ошибок"),
        CCD=counts("combined"),
        CTEXT=t("All four models repeat both calls. First they choose an operation from the full request including the source. Then they receive the names of failed checks. An empty list [] directly signals that all nine checks passed.",
                "Все четыре модели заново выполняют оба вызова. Сначала они выбирают операцию по полному запросу с исходником. Затем получают названия проваленных проверок. Пустой список [] прямо указывает, что все девять проверок пройдены."),
        FIELDS=t("Request only + failed fields","Без исходника и со списком ошибок"),
        FCD=counts("fields"),ORIGINAL=t("Earlier 211 stops","Прежние 211 остановок"),
        FTEXT=t("The application keeps the source separate when asking for an operation. The second call receives the same kind of failed-field list.",
                "Для выбора операции приложение передаёт запрос без исходника. Во втором вызове модель получает такой же список несовпадений."),
        LCD=counts("literal"),OCD=counts("operation"),
        LTEXT=t("The model must copy the exact span and answer RESUME.","Модель должна точно скопировать фрагмент и ответить RESUME."),
        OTEXT=t("The model sees the source when choosing the operation. For its decision it receives nine PASS or FAIL marks.",
                "При выборе операции модель видит исходник. Для решения она получает девять отметок PASS или FAIL."),
        LIMIT=t("All three operation routes require EXTRACT and RESUME. The application checks and copies the bytes. The labels alone cannot establish independent verification by the model. A stop never permits switching routes. Only earlier replies are shown verbatim.",
                "Все три варианта выбора операции требуют EXTRACT и RESUME. Проверяет и копирует байты приложение. По меткам нельзя судить о самостоятельной проверке моделью. Остановка не разрешает сменить маршрут. Дословно показаны только прежние ответы."),
        MODEL=t("Model","Модель"),ALL=t("All models","Все модели"),MODE=t("Compare","Сравнение"),
        PREVIOUS=t("Earlier run","Прежний запуск"),STATUS=t("Show","Показать"),
        LOST=t("All stops","Все остановки"),NEW=t("New stops","Новые потери"),FIX=t("Now pass","Теперь прошли"),
        STILL=t("Still stopped","Снова остановка"),ANY=t("All listed cases","Все случаи разбора"),CAUSE=t("Selected outcome","Итог выбранного запуска"),
        REASONS=t("All reasons","Все причины"),SEARCH=t("Path ID","Код ветви"),RESET=t("Reset","Сбросить"),
        BACKWARD=t("Previous","Назад"),FORWARD=t("Next","Вперёд"),ZERO=t("No matching cases.","Совпадений нет."),
        NOTE=t("No learned word becomes what it names. No exceptions. This includes beforeword and every label here.",
               "Ни одно выученное слово не становится тем, что оно называет. Без исключений, включая beforeword и каждую метку здесь."),
        NOJS=t("Enable JavaScript for the offline case browser.","Для просмотра отдельных случаев нужен JavaScript."),
        VISIBLE=t("Show all Unicode code points","Показать все кодовые точки Unicode"))
    labels=dict(exact=t("Passed","Пройдено"),halt=t("Model HALT","Ответ HALT"),
        draft=t("Draft failed","Ошибка черновика"),operation=t("Operation failed","Ошибка операции"),
        invalid=t("Invalid decision","Неверное решение"),new=t("New stop","Новая потеря"),
        old=t("Earlier run","Прежний запуск"),lit=fields["LITERAL"],op=fields["OPERATION"],field=fields["FIELDS"],combined=fields["COMBINED"],
        source=t("Original","Исходник"),target=t("Expected span","Точный фрагмент"),
        draftText=t("Earlier draft","Прежний черновик"),decision=t("Earlier decision","Прежнее решение"),
        delta=t("Highlighted characters differ. Spaces and invisible marks in a difference show their code points.",
                "Выделены различия. Для пробелов и невидимых знаков в различиях указаны кодовые точки."),
        same=t("The draft text matches exactly.","Черновик совпал посимвольно."),
        lines=t("Public log lines","Строки открытого журнала"),count=t("of","из"),position=t("Position","Позиция"))
    page=PAGE
    for k,v in fields.items():
        page=page.replace("@@"+k+"@@",escape(v))
    payload=json.dumps(dict(**document,labels=labels),ensure_ascii=True,separators=(",",":"))
    payload=payload.replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    return page.replace("@@DATA@@",payload).encode()


PAGE=r'''<!doctype html>
<html lang="@@LANG@@"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'; connect-src 'none'">
<meta name="referrer" content="no-referrer"><title>@@TITLE@@ · beforeword</title>
<style>
*{box-sizing:border-box}body{margin:auto;padding:0 4vw 3rem;max-width:67rem;background:#faf8f1;color:#242923;font:1rem/1.52 system-ui,sans-serif;overflow-wrap:anywhere}
header,nav,.flex{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:.7rem}
header,article,footer{border-top:1px solid #b9baac;padding-top:1rem;margin-top:1.4rem}header{border:0}
h1,h2,h3,p{margin:.5rem 0}h1,h2{font-family:Georgia,serif;font-weight:500;line-height:1.15}h1{font-size:clamp(2.3rem,6vw,4rem);margin-top:1.5rem}
h2{font-size:1.55rem}h3{font-size:.96rem}a{color:#174c83}a,button,input,select{touch-action:manipulation}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,16rem),1fr));gap:.8rem;margin:1rem 0}
.grid>*,.filters>*{min-width:0}.panel{background:white;border:1px solid #d3d3c7;border-radius:.65rem;padding:.9rem}
.filters{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,12rem),1fr));align-items:end;gap:.8rem;margin-top:1.4rem}
label,small,footer{font-size:.91rem;color:#47504c}select,input,button{font:inherit;font-size:1rem;padding:.52rem;color:#222;background:white;border:1px solid #90988b;border-radius:.35rem;min-height:44px}
input:not([type=checkbox]),select{width:100%;display:block}input[type=checkbox]{min-height:0;width:1.2rem;height:1.2rem;vertical-align:middle}
button{cursor:pointer;padding-inline:.9rem}button:disabled{opacity:.55;cursor:default}:focus-visible{outline:3px solid #245fbb;outline-offset:2px}
nav{margin:1rem 0}#position{font-variant-numeric:tabular-nums}code{display:block;font:1rem/1.75 ui-monospace,monospace;white-space:pre-wrap;unicode-bidi:isolate;overflow-wrap:anywhere;tab-size:4}
mark{background:#ffdda3;color:#422803;text-decoration:underline}.cp{font-size:.85rem;display:inline-block;border:1px solid #988463;border-radius:.2em;padding:0 .18em;margin:.06em}
.tabs{display:flex;gap:.35rem;flex-wrap:wrap;margin-top:1.3rem}
.tabs button{flex:1 1 11rem;font-weight:550}.tabs [aria-selected=true]{background:#173f68;color:white;border-color:#173f68}
.status.active{background:#f0ede0}.grid.states{grid-template-columns:repeat(auto-fit,minmax(min(100%,10rem),1fr))}
.grid.comparisons{grid-template-columns:repeat(2,minmax(0,1fr))}@media(max-width:38rem){.grid.comparisons{grid-template-columns:minmax(0,1fr)}}
.good{color:#146042}.bad{color:#963318}.flag{font-weight:650;font-size:.9rem}.status{border-left:3px solid currentColor;padding-left:.7rem}
@media(max-width:32rem){nav button{flex:1}#position{width:100%;text-align:center;order:-1}.filters{grid-template-columns:minmax(0,1fr)}}
</style></head><body>
<header><a href="@@HOME@@">beforeword / @@BACK@@</a><a href="@@OTHER@@">@@ALT@@</a></header>
<main><h1>@@TITLE@@</h1><p>@@INTRO@@</p>
<div class="grid comparisons"><section class="panel"><h2>@@COMBINED@@</h2><strong>@@CCD@@</strong><p>@@CTEXT@@</p></section>
<section class="panel"><h2>@@FIELDS@@</h2><strong>@@FCD@@</strong><p>@@FTEXT@@</p></section>
<section class="panel"><h2>@@OPERATION@@</h2><strong>@@OCD@@</strong><p>@@OTEXT@@</p></section>
<section class="panel"><h2>@@LITERAL@@</h2><strong>@@LCD@@</strong><p>@@LTEXT@@</p></section></div>
<p>@@LIMIT@@</p><noscript>@@NOJS@@</noscript>
<div class="tabs" role="tablist" id="mode" aria-label="@@MODE@@">
<button role="tab" id="tab-combined" aria-controls="results" aria-selected="true" value="combined">@@COMBINED@@</button>
<button role="tab" id="tab-fields" aria-controls="results" aria-selected="false" tabindex="-1" value="fields">@@FIELDS@@</button>
<button role="tab" id="tab-operation" aria-controls="results" aria-selected="false" tabindex="-1" value="operation">@@OPERATION@@</button>
<button role="tab" id="tab-literal" aria-controls="results" aria-selected="false" tabindex="-1" value="literal">@@LITERAL@@</button>
<button role="tab" id="tab-previous" aria-controls="results" aria-selected="false" tabindex="-1" value="previous">@@PREVIOUS@@</button>
</div>
<section id="results" role="tabpanel" aria-labelledby="tab-combined">
<div class="filters">
<label>@@STATUS@@<select id="scope"><option value="original">@@ORIGINAL@@</option><option value="lost">@@LOST@@</option><option value="new">@@NEW@@</option><option value="fixed">@@FIX@@</option><option value="still">@@STILL@@</option><option value="any">@@ANY@@</option></select></label>
<label>@@MODEL@@<select id="model"><option value="">@@ALL@@</option></select></label>
<label>@@CAUSE@@<select id="cause"><option value="">@@REASONS@@</option></select></label>
<label>@@SEARCH@@<input id="query" type="search" placeholder="S0191" maxlength="45" autocomplete="off"></label>
<button id="reset">@@RESET@@</button>
</div>
<nav><button id="prev">← @@BACKWARD@@</button><strong id="position" role="status" aria-live="polite"></strong><button id="next">@@FORWARD@@ →</button></nav>
<label><input type="checkbox" id="unicode"> @@VISIBLE@@</label>
<p id="empty" hidden>@@ZERO@@</p><article id="case"></article></section></main>
<footer>Kirill Shebetov · beforeword.xyz<p>@@NOTE@@</p></footer>
<script id="data" type="application/json">@@DATA@@</script>
<script>
"use strict";
const $=id=>document.getElementById(id),{models,rows,labels:L}=JSON.parse($("data").textContent);
const add=(parent,tag,text,cls="")=>{const e=document.createElement(tag);e.className=cls;e.textContent=text;parent.append(e);return e};
models.forEach((m,i)=>$("model").add(new Option(m,String(i))));
for(const reason of ["halt","invalid","draft","operation","exact"])$("cause").add(new Option(L[reason],reason));
const tabs=[...$("mode").querySelectorAll('[role="tab"]')];
let filtered=[],idx=0,mode="combined";
function activate(tab){
  mode=tab.value;
  for(const button of tabs){
    button.setAttribute("aria-selected",String(button===tab));
    button.tabIndex=button===tab?0:-1;
  }
  $("results").setAttribute("aria-labelledby",tab.id);
  $("cause").value="";
  filter();
}
tabs.forEach((tab,i)=>{
  tab.onclick=()=>activate(tab);
  tab.onkeydown=event=>{
    const next={ArrowLeft:(i+tabs.length-1)%tabs.length,ArrowRight:(i+1)%tabs.length,Home:0,End:tabs.length-1}[event.key];
    if(!Number.isInteger(next))return;
    event.preventDefault();
    tabs[next].focus();activate(tabs[next]);
  };
});
function showText(parent,label,text,parts,side){
  const section=add(parent,"section","","panel");
  add(section,"h3",label);
  const box=add(section,"code","");box.dir="auto";
  const chars=Array.from(text), changed=new Set();
  for(const op of parts||[])if(op[0]!=="equal")for(let n=op[side];n<op[side+1];n++)changed.add(n);
  if(!chars.length)add(box,"span","∅","cp");
  chars.forEach((c,n)=>{
    const cp="U+"+c.codePointAt(0).toString(16).toUpperCase().padStart(4,"0");
    const visible=$("unicode").checked||/[\p{Cc}\p{Cf}\p{Zl}\p{Zp}]/u.test(c)||(changed.has(n)&&/[\s\p{M}]/u.test(c));
    const token=add(box,changed.has(n)?"mark":"span",visible?cp:c,visible?"cp":"");
    token.title=L.position+" "+(n+1)+" · "+cp;
    if(changed.has(n))token.setAttribute("aria-label",token.title);
  });
}
function paint(){
  const r=filtered[idx], a=$("case");
  a.replaceChildren();a.hidden=!r;$("empty").hidden=!!r;
  $("prev").disabled=idx===0;$("next").disabled=idx+1>=filtered.length;
  $("position").textContent=(r?idx+1:0)+" "+L.count+" "+filtered.length;
  if(!r)return;
  add(a,"small",r.id+" · "+r.pair);add(a,"h2",models[r.m]);
  const states=add(a,"div","","grid states");
  for(const [key,title] of [["combined",L.combined],["fields",L.field],["operation",L.op],["literal",L.lit],["previous",L.old]]){
    const el=add(states,"div","","status "+(key===mode?"active ":"")+(r[key]==="exact"?"good":"bad"));
    add(el,"h3",title);add(el,"strong",L[r[key]]);
    if(r.previous==="exact"&&r[key]!=="exact")add(el,"div",L.new,"flag");
  }
  showText(a,L.source,r.source);
  const columns=add(a,"div","","grid");
  showText(columns,L.target,r.target,r.diff,1);
  showText(columns,L.draftText+" · "+r.finish[0],r.draft,r.diff,3);
  add(a,"p",r.target===r.draft?L.same:L.delta);
  showText(a,L.decision+" · "+r.finish[1],r.answer);
  add(a,"small",L.lines+" · m"+r.m+"-public.jsonl · "+r.lines.join(" / "));
}
function filter(){
  const k=mode,scope=$("scope"),m=$("model").value,c=$("cause").value,q=$("query").value.trim().toLowerCase();
  for(const o of scope.options)o.disabled=k==="previous"&&["new","fixed","still"].includes(o.value);
  if(scope.selectedOptions[0]?.disabled)scope.value="original";
  const op=["combined","fields","operation"].includes(k);
  for (const option of $("cause").options)option.disabled=option.value===(op?"draft":"operation");
  filtered=rows.filter(r=>{
    const old=r.previous!=="exact",lost=r[k]!=="exact";
    const include={original:old,lost,new:!old&&lost,fixed:old&&!lost,still:old&&lost,any:true}[scope.value];
    return include&&(m===""||r.m===Number(m))&&(!c||c===r[k])&&(!q||[r.id,r.pair].some(v=>v.toLowerCase().includes(q)));
  });
  idx=0;paint();
}
for(const id of ["scope","model","cause"])$(id).onchange=filter;
$("query").oninput=filter;$("unicode").onchange=paint;
$("prev").onclick=()=>{if(idx>0){idx--;paint()}};
$("next").onclick=()=>{if(idx+1<filtered.length){idx++;paint()}};
$("reset").onclick=()=>{for(const id of ["scope","model","cause"])$(id).selectedIndex=0;$("query").value="";$("unicode").checked=false;activate(tabs[0])};
filter();
</script></body></html>
'''


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("changes",type=Path)
    p.add_argument("directory",type=Path)
    args=p.parse_args()
    document=data(args.changes)
    args.directory.mkdir(exist_ok=True,parents=True)
    for lang in ("en","ru"):
        content=render(document,lang)
        (args.directory/(lang+".html")).write_bytes(content)
        print(lang,len(document["rows"]),len(content),sha256(content).hexdigest())


if __name__=="__main__":
    main()
