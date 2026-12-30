/* Kirill Shebetov · beforeword.xyz
 * node review.test.cjs REPORT_DIRECTORY DATA_DIRECTORY
 * Uses jsdom and Node Web Crypto. No network or model access.
 */
"use strict";
const {JSDOM, VirtualConsole} = require("jsdom");
const assert = require("node:assert/strict");
const fs = require("node:fs"), path = require("node:path");
const {webcrypto,createHash} = require("node:crypto");
const [report,data] = process.argv.slice(2);
const raw = fs.readFileSync(path.join(data,"subjects.json"));
const entries = fs.readFileSync(path.join(data,"review.jsonl"),"utf8").trimEnd().split("\n").map(s=>JSON.parse(s));
const decisions = new Map(entries.map(row => [row.id,row.review]));
assert.equal(decisions.size,13000);
const subjects = JSON.parse(raw);
const picks = ["read","self","ops","open","gate","copy"].map(k=>subjects.rows.find(row=>row.kind===k));
const digest = createHash("sha256").update(raw).digest("hex");
async function waitFor(predicate) {
  for(let i=0;i<300;i++) {
    if(predicate()) return;
    await new Promise(resolve=>setTimeout(resolve,10));
  }
  throw Error("Timed out");
}
async function check(lang,local) {
  const page = fs.readFileSync(path.join(report,lang+".html"),"utf8");
  const warnings=[];
  let bytes = raw, calls=0;
  const {window:w} = new JSDOM(page,{
    url:local?"file:///report/"+lang+".html":"https://beforeword.xyz/"+(lang==="ru"?"ru/":"")+"protocol/ai-labs/reading-213/",
    runScripts:"dangerously",
    virtualConsole:new VirtualConsole().on("jsdomError",e=>warnings.push(e)),
    beforeParse(w){
      Object.defineProperty(w,"crypto",{value:webcrypto});
      w.TextDecoder = TextDecoder;
      w.fetch=async url=>{
        calls++;
        assert.equal(url,"https://beforeword.xyz/protocol/ai-labs/reading-213/subjects.json");
        return {ok:true,arrayBuffer:async()=>Uint8Array.from(bytes).buffer};
      };
    }
  });
  const el = id=>w.document.getElementById("v-"+id);
  assert.equal(w.document.querySelectorAll("#words tbody tr").length,50);
  for (const table of w.document.querySelectorAll("#words table")) {
    for (let m=0;m<3;m++) {
      const code = table.querySelector("th[lang]").lang;
      const total = [...table.tBodies[0].rows].reduce((n,r)=>n+Number(r.cells[m+1].textContent),0);
      assert.equal(total,subjects.rows.filter(r=>r.kind==="self"&&r.lang===code).reduce((n,r)=>n+r.answers.filter(a=>a[m]===r.expected).length,0));
    }
  }
  const embedded = JSON.parse(el("reviewed").textContent);
  assert.equal(embedded.subjects,digest);
  assert.deepEqual(embedded.values,Object.fromEntries(decisions));
  assert.equal(el("later").hidden,true);
  assert.equal(calls,0);
  const show = async () => {
    if(local) {
      const input = el("file");
      Object.defineProperty(input,"files",{configurable:true,value:[new w.File([bytes],"subjects.json")]});
      input.dispatchEvent(new w.Event("change",{bubbles:true}));
    } else el("fetch").click();
    await waitFor(()=>!el("open").disabled);
    assert.equal(el("loaded").hidden,false);
  };
  const select = row=>{
    el("search").value=row.id;
    el("search").dispatchEvent(new w.Event("input",{bubbles:true}));
    assert.equal(el("step").max,"1");
  };
  await show();
  el("search").value="BeFoReWoRd";
  el("search").dispatchEvent(new w.Event("input",{bubbles:true}));
  assert.equal(Number(el("step").max),subjects.rows.filter(r=>r.text.toLowerCase().includes("beforeword")).length);
  for (const row of picks) {
    select(row);
    assert.equal(el("later").hidden,!decisions.has(row.id));
    assert.equal(el("later-value").textContent,decisions.get(row.id)??"");
    assert.equal(el("other").querySelectorAll("dd").length,4);
    assert.equal(el("mode").options.length,4);
  }
  select(picks[0]);
  // A single trailing space is legal JSON and changes the exact file.
  bytes = Buffer.concat([raw,Buffer.from(" ")]);
  await show();
  select(picks[0]);
  assert.equal(el("later").hidden,true);
  assert.equal(el("later-value").textContent,"");
  assert.equal(el("other").querySelectorAll("dd").length,4);
  assert.equal(calls,local?0:2);
  assert.deepEqual(warnings,[]);
  console.log("PASS",lang,local?"file":"site","13000 reviews, four original columns, byte mismatch hidden");
  w.close();
}
(async()=>{
  for (const lang of ["en","ru"]) for(const local of [true,false]) await check(lang,local);
})().catch(e=>{console.error(e);process.exitCode=1;});
