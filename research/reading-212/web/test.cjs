/* Kirill Shebetov · beforeword.xyz
 * node web/test.cjs DEST [summary.json]
 * DOM, markup and keyboard behavior. Width emulation does not render pixels.
 */
"use strict";
const {JSDOM, VirtualConsole} = require("jsdom");
const assert = require("node:assert/strict");
const fs = require("node:fs"), path = require("node:path");
const base = process.argv[2];
const summary = JSON.parse(fs.readFileSync(process.argv[3] || path.join(__dirname,"../summary.json")));
const cols = ["plain","v211","v212","core"];
const sizes = {read:2000,self:500,copy:3000,ops:1000,gate:1500};
const fmt = el => el.textContent.replace(/[,\s]/g,"");
const ratio = (x,y) => x+"/"+y;

async function verify(lang,width,js) {
  const html = fs.readFileSync(path.join(base,lang+".html"),"utf8");
  const errors = [];
  const options = {
    runScripts: js ? "dangerously" : undefined,
    virtualConsole: new VirtualConsole().on("jsdomError", e => errors.push(e)),
    beforeParse(w) {
      Object.defineProperty(w,"innerWidth",{value:width});
      if (width === 1280) Object.defineProperty(w.Intl,"Segmenter",{value:undefined});
    }
  };
  const {window:w} = new JSDOM(html, options);
  const d = w.document;
  const byId = id => d.getElementById(id);
  const all = query => [...d.querySelectorAll(query)];
  const ids = all("[id]").map(e=>e.id);
  assert.equal(ids.length,new Set(ids).size);
  assert.equal(d.documentElement.lang,lang);
  assert.equal(d.querySelector('meta[name="author"]').content, "Kirill Shebetov");
  assert.match(d.querySelector('meta[http-equiv="Content-Security-Policy"]').content,/connect-src 'self'/);
  assert.equal(all('script[src],iframe,form,object,img,link[rel="stylesheet"]').length,0);
  assert.equal(d.querySelectorAll("h1").length,1);
  assert.equal(d.querySelector("h1").textContent,lang==="ru"?"Попробуй выйти за пределы выученных слов.":"Can you get outside the words you learned?");
  assert.equal(w.innerWidth,width);
  assert.ok(d.querySelector('meta[name="viewport"]').content.includes("width=device-width"));
  assert.ok(d.querySelector("style").textContent.includes("@media(max-width:360px)"));
  const links = all("a").map(a=>a.getAttribute("href"));
  for (const href of links) {
    assert.ok(href.startsWith("https://") || href.startsWith("#") && byId(href.slice(1)),href);
  }
  for (const name of ["beforeword-212-study.zip","beforeword-212.zip","differences.json","summary.json","subjects.json"]) {
    assert.ok(links.includes("https://beforeword.xyz/protocol/ai-labs/reading-212/"+name));
  }
  for (const td of all("td")) assert.ok(td.dataset.label);
  assert.equal(all("table").length,7);
  assert.equal(all("#results details").length,summary.models.length);
  const totals = all("#results > table tbody tr");
  Object.entries(sizes).forEach(([family,count],i)=>{
    assert.deepEqual([...totals[i].cells].slice(1).map(fmt),
      cols.map(key=>ratio(summary.models.reduce((n,m)=>n+m[key][family],0),count*summary.models.length)));
  });
  all("#results details").forEach((det,i)=>{
    const model = summary.models[i];
    assert.equal(det.querySelector("summary").textContent,model.name);
    const rows = [...det.querySelectorAll("tbody tr")];
    Object.entries(sizes).forEach(([family,count],k)=>{
      assert.deepEqual([...rows[k].cells].slice(1).map(fmt),cols.map(key=>ratio(model[key][family],count)));
    });
    const gate = all("#gate tbody tr")[i];
    assert.deepEqual([...gate.cells].slice(1).map(fmt),cols.map(key=>ratio(model[key].invalid,750)));
  });
  assert.deepEqual(all("#prior td").map(fmt), [
    ratio(summary.old.fixed,3),ratio(summary.old.lost,2997),ratio(summary.old.copy,3000),ratio(summary.old.operations,112)
  ]);
  assert.equal(byId("v-start").hidden,!js);
  assert.equal(byId("v-loaded").hidden,true);
  assert.equal(byId("pad").hidden,!js);
  assert.equal(byId("interactive").hidden,!js);
  if (js) {
    const source = byId("source"), words = byId("words"), detail = byId("detail");
    const set = value => {
      source.value=value;
      source.dispatchEvent(new w.Event("input",{bubbles:true}));
    };
    const press = (el,key) => el.dispatchEvent(new w.KeyboardEvent("keydown",{key,bubbles:true,cancelable:true}));
    const tokens = () => [...words.querySelectorAll("button")];
    assert.equal(words.textContent,source.defaultValue);
    const value = 'beforeword,  e\u0301\u00a0é\t«Я»\nZе7 ze7 👩‍💻  ＡＢＣ  שלום  الكتاب  विज्ञान  中文。';
    set(value);
    assert.equal(words.textContent,value);
    assert.equal(tokens()[0].textContent,"beforeword");
    assert.equal(tokens()[1].textContent,",");
    assert.equal(tokens()[2].textContent,"e\u0301");
    assert.equal(tokens()[3].textContent,"é");
    assert.ok(tokens().some(t=>t.textContent==="Zе7"));
    if(width===320) assert.ok(tokens().some(t=>t.textContent==="👩‍💻"));
    for (const item of tokens()) {
      item.click();
      assert.equal(byId("picked").textContent,item.textContent);
      assert.equal(detail.hidden,false);
      assert.equal(tokens().filter(b=>b.tabIndex===0).length,1);
      assert.equal(tokens().filter(b=>b.getAttribute("aria-pressed")==="true").length,1);
    }
    const choose = (key,item)=>{
      press(d.activeElement,key);
      assert.equal(d.activeElement,item);
      assert.equal(byId("picked").textContent,item.textContent);
    };
    choose("Home",tokens()[0]);
    choose("ArrowRight",tokens()[1]);
    choose("ArrowLeft",tokens()[0]);
    choose("End",words.lastElementChild);
    set('<script>alert(1)</script><img src="unit" onerror="alert(2)">');
    assert.equal(words.querySelector("script,img"),null);
    assert.equal(words.textContent,source.value);
    assert.equal(detail.hidden,true);
    set("a\rb\r\nc");
    assert.equal(words.textContent,source.value);
    set("   \n\t");
    assert.equal(words.textContent,source.value);
    assert.equal(byId("empty").hidden,false);
    set("x".repeat(4097));
    assert.equal(words.textContent.length,4097);
    assert.equal(tokens().length,1);
    set("y ".repeat(1300));
    assert.equal(words.getAttribute("aria-busy"),"true");
    const many = "а ", last = "beforeword!";
    set(many.repeat(700)+last);
    for(let i=0;i<40 && words.getAttribute("aria-busy")==="true";i++){
      await new Promise(resolve=>w.setTimeout(resolve,0));
    }
    assert.equal(words.textContent,source.value);
    assert.ok(words.textContent.endsWith(last));
    assert.equal(words.getAttribute("aria-busy"),"false");
    byId("clear").click();
    assert.equal(words.textContent,"");
    assert.equal(source.value,"");
    assert.equal(d.activeElement,source);
    byId("reset").click();
    assert.equal(words.textContent,source.defaultValue);
    assert.equal(byId("picked").textContent,"");
  }
  assert.deepEqual(errors,[]);
  w.close();
  console.log(lang,width,js?"interactive":"static","PASS");
}

(async()=>{
  for (const lang of ["en","ru"]) for (const js of [true,false]) {
    for (const width of [320,1280]) await verify(lang,width,js);
  }
})().catch(err=>{console.error(err);process.exitCode=1;});
