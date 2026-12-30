/* Kirill Shebetov · beforeword.xyz · synthetic browser checks from test.py */
"use strict";
const {JSDOM,VirtualConsole} = require("jsdom");
const fs = require("node:fs"), path = require("node:path");
const assert = require("node:assert/strict"), {webcrypto} = require("node:crypto");
const dir = process.argv[2];
const contents = name => fs.readFileSync(path.join(dir,name));
const data = contents("reading.json");
const total = JSON.parse(data.toString()).unseen.length;
const reports = JSON.parse(contents("summary.json").toString());
const part = "protocol/ai-labs/reading-213/order/";
const site = "https://beforeword.xyz/";
async function until(fn) {
  for(let i=0;i<400;i++) {
    if (fn()) return;
    await new Promise(ok => setTimeout(ok,10));
  }
  throw Error("Browser check timed out");
}

async function run(lang,mode) {
  const location = {
    site:site+(lang==="ru"?"ru/":"")+part+"?test=omit#explore",
    space:"https://example.test/app/index.html?test=omit#explore",
    file:"file:///report/"+lang+".html"
  }[mode];
  const calls = [], errors = [];
  let payload = data;
  const dom = new JSDOM(contents(lang+".html").toString(), {
    runScripts:"dangerously",url:location,
    virtualConsole:new VirtualConsole().on("jsdomError",e=>errors.push(String(e))),
    beforeParse(w) {

      w.TextDecoder = TextDecoder;
      w.fetch = async (url,opts) => {
        calls.push(url);
        assert.equal(opts.mode,"same-origin");
        assert.equal(opts.credentials,"omit");
        assert.equal(opts.referrerPolicy,"no-referrer");
        return {ok:true,arrayBuffer:async()=>Uint8Array.from(payload).buffer};
      };
      // jsdom FileReader returns an ArrayBuffer from a separate realm.
      // Node Web Crypto can only consume values from the main realm.
      Object.defineProperty(w,"crypto",{value:{subtle:{
        digest:async (name,buffer)=>webcrypto.subtle.digest(name,Uint8Array.from(new w.Uint8Array(buffer)))
      }}});
    }
  });
  const w = dom.window, doc = w.document;
  const id = k=>doc.getElementById(k);
  const type = (key, value) => {
    id(key).value=value;
    id(key).dispatchEvent(new w.Event(key==="query"?"input":"change",{bubbles:true}));
  };
  assert.equal(doc.documentElement.lang,lang);
  assert.equal(doc.querySelector('link[rel="canonical"]').href,site+(lang==="ru"?"ru/":"")+part);
  assert.equal(doc.querySelectorAll("#pair .side").length,0);
  assert.equal(doc.querySelectorAll("#blind > table").length,3);
  assert.deepEqual([...doc.querySelectorAll("#blind > table")].map(t=>t.tBodies[0].rows.length),[3,4,2]);
  assert.ok(doc.querySelector("#blind .impact span").textContent.startsWith("−"));
  assert.equal(id("blind").nextElementSibling.id,"correction");
  assert.equal(id("correction").nextElementSibling.id,"unseen");
  const correction = id("correction").textContent.replace(/[\s,]/g,"");
  for(const n of ["1860","48000","4140"])
    assert.ok(correction.includes(n),n);
  const measure=id("measurement");
  assert.equal(id("historical").nextElementSibling,measure);
  assert.equal(measure.querySelector("a").href,
    "https://github.com/beforeword/protocol/blob/main/research/reading-213/transfer/measurement.md");
  const compact = v => v.textContent.replace(/[\s,]/g,"");
  for(const n of ["222400","121600","52800","16000","48000","5400"])
    assert.ok(compact(measure).includes(n),n);
  const rows=[...measure.querySelectorAll("table.measurement tbody tr")];
  assert.equal(rows.length,6);
  for (const [i,section] of ["blind","unseen","historical"].entries()) {
    const {initial,all,order} = reports[section];
    const values = row => [...row.cells].slice(2).map(cell=>Number(compact(cell)));
    assert.equal(rows[i*2].cells[0].textContent,id(section).querySelector("h2").textContent);
    assert.deepEqual(values(rows[i*2]),[initial.n,initial.correct,initial.paired,initial.unusable_margin]);
    assert.deepEqual(values(rows[i*2+1]),[all.n,all.correct[0],all.correct[2],order.unusable_margin]);
  }
  assert.equal(doc.querySelector("#blind a").href,site+part+"blind.json");
  assert.deepEqual([...id("cohort").options].map(o=>o.value),["unseen","historical"]);
  assert.equal(doc.querySelectorAll("i").length,0);
  for (const el of doc.links) {
    const href=el.getAttribute("href");
    assert.ok(href.startsWith("https://")||href.startsWith("#")&&id(href.slice(1)));
  }
  assert.equal(id("letter").textContent,"A");
  const a=id("first").textContent,b=id("second").textContent;
  id("swap").click();
  assert.equal(id("first").textContent,b);
  assert.equal(id("second").textContent,a);
  assert.equal(id("letter").textContent,"B");
  id("swap").click();
  assert.equal(id("first").textContent,a);
  assert.equal(calls.length,0);
  assert.equal(id("load").hidden,mode==="file");
  const load=async()=>{
    if(mode==="file") {
      const file=new w.File([payload],"reading.json");
      Object.defineProperty(id("local"),"files",{value:[file],configurable:true});
      id("local").dispatchEvent(new w.Event("change"));
    } else id("load").click();
    await until(()=>!id("pick").disabled);
  };
  await load();
  assert.deepEqual(errors,[]);
  assert.equal(id("panel").hidden,false,id("load-note").textContent);
  assert.deepEqual(calls,mode==="file"?[]:[mode==="site"?site+part+"reading.json":"https://example.test/app/reading.json"]);
  assert.equal(id("position").max,String(total));
  assert.equal(doc.querySelectorAll(".side").length,2);
  assert.ok(doc.querySelector(".side pre").textContent.includes("<svg"));
  assert.equal(doc.querySelector(".side svg"),null);
  assert.match(doc.querySelector(".side h4").textContent,/u-0-0-0/);
  assert.match(doc.querySelector(".side:last-child h4").textContent,/u-0-0-1/);
  assert.ok(id("prev").disabled);
  id("next").click();
  assert.equal(id("position").value,"2");
  id("prev").click();
  assert.equal(id("position").value,"1");
  id("position").value=String(total);
  id("jump").dispatchEvent(new w.Event("submit",{cancelable:true}));
  assert.ok(id("next").disabled);
  type("effect","gain");
  assert.equal(id("position").max,String(total/4));
  type("effect","loss");
  assert.equal(id("position").max,String(total/4));
  type("language","en");
  assert.ok(id("browse").hidden);
  assert.equal(id("pair").childElementCount,0);
  type("language","ru");
  type("model","1");
  type("effect","missing");
  assert.equal(id("position").max,String(total/2));
  type("family","f1");
  assert.equal(id("position").max,String(total/4));
  id("reset").click();
  type("cohort","historical");
  assert.match(id("record-id").textContent,/h-0-0-0/);
  type("query","H-0-0-1");
  assert.equal(id("position").max,"1");
  assert.match(id("record-id").textContent,/h-0-0-1/);
  type("query","What colour");
  assert.equal(id("position").max,String(total));
  assert.equal(calls.length,mode==="file"?0:1);
  payload=Buffer.from(data);
  const red=payload.indexOf("red");
  assert.ok(red>0);
  payload[red]=82;
  assert.doesNotThrow(()=>JSON.parse(payload.toString()));
  await load();
  assert.equal(id("load-note").getAttribute("role"),"alert");
  assert.ok(id("panel").hidden);
  assert.equal(id("pair").childElementCount,0);
  payload=data;
  await load();
  assert.equal(id("panel").hidden,false);
  assert.deepEqual(errors,[]);
  w.close();
  console.log("PASS",lang,mode,total*2,"synthetic tasks, mirrors, filters and integrity");
}
(async()=>{
  for (const lang of ["en","ru"]) for (const mode of ["site","space","file"])
    await run(lang,mode);
})().catch(err=>{console.error(err);process.exitCode=1});
