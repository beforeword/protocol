// Optional DOM tests. Supply jsdom 26.1.0 externally.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {JSDOM,VirtualConsole}=require('jsdom');
const load=name=>fs.readFileSync(path.join(__dirname,name),'utf8');
const data=JSON.parse(load('audit.json')),html=load('cases.html');
const pause=()=>new Promise(r=>setTimeout(r,50));
async function check(lang){
 const issues=[],vc=new VirtualConsole();vc.on('jsdomError',e=>issues.push(e));
 const dom=new JSDOM(html,{url:'https://beforeword.xyz/protocol/ai-labs/cases.html'+(lang==='ru'?'#ru':''),
   runScripts:'dangerously',virtualConsole:vc,beforeParse(w){w.TextEncoder=TextEncoder;w.fetch=()=>{throw Error('network')}}});
 const {window:w}=dom,d=w.document,$=id=>d.getElementById(id);
 const select=(id,value)=>{$(id).value=value;$(id).dispatchEvent(new w.Event('change'))};
 const routes=locale=>{
   assert.equal(d.documentElement.lang,locale);
   for(const a of d.querySelectorAll('.labs'))assert.equal(a.pathname,(locale==='ru'?'/ru':'')+'/protocol/ai-labs/');
   for(const a of d.querySelectorAll('.results'))assert.equal(a.pathname+a.hash,'/protocol/ai-labs/results.html'+(locale==='ru'?'#ru':''));
 };
 assert.deepEqual(issues,[]);routes(lang);assert.equal($('pick').options.length,589);
 for(const c of data.cases){
   select('pick',c.key);
   assert.equal($('source').textContent,c.source);assert.equal($('draft').textContent,c.draft);
   assert.equal($('target').textContent,c.target);assert.equal(JSON.parse($('evidence').textContent).decision,c.decision);
   assert.equal(JSON.parse($('local').textContent).output,c.target);
   assert.ok($('unicode').textContent.includes('U+00E9'));
   assert.equal($('draft').querySelectorAll('mark').length+$('target').querySelectorAll('mark').length>0,c.shape!=='exact');
 }
 await pause();
 $('reset').click();let initial=$('pick').value;
 $('next').click();const second=$('pick').value;
 assert.notEqual(initial,second);assert.ok(w.location.hash.includes('case='+second));
 $('prev').click();await pause();assert.equal($('pick').value,initial);
 w.history.back();await pause();assert.equal($('pick').value,second);
 w.history.forward();await pause();assert.equal($('pick').value,initial);
 for(const [k,rows] of [['t',data.breakdown.tags],['s',data.breakdown.shapes]]){
   for(const [name,count] of Object.entries(rows)){select(k,name);assert.equal($('pick').options.length,count)}
   select(k,'');
 }
 for(const [mi,row] of data.models.entries()){
   select('m',String(mi));assert.equal($('pick').options.length,row.breakdown.n);
 }
 select('m','');select('d','HALT');assert.equal($('pick').options.length,114);
 select('s','other');assert.equal($('pick').options.length,6);
 select('t','newline');assert.equal($('card').hidden,true);assert.equal($('next').disabled,true);
 $('reset').click();select('d','RESUME');assert.equal($('pick').options.length,475);
 select('t','newline');assert.equal($('pick').options.length,1);assert.match($('unicode').textContent,/U\+000A/);
 const key=$('pick').value;$('lang').click();assert.equal($('pick').value,key);routes(lang==='ru'?'en':'ru');
 await pause();assert.deepEqual(issues,[]);dom.window.close();
 console.log('PASS',lang,'589 exact string pairs, markers, Unicode, filters, history, language and links');
}
(async()=>{await check('en');await check('ru')})().catch(e=>{console.error(e);process.exitCode=1});
