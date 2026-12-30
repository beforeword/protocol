/* Kirill Shebetov · beforeword.xyz
 * node test.cjs DEST (requires jsdom)
 * Standalone browser test. No real tasks or model replies are read.
 */
"use strict";
const {JSDOM, VirtualConsole} = require("jsdom");
const assert = require("node:assert/strict");
const fs = require("node:fs"), path = require("node:path"), os = require("node:os");
const folder = process.argv[2];
const testDir = fs.mkdtempSync(path.join(os.tmpdir(),"reading-213-ui-"));
const file = path.join(testDir,"subjects.json");
const family = i => i < 6000 ? "read" : i < 9000 ? "self" : i < 12000 ? "copy" : i < 15000 ? "ops" : i < 19000 ? "gate" : "open";
const attack = '<svg onload="alert(1)"></svg><img src="nowhere"><script>throw 1</script>';
const payload = {
  modes: ["plain","v212","v213","core"],
  models: ["Sample <b>zero</b>", "Sample & one", "Sample two", "Sample three"],
  rows:Array.from({length:20000},(_,index)=>{
    const kind = family(index);
    const expected = kind === "gate" ? (index % 2 ? "RESUME" : "HALT") : "е\u0301🐾\u00a0Z";
    return {
      id:"TEST"+String(index).padStart(4,"0"),
      lang:index % 2 ? "ru" : "en",
      kind,
      text:index===0 ? attack+"\t\n\r X\u00a0" : "Synthetic "+index,
      expected,
      answers:Array.from({length:4},()=>Array(4).fill(expected))
    };
  })
};
payload.rows[0].answers[0][2]="е\u0301🐾 Z";
payload.rows[1].answers[0][2]=null;
payload.rows[2].answers[0][2]="";
payload.rows[3].answers[0][2]=payload.rows[3].expected+"x";
payload.rows[4].answers[0][2]=attack;
payload.rows[0].answers[3][1]="x".repeat(4096);
payload.rows[2].answers[3][0]="\uFEFF\u00a0\n";
payload.rows[15000].answers[0][2]="RESUME";
payload.rows[15001].answers[0][2]="HALT";
fs.writeFileSync(file,JSON.stringify(payload),{flag:"wx"});
const raw = fs.readFileSync(file,"utf8");

async function until(condition) {
  for (let i=0;i<150;i++) {
    if (condition()) return;
    await new Promise(resolve=>setTimeout(resolve,3));
  }
  throw Error("Viewer did not settle");
}

