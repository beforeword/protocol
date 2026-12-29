const {JSDOM,VirtualConsole}=require("jsdom"),assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path");
const rows=JSON.parse(fs.readFileSync(path.resolve(__dirname,"../cases.json"))).cases;
for(const lang of ["en","ru"]){
 const html=fs.readFileSync(path.join(process.argv[2],lang+".html"),"utf8");
 for (const js of [true,false]) {
  const issues=[],v=new VirtualConsole().on("jsdomError",e=>issues.push(e));
  const {window:w}=new JSDOM(html,{runScripts:js?"dangerously":undefined,virtualConsole:v});
  const d=w.document,el=id=>d.getElementById(id);
  assert.equal(d.documentElement.lang,lang);assert.equal(el("reader").hidden,!js);
  const ids=[...d.querySelectorAll("[id]")].map(e=>e.id);assert.equal(ids.length,new Set(ids).size);
  for(const a of d.links){
    const s=a.getAttribute("href");assert.ok(a.textContent.trim()&&s);
    assert.ok(s.startsWith('https://')||s.startsWith('#')&&el(s.slice(1)));
  }
  assert.equal(d.querySelectorAll('script[src],iframe,form').length,0);
  if(js){
   let count=0;
   assert.equal(el("entry").options.length,61);
   for(const kind of ['free','commands'])for(let m=0;m<4;m++){
    for(const [key,value]of [['category',kind],['model',String(m)]]){
      el(key).value=value;el(key).dispatchEvent(new w.Event('change'));
    }
    let list=rows.filter(r=>r.kind===kind && r.model===m);
    assert.ok(list.length>0);assert.equal(el('entry').options.length,list.length);
    for(let i=0;i<list.length;i++){
      const k=el("modelName").textContent.split(" · ")[1],row=list.find(x=>x.id===k);
      assert.ok(row);assert.equal(el("prompt").textContent,row.prompt);assert.equal(el("key").textContent,row.desired);
      assert.equal(el("was").textContent,row.actual);assert.equal(el("now").textContent,row.new[kind==='free'?'echo':'raw']);
      if(k==='en145' && row.kind==='free')assert.ok(/U\+00A0/.test(el('state').textContent));
      el('next').click();count++;
    }
    assert.equal(el("entry").selectedIndex,0);el('previous').click();assert.equal(el('entry').selectedIndex,list.length-1);
   }
   assert.equal(count,61);
  }
  assert.deepEqual(issues,[]);w.close();console.log(lang,js?"61 comparisons":"static data","PASS");
 }
}
