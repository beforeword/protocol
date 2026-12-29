'use strict';
const assert=require('node:assert/strict');
const {readFileSync,mkdtempSync,rmSync,writeFileSync}=require('node:fs');
const {execFileSync,spawnSync}=require('node:child_process');
const {join,resolve}=require('node:path');
const {tmpdir}=require('node:os');
const {JSDOM,VirtualConsole}=require('jsdom');
if(!process.argv[2])throw Error('Pass summary.json and optionally the directory with built HTML');
const src=resolve(process.argv[2]),data=JSON.parse(readFileSync(src));
const tmp=mkdtempSync(join(tmpdir(),'decision5-')),args=['-IB',join(__dirname,'build.py')];
const protocol=lang=>'https://beforeword.xyz/'+(lang==='ru'?'ru/':'')+'protocol/';
const lab=lang=>protocol(lang)+'ai-labs/';
const base='https://github.com/beforeword/protocol/blob/main/research/action-39/';
const modes=['open','repeat','previous','latest','fresh'];
const toNumber=text=>Number(text.replace(/[\s,]/gu,''));
const ratio=el=>el.textContent.split('/').map(toNumber);
const llama=data.models.find(name=>name.includes('Llama'));
const selectRows=(model,mode)=>data.runs.filter(r=>(model==='all'||r.model===model)&&r.mode===mode);
const sum=(model,mode,key)=>selectRows(model,mode).reduce((s,r)=>s+r[key],0);
function check(lang,alt){
 const raw=readFileSync(join(tmp,lang+'.html'),'utf8');
 if(process.argv[3])assert.equal(raw,readFileSync(join(process.argv[3],lang+'.html'),'utf8'));
 assert.doesNotMatch(raw,/@@[A-Z0-9_]+@@|fetch\(|<script[^>]*\ssrc=/);
 const errors=[],virtualConsole=new VirtualConsole().on('jsdomError',e=>errors.push(e.message));
 const {window:w}=new JSDOM(raw,{runScripts:'dangerously',virtualConsole});
 const d=w.document,$=s=>d.querySelector(s),all=s=>[...d.querySelectorAll(s)];
 assert.equal(d.documentElement.lang,lang);
 assert.equal($('link[rel=canonical]').href,lab(lang)+'decisions-5/');
 assert.equal($('header a[hreflang]').href,lab(alt)+'decisions-5/');
 assert.equal($('a.btn[download]').href,lab('en')+'decisions-5/beforeword-bound.zip');
 const links=all('a').map(a=>a.href);
 for(const href of [protocol(lang)+'#learned-words',lab(lang)+'decisions-4/',base.replace('/blob/','/tree/'),
  ...['score.py','summary.json','plan.md','dev/plan.md','dev/second.md','dev/second.json','examples.json'].map(k=>base+k)])
   assert.ok(links.includes(href),href);
 for(const a of all('a[href^="#"]'))assert.ok(d.getElementById(a.hash.slice(1)));
 const prose=all('#bytes-and-accuracy p strong, #follow-up p strong');
 assert.ok(prose.length>=3);
 for(const el of prose) assert.equal(w.getComputedStyle(el).whiteSpace,'normal');
 assert.equal(all('#choices li').length,9);
 assert.equal(all('#bytes-and-accuracy tbody tr').length,3);
 assert.equal(all('[data-profile]').length,2);
 for(const profile of all('[data-profile]')){
   const key=profile.dataset.profile,bytes=readFileSync(join(__dirname,'..',key));
   assert.equal(profile.querySelector('pre').textContent,bytes.toString());
   assert.equal(profile.querySelector('a').href,base+key);
   assert.deepEqual(Buffer.from(profile.querySelector('a[download]').href.split(',')[1],'base64'),bytes);
 }
 assert.equal($('a.prior').href,lab(lang)+'decisions-4/');
 const covered=$('#data').textContent.replace(/[,\s]/gu,'');
 for(const n of [69160,14160,55000])assert.ok(covered.includes(String(n)));
 const sample=JSON.parse(readFileSync(join(__dirname,'..','examples.json'))).examples.find(pair=>pair[1]==='EXTRACT')[0];
 assert.equal($('[data-example="4"]').textContent,sample);
 assert.equal($('[data-example="5"]').textContent,'Classify this request: '+sample);
 assert.equal($('.change mark').textContent,'Classify this request: ');
 assert.match($('.principle').textContent,/beforeword/);
 assert.deepEqual(ratio($('[data-metric=llama]')),[modes.slice(1,4).reduce((s,k)=>s+sum(llama,k,'fixed'),0),144]);
 assert.deepEqual(ratio($('[data-metric=latest]')),[sum(llama,'latest','control_fixed'),5]);
 assert.deepEqual(ratio($('[data-metric=resume]')),[data.runs.reduce((s,r)=>s+r.false_resume,0),15000]);
 const hero=$('#headline').innerHTML,select=$('#compare');
 assert.equal(select.options.length,5);assert.equal($('#selector').hidden,false);
 for(const [i,m] of ['all',...data.models].entries()){
   select.selectedIndex=i;select.dispatchEvent(new w.Event('change'));
   const [a,...others]=all('article:not([hidden])');assert.equal(others.length,0);
   assert.equal(a.dataset.scope,String(i));assert.equal($('#headline').innerHTML,hero);
   const k=i?1:4,n=750*k;
   assert.deepEqual(ratio(a.querySelector('[data-tasks]')),[sum(m,'fresh','tasks'),1000*k]);
   function inspect(view,count,expected){
     const rows=a.querySelectorAll('table[data-view="'+view+'"] tr[data-key]');
     assert.equal(rows.length,count);
     assert.equal(new Set([...rows].map(row=>row.dataset.key)).size,count);
     for(const row of rows)assert.deepEqual([...row.querySelectorAll('td')].map(e=>toNumber(e.textContent)),expected(row.dataset.key));
   }
   inspect('classes',4,key=>['baseline_blind_by_class','blind_by_class'].map(prop=>
     selectRows(m,'fresh').reduce((s,r)=>s+r[prop][key],0)));
   inspect('new',2,key=>[sum(m,'fresh','baseline_'+key),sum(m,'fresh',key)]);
   inspect('paths',11,key=>modes.map(mode=>key==='missed'?n-sum(m,mode,'released'):sum(m,mode,key)));
   for(const control of [false,true]){
     const source=control?['open','previous','latest']:modes.slice(0,4),prefix=control?'control_':'';
     const counts=source.map(mode=>{
       const errors=(control?100*k:n)-sum(m,mode,control?'control_correct':'operation');
       const fixed=sum(m,mode,prefix+'fixed'),added=sum(m,mode,prefix+'new');
       return {new:added,fixed,errors,remaining:errors-added,prior:errors-added+fixed};
     });
     inspect(control?'controls':'retest',5,key=>counts.map(row=>row[key]));
   }
 }
 assert.deepEqual(errors,[]);w.close();
 const fallback=new JSDOM(raw);
 assert.equal(fallback.window.document.querySelectorAll('article:not([hidden])').length,5);
 fallback.window.close();
}
try{
 execFileSync('python3',[...args,src,tmp]);
 check('en','ru');check('ru','en');
 const row=(d,k)=>d.runs.find(r=>r.mode===k);
 for(const mutate of [d=>d.runs.pop(),d=>d.models.pop(),d=>d.runs.push(d.runs[0]),
    d=>row(d,'latest').new++,d=>row(d,'open').control_fixed++,d=>row(d,'fresh').baseline_operation=751,
    d=>row(d,'fresh').blind_correct=121,d=>row(d,'fresh').tasks=true,d=>row(d,'repeat').operation_halt=751,
    d=>d.runs[0].beforeword_exact=751,d=>d.runs[0].repeats=1501,d=>d.runs[0].prohibited=-1,
    d=>row(d,'fresh').blind_by_class.EXTRACT++,d=>row(d,'fresh').baseline_blind_by_class.HALT=31,
    d=>delete row(d,'fresh').blind_by_class.REVERSE]){
    const invalid=structuredClone(data);mutate(invalid);
    const file=join(tmp,'invalid.json');writeFileSync(file,JSON.stringify(invalid));
    const r=spawnSync('python3',[...args,file,tmp],{encoding:'utf8'});
    assert.equal(r.status,1);assert.match(r.stderr,/ValueError:/);
 }
 console.log('Passed EN/RU × 5 scopes, 144 and 5 Llama checks, 120 requests, five paired sets, both instructions, links, no-script fallback and 15 negative tests.');
}finally{rmSync(tmp,{recursive:true,force:true});}
