'use strict';
const assert=require('node:assert/strict');
const {readFileSync,mkdirSync,mkdtempSync,rmSync,writeFileSync}=require('node:fs');
const {execFileSync,spawnSync}=require('node:child_process');
const {join,resolve,dirname}=require('node:path');
const {tmpdir}=require('node:os');
const {JSDOM,VirtualConsole}=require('jsdom');
if(!process.argv[2])throw Error('Pass summary.json and optionally the directory with built HTML');
const source=resolve(process.argv[2]),data=JSON.parse(readFileSync(source));
const follow=JSON.parse(readFileSync(join(dirname(source),'fields','summary.json')));
const confirmed=JSON.parse(readFileSync(join(dirname(source),'confirmed','summary.json')));
const tmp=mkdtempSync(join(tmpdir(),'bound-')),args=['-IB',join(__dirname,'build.py')];
const lab=lang=>'https://beforeword.xyz/'+(lang==='ru'?'ru/':'')+'protocol/ai-labs/';
const base='https://github.com/beforeword/protocol/blob/main/research/action-36/';
const numeric=el=>Number(el.textContent.replace(/[\s,]/gu,''));
function check(lang,alt){
 const raw=readFileSync(join(tmp,lang+'.html'),'utf8');
 if(process.argv[3])assert.equal(raw,readFileSync(join(process.argv[3],lang+'.html'),'utf8'));
 assert.doesNotMatch(raw,/@@[A-Z_]+@@|fetch\(|<script[^>]*src=/);
 const errors=[],virtualConsole=new VirtualConsole().on('jsdomError',e=>errors.push(e.message));
 const {window:w}=new JSDOM(raw,{runScripts:'dangerously',virtualConsole});
 const d=w.document,$=s=>d.querySelector(s),all=s=>[...d.querySelectorAll(s)];
 assert.equal(d.documentElement.lang,lang);
 assert.equal($('link[rel=canonical]').href,lab(lang)+'decisions-4/');
 assert.equal($('header a[hreflang]').href,lab(alt)+'decisions-4/');
 assert.equal($('a[download]').href,lab('en')+'decisions-4/beforeword-bound.zip');
 const links=all('a').map(a=>a.href);
 for(const href of [lab(lang)+'operations/',base.replace('/blob/','/tree/'),...['measure.py','score.py','summary.json','plan.md','audit/summary.json','fields/plan.md','fields/summary.json','fields/measure.py','confirmed/summary.json','confirmed/plan.md','confirmed/measure.py'].map(k=>base+k)])assert.ok(links.includes(href),href);
 for(const a of all('a[href^="#"]'))assert.ok(d.getElementById(a.hash.slice(1)));
 assert.equal(all('[data-profile]').length,14);
 assert.equal(new Set(all('[data-profile]').map(e=>e.dataset.profile)).size,14);
 for(const n of [156200,42200,53200,49800])assert.ok($('#data').textContent.replace(/[,\s]/gu,'').includes(String(n)));
 for(const el of all('[data-profile]')){
   const key=el.dataset.profile,bytes=readFileSync(join(__dirname,'..',key));
   assert.equal(el.querySelector('pre').textContent,bytes.toString());
   assert.equal(el.querySelector('a').href,base+key);
   assert.deepEqual(Buffer.from(el.querySelector('a[download]').href.split(',')[1],'base64'),bytes);
 }
 const line=$('.example code').textContent;
 assert.equal(line,'Sheet 702 [unit STOP] tail.');
 assert.deepEqual(JSON.parse($('[data-example=fields]').textContent),line.split(/[\[\]]/).sort());
 assert.equal(new Set(all('[data-profile] a[download]').map(a=>a.download)).size,14);
 assert.match($('.principle').textContent,/beforeword/);
 assert.equal($('.principle').compareDocumentPosition($('#selector'))&4,4);
 const select=$('#compare');
 assert.equal(select.options.length,5);assert.equal($('#selector').hidden,false);
 for(const [i,m] of ['all',...data.models].entries()){
   select.selectedIndex=i;select.dispatchEvent(new w.Event('change'));
   const [a,...rest]=all('article:not([hidden])');assert.equal(rest.length,0);assert.equal(a.dataset.scope,String(i));
   const [pub,repeat,fresh]=['open','repeat','fresh'].map(mode=>data.runs.find(r=>r.model===m&&r.mode===mode));
   const series=[pub,repeat,fresh],branches=['draft','framed'],n=i?750:3000;
   assert.equal(a.querySelector('table').dataset.view,'confirmed-history');
   assert.deepEqual([...a.querySelectorAll('[data-trial]')].map(el=>el.dataset.trial),['confirmed','field']);
   const extra=[];
   for(const [kind,study] of [['confirmed',confirmed],['field',follow]]){
     const [fo,fr,fp,ff]=['open','repeat','previous','fresh'].map(mode=>study.runs.find(r=>r.model===m&&r.mode===mode));
     const section=a.querySelector('section[data-trial="'+kind+'"]');
     const fieldChecks=[...section.querySelectorAll('[data-'+kind+'-check]')];
     assert.equal(fieldChecks.length,!i||/llama/i.test(m)?3:0);
     for(const e of fieldChecks)assert.equal(e.textContent,study.llama[e.getAttribute('data-'+kind+'-check')]?(lang==='ru'?'Да':'Yes'):(lang==='ru'?'Нет':'No'));
     const ratio=el=>el.textContent.replace(/[\s,]/gu,'').split('/').map(Number);
     assert.deepEqual(ratio(section.querySelector('[data-'+kind+'-tasks]')),[ff.tasks,i?1000:4000]);
     const correct=i?100:400;
     const expected={exact:[ff.exact,n],withheld:[n-ff.released,n],errors:[correct-fo.control_correct,correct]};
     const cards=section.querySelectorAll('[data-result]');
     assert.equal(cards.length,3);
     for(const el of cards)assert.deepEqual(ratio(el),expected[el.dataset.result]);
     const changes={fixed:fo.fixed,remaining:n-pub.draft.released-fo.fixed,new:fo.new,control_fixed:fp.control_fixed,
       control_remaining:correct-fresh.control_correct-fp.control_fixed,control_new:fp.control_new};
     extra.push(
       [kind+'-history',2,key=>[fo[key]]],
       [kind+'-changes',6,key=>[changes[key]]],
       [kind+'-series',9,key=>[fo,fr,fp,ff].map(row=>key==='withheld'?n-row.released:row[key])],
       [kind+'-controls',2,key=>[fo,fp,ff].map(r=>key==='errors'?correct-r.control_correct:r[key])]);
   }
   const prev=data.previous.find(r=>r.model===m);
   const cards={llama:[Number(Object.values(data.llama).every(v=>v===true)),1],controls:[pub.control_fixed,prev.controls],literal:[pub.draft.fixed,prev.literal]};
   for(const el of a.querySelectorAll('[data-main]')){
     const expected=cards[el.dataset.main];
     if(expected[1])assert.deepEqual(el.textContent.replace(/[\s,]/gu,'').split('/').map(Number),expected);
   }
   const checks=[...a.querySelectorAll('[data-check]')];
   assert.equal(checks.length,!i||/llama/i.test(m)?4:0);
   for(const e of checks)assert.equal(e.textContent,data.llama[e.dataset.check]?(lang==='ru'?'Да':'Yes'):(lang==='ru'?'Нет':'No'));
   assert.deepEqual(a.querySelector('[data-tasks]').textContent.replace(/[\s,]/gu,'').split('/').map(Number),[fresh.tasks,i?1000:4000]);
   const value=(r,b,key)=>key==='withheld'?n-r[b].released:r[b][key];
   for(const [view,nrows,lookup] of [
      ...extra,
      ['public',4,key=>branches.map(b=>value(pub,b,key))],
      ['controls',2,key=>[pub,fresh].map(r=>key==='errors'?(i?100:400)-r.control_correct:r[key])],
      ['transitions',2,key=>[pub[key]]],
      ['decisions',4,key=>series.map(r=>r[key])],
      ...branches.map(b=>[b,5,key=>series.map(r=>value(r,b,key))])
   ]){
     const rows=a.querySelectorAll('table[data-view="'+view+'"] tr[data-key]');
     assert.equal(rows.length,nrows);
     for(const tr of rows)assert.deepEqual([...tr.querySelectorAll('td')].map(numeric),lookup(tr.dataset.key));
   }
 }
 assert.deepEqual(errors,[]);w.close();
 const fallback=new JSDOM(raw);
 assert.equal(fallback.window.document.querySelectorAll('article:not([hidden])').length,5);
 fallback.window.close();
}
try{
 execFileSync('python3',[...args,source,tmp]);
 check('en','ru');check('ru','en');
 for(const mutate of [d=>d.completions++,d=>d.runs.pop(),d=>d.llama.draft=1,
   d=>d.runs.find(r=>r.mode==='open').draft.fixed++,d=>d.runs.find(r=>r.mode==='fresh').tasks++,
   d=>d.previous[0].controls++,d=>d.runs[0].framed.exact=-1,d=>d.runs[0].halt=true]){
    const invalid=structuredClone(data);mutate(invalid);const path=join(tmp,'bad.json');
    writeFileSync(path,JSON.stringify(invalid));const r=spawnSync('python3',[...args,path,tmp],{encoding:'utf8'});
    assert.equal(r.status,1);assert.match(r.stderr,/ValueError:/);
 }
 const good=join(tmp,'main.json');
 writeFileSync(good,JSON.stringify(data));
 for(const [folder,study] of [['fields',follow],['confirmed',confirmed]]){
 const sub=join(tmp,folder);
 mkdirSync(sub);
 for(const mutate of [d=>d.completions--,d=>d.runs.pop(),d=>d.llama.exact=1,
   d=>d.runs.find(r=>r.mode==='open').fixed++,d=>d.runs.find(r=>r.mode==='previous').control_new++,d=>d.runs[0].invalid=true]){
    const invalid=structuredClone(study);mutate(invalid);writeFileSync(join(sub,'summary.json'),JSON.stringify(invalid));
    const r=spawnSync('python3',[...args,good,tmp],{encoding:'utf8'});
    assert.equal(r.status,1);assert.match(r.stderr,/ValueError:/);
 }
 writeFileSync(join(sub,'summary.json'),JSON.stringify(study));
 }
 console.log('Passed EN/RU × 5 scopes, 14 tables per scope, three Llama checks, 14 exact downloads, links, no-script layout and 20 invalid inputs.');
} finally {rmSync(tmp,{recursive:true,force:true});}