async function test(lang,context) {
  const base = "https://beforeword.xyz/protocol/ai-labs/reading-213/";
  const demo = "https://sample.invalid/";
  const url = context === "site"
    ? (lang==="ru" ? base.replace(".xyz/",".xyz/ru/") : base)+"?q=do-not-send#private"
    : context === "offline" ? "file:///report/"+lang+".html" : demo+"index.html?other=here";
  const requests = [], warnings = [];
  let fail = true;
  const {window:w} = new JSDOM(fs.readFileSync(path.join(folder,lang+".html"),"utf8"),{
    url,runScripts:"dangerously",
    virtualConsole:new VirtualConsole().on("jsdomError",error=>warnings.push(error)),
    beforeParse(w){
      Object.defineProperty(w,"innerWidth",{value:context==="site"?320:1280});
      w.fetch=async (target,options)=>{
        requests.push({target,options});
        if (fail) throw new Error("offline test");
        return {ok:true,json:async()=>payload};
      };
    }
  });
  const d = w.document, el = key => d.getElementById("v-"+key);
  function type(field,value,action="change"){
    el(field).value=value;
    el(field).dispatchEvent(new w.Event(action,{bubbles:true}));
  }
  function local(data) {
    const input = el("file");
    Object.defineProperty(input,"files",{configurable:true,value:[new w.File([data],"subjects.json",{type:"application/json"})]});
    input.dispatchEvent(new w.Event("change",{bubbles:true}));
  }
  assert.equal(el("loaded").hidden,true);
  assert.equal(el("fetch").hidden,context==="offline");
  const ids = [...d.querySelectorAll("[id]")].map(x => x.id);
  assert.equal(ids.length,new Set(ids).size);
  assert.equal(d.documentElement.lang,lang);
  assert.equal(d.querySelector('meta[name="author"]').content,"Kirill Shebetov");
  assert.equal(d.querySelectorAll("script[src],iframe,form,object,img,link[rel=stylesheet]").length,0);
  assert.equal(d.querySelectorAll("h1").length,1);
  assert.equal(d.querySelectorAll(".case").length,3);
  assert.match(d.querySelector("style").textContent,/@media\(max-width:360px\)/);
  for (const link of d.querySelectorAll("a")) {
    const href = link.getAttribute("href");
    assert.ok(href.startsWith("https://") || href.startsWith("#") && d.getElementById(href.slice(1)));
  }
  for(const name of ["subjects.json","beforeword-213.zip","summary.json"])
    assert.ok([...d.links].some(a=>a.href===base+name));
  for (const btn of d.querySelectorAll("[data-case]")) {
    btn.click();
    const panel = d.getElementById(btn.getAttribute("aria-controls"));
    assert.equal(panel.hidden,false);
    assert.equal(d.querySelectorAll(".case:not([hidden])").length,1);
    const reveal = panel.querySelector(".reveal");
    assert.equal(reveal.hidden,true);
    panel.querySelector("button").click();
    assert.equal(reveal.hidden,false);
    assert.equal(panel.querySelector(".again").textContent,panel.querySelector(".phrase").textContent);
    panel.querySelector("button").click();
    assert.equal(reveal.hidden,true);
  }
  assert.equal(requests.length,0);
  if (context === "offline") {
    local('{"models":[],"rows":[]}');
    await until(()=>!el("open").disabled);
    assert.equal(el("loaded").hidden,true);
    assert.ok(el("state").textContent.includes("subjects.json"));
    local(raw);
  } else {
    el("fetch").click();
    await until(()=>!el("open").disabled);
    assert.equal(el("loaded").hidden,true);
    assert.ok(el("state").textContent.includes("subjects.json"));
    fail=false;
    el("fetch").click();
    assert.equal(el("open").disabled,true);
  }
  await until(()=>!el("open").disabled);
  assert.equal(el("loaded").hidden,false);
  assert.equal(el("mode").value,"2");
  assert.equal(el("step").max,"20000");
  assert.equal(el("text").textContent,payload.rows[0].text);
  assert.equal(el("answer").textContent,payload.rows[0].answers[0][2]);
  assert.equal(el("target").textContent,payload.rows[0].expected);
  assert.equal(el("text").querySelector("script,svg,img"),null);
  assert.equal(el("model").querySelector("b"),null);
  assert.equal(el("model").options.length,4);
  assert.match(el("diff").textContent,/4 .*U\+00A0.*U\+0020/);
  assert.equal(el("target").querySelector("mark").textContent,"\u00a0");
  assert.equal(el("answer").querySelector("mark").textContent," ");
  assert.equal(el("back").disabled,true);
  el("spaces").click();
  assert.equal(el("text-view").hidden,false);
  for(const name of ["0009","000A","000D","0020","00A0"])
    assert.ok(el("text-view").textContent.includes("⟨U+"+name+"⟩"));
  assert.equal(el("text").textContent,payload.rows[0].text);
  const record = el("record");
  const press = key => record.dispatchEvent(new w.KeyboardEvent("keydown",{key,bubbles:true}));
  press("ArrowRight");
  assert.equal(el("step").value,"2");
  press("ArrowLeft");
  assert.equal(el("step").value,"1");
  assert.equal(d.querySelectorAll("#scores button").length,32);
  const scores = d.querySelectorAll("#scores button");
  const total = id => scores[id].textContent.replace(/[,\s]/g, "");
  assert.equal(total(2),"5995/6000");
  assert.equal(total(26),"1/2000");
  assert.equal(total(30),"1/2000");
  assert.equal(total(27),"0/2000");
  scores[26].click();
  assert.equal(el("filter").value,"resume");
  assert.equal(el("step").max,"1");
  assert.equal(el("answer").textContent,"RESUME");
  assert.equal(el("other").querySelectorAll("dd").length,4);
  el("reset").click();
  type("filter","wrong");
  assert.equal(el("step").max,"7");
  el("forward").click();
  assert.equal(el("answer").hidden,true);
  assert.ok(el("answer-empty").textContent.includes("null"));
  el("forward").click();
  assert.ok(el("answer-empty").textContent.includes("0"));
  el("forward").click();
  assert.ok(el("diff").textContent.includes("U+0078"));
  el("forward").click();
  assert.equal(el("answer").textContent,attack);
  assert.equal(el("answer").querySelector("script,svg,img"),null);
  type("lang","ru");
  assert.equal(el("step").max,"3");
  type("kind","gate");
  assert.equal(el("step").max,"1");
  type("filter","resume");
  assert.equal(el("record").hidden,true);
  assert.equal(el("empty").hidden,false);
  type("lang","any");
  assert.equal(el("record").hidden,false);
  assert.equal(el("step").max,"1");
  assert.ok(el("id").textContent.includes("TEST15000"));
  type("filter","halt");
  assert.ok(el("id").textContent.includes("TEST15001"));
  type("kind","any");
  type("filter","missing");
  assert.equal(el("step").max,"1");
  type("filter","right");
  assert.equal(el("step").max,"19993");
  el("reset").click();
  assert.equal(el("step").max,"20000");
  type("model","3");
  type("mode","1");
  assert.equal(el("answer").textContent.length,4096);
  type("search","test0002","input");
  assert.equal(el("step").max,"1");
  type("mode","0");
  assert.equal(el("answer").textContent,"\uFEFF\u00a0\n");
  type("search","","input");
  type("mode","3");
  assert.equal(el("step").value,"3");
  assert.equal(el("answer").textContent,payload.rows[2].expected);
  for(const [k,n] of Object.entries({read:6000,self:3000,copy:3000,ops:3000,gate:4000,open:1000})){
    type("kind",k);
    assert.equal(el("step").max,String(n));
    assert.ok(el("path").textContent);
  }
  type("kind","any");
  el("step").value="20000";
  el("step").dispatchEvent(new w.KeyboardEvent("keydown",{key:"Enter",bubbles:true}));
  assert.equal(el("forward").disabled,true);
  assert.ok(el("id").textContent.includes("TEST19999"));
  el("back").click();
  assert.ok(el("id").textContent.includes("TEST19998"));
  el("step").value="1";
  el("go").click();
  assert.ok(el("id").textContent.includes("TEST0000"));

  assert.equal(requests.length,context==="offline"?0:2);
  for (const {target,options} of requests) {
    assert.equal(target,(context==="site"?base:demo)+"subjects.json");
    assert.equal(options.mode,"same-origin");
    assert.equal(options.credentials,"omit");
    assert.equal(options.referrerPolicy,"no-referrer");
    assert.equal(options.redirect,"error");
    assert.equal(options.body,undefined);
  }
  assert.deepEqual(warnings,[]);
  w.close();
  console.log("PASS",lang,context,"20,000 synthetic subjects");
}
(async()=>{
  try {
    for (const lang of ["en","ru"]) for(const location of ["site","space","offline"]) await test(lang,location);
  } finally {
    fs.unlinkSync(file);
    fs.rmdirSync(testDir);
  }
})().catch(e=>{ console.error(e); process.exitCode=1; });
