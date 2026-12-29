// Run with Node.js 22+ and jsdom 26.1.0 on NODE_PATH.
'use strict';
const {JSDOM,VirtualConsole}=require('jsdom');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const html=fs.readFileSync(process.argv[2],'utf8');
const source=path.resolve(__dirname,'../../../research/action-30');
const read=name=>JSON.parse(fs.readFileSync(path.join(source,name+'.json'),'utf8'));
const tasks=read('tasks'),paths=read('paths'),summary=read('summary');
assert.equal(tasks.length,1000);assert.equal(paths.length,1500);
assert(!html.includes('@RECORDS@'));assert(!/<script[^>]+src=/i.test(html));
async function exercise(lang){
 const errors=[];
 const vc=new VirtualConsole();vc.on('jsdomError',err=>errors.push(err));
 const url='https://beforeword.xyz/protocol/ai-labs/results.html'+(lang==='ru'?'#ru':'');
 const dom=new JSDOM(html,{url,runScripts:'dangerously',virtualConsole:vc,beforeParse(w){
   Object.assign(w,{Blob,Response,DecompressionStream,fetch:()=>{throw Error('Network')}});
   Object.defineProperty(w.navigator,'language',{value:lang==='ru'?'en':'ru'});
 }});
 const {window:w}=dom,d=w.document,$=id=>d.getElementById(id);
 function choose(id,value){$(id).value=value;$(id).dispatchEvent(new w.Event('change'))}
 function jump(i){$('num').value=i+1;$('navigate').dispatchEvent(new w.Event('submit',{cancelable:true}))}
 function routing(locale){
   assert.equal(d.documentElement.lang,locale);
   const links=Array.from(d.querySelectorAll('a.lab'));
   assert.equal(links.length,2);
   for(const link of links)assert.equal(link.pathname,(locale==='ru'?'/ru':'')+'/protocol/ai-labs/');
 }
 for(let n=0;n<500&&$('app').hidden;n++)await new Promise(r=>setTimeout(r,40));
 assert.equal($('app').hidden,false,$('loading').textContent+String(errors));
 routing(lang);
 assert.equal($('model').options.length,4);
 let count=0;
 for(const [kind,list] of [['paths',paths],['tasks',tasks]]){
   choose('kind',kind);assert.equal(Number($('num').max),list.length);
   for(const [i,p] of list.entries()){
     jump(i);
     assert.equal($('case').textContent.split(' ')[0],p.id);
     assert.equal($('question').textContent,p.first??p.prompt);
     assert.equal(JSON.parse($('expected').textContent),p.expected);
     assert.equal(JSON.parse($('json').textContent).id,p.id);
     if(kind==='paths')assert.equal($('follow').textContent,p.second);
     count++;
   }
   assert.equal($('next').disabled,true);jump(0);assert.equal($('prev').disabled,true);
   $('next').click();assert.equal($('num').value,'2');$('prev').click();
   if(kind==='paths'){
     const original=$('case').textContent,draft=$('draft').textContent;
     $('pair').click();assert.notEqual($('case').textContent,original);assert.equal($('draft').textContent,draft);
     $('pair').click();assert.equal($('case').textContent,original);
   }
   for(const [mi,model] of summary.models.entries()){
     choose('model',String(mi));
     assert.equal($('modes').children.length,kind==='paths'?5:3);
     for(const button of [...$('modes').children]){
       button.click();const mode=button.dataset.mode;
       const expected=summary.runs.find(e=>e.model===model&&e.mode===mode)[kind].correct;
       assert.equal(button.querySelector('b').textContent,expected+' / '+list.length);
       $('miss').click();assert.ok($('status').classList.contains('miss'));
       const row=JSON.parse($('json').textContent);
       assert.equal(row.correct,false);assert.equal(row.mode,mode);assert.equal(row.model,model);
     }
   }
 }
 const selected=$('case').textContent;
 $('lang').click();routing(lang==='ru'?'en':'ru');assert.equal($('case').textContent,selected);
 assert.equal(w.location.hash,lang==='ru'?'#en':'#ru');
 w.location.hash=lang;await new Promise(r=>setTimeout(r,25));routing(lang);
 assert.deepEqual(errors,[]);dom.window.close();
 console.log('PASS',lang,count,'cases, four models, all conditions, errors, pairs, language and links');
}
(async()=>{await exercise('en');await exercise('ru')})().catch(e=>{console.error(e);process.exitCode=1});
