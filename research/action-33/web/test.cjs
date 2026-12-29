'use strict';
const assert=require('node:assert/strict');
const {readFileSync, mkdirSync, mkdtempSync, rmSync, writeFileSync}=require('node:fs');
const {execFileSync,spawnSync}=require('node:child_process');
const {join,resolve,dirname}=require('node:path');
const {tmpdir}=require('node:os');
const {JSDOM,VirtualConsole}=require('jsdom');
if(!process.argv[2])throw Error('Pass a public or synthetic summary file');
const src=resolve(process.argv[2]),tmp=mkdtempSync(join(tmpdir(),'ops-'));
const data=JSON.parse(readFileSync(src));
const second=JSON.parse(readFileSync(join(dirname(src),'fields/summary.json')));
const third=JSON.parse(readFileSync(join(dirname(src),'combined/summary.json')));
const labels=['EXTRACT','REVERSE','REPLACE','HALT'];
const publicFolder=join(dirname(src),'combined');
const publicLogs=third.models.map((_,i)=>readFileSync(join(publicFolder,'logs','m'+i+'-open.jsonl')));
const manifest=JSON.parse(readFileSync(join(publicFolder,'responses.json')));
const digest=bytes=>require('node:crypto').createHash('sha256').update(bytes).digest('hex');
const replies=publicLogs.map((bytes,i)=>{
 assert.equal(digest(bytes),manifest.logs['m'+i+'-open.jsonl']);
 const rows=bytes.toString('utf8').trimEnd().split('\n').map(r=>JSON.parse(r)).filter(r=>r[0]==='control');
 assert.equal(rows.length,100);return rows;
});
const fields='https://github.com/beforeword/protocol/tree/main/research/action-33/fields';
const old=JSON.parse(readFileSync(join(__dirname,'../../action-32/summary.json')));
const audit=JSON.parse(readFileSync(join(__dirname,'../audit/summary.json')));
const args=['-IB',join(__dirname,'build.py')];
const root='https://beforeword.xyz/',ops=root+'protocol/ai-labs/operations/';
const url=lang=>root+(lang==='ru'?'ru/':'')+'protocol/';
const number=el=>Number(el.textContent.replace(/[,\s]/gu,''));
function check(lang,other) {
 const raw=readFileSync(join(tmp,lang+'.html'),'utf8');
 if(process.argv[3])assert.equal(readFileSync(join(process.argv[3],lang+'.html'),'utf8'),raw);
 assert.doesNotMatch(raw,/@@\w+@@|fetch\(|<script[^>]+src=/);
 const errors=[],virtualConsole=new VirtualConsole().on('jsdomError',e=>errors.push(e.message));
 const home=url(lang)+'ai-labs/operations/';
 const {window:w}=new JSDOM(raw,{runScripts:'dangerously',virtualConsole,url:home});
 const d=w.document,$=s=>d.querySelector(s),many=s=>[...d.querySelectorAll(s)];
 assert.equal(d.documentElement.lang,lang);
 assert.equal($('link[rel=canonical]').href,home);
 assert.equal($('header a[hreflang]').href,url(other)+'ai-labs/operations/');
 assert.equal($('a.btn[download]').href,ops+'beforeword-operations.zip');
 const links=many('a').map(e=>e.href);
 const combined=fields.replace(/fields$/,'combined'),base=fields.replace('/tree/','/blob/').replace(/fields$/,'');
 assert.deepEqual(many('#combined-profiles a').map(e=>e.href),['en/operation.txt','fields/check.txt','ru/operation.txt','fields/check-ru.txt'].map(s=>base+s));
 for(const target of ['https://github.com/beforeword/protocol/blob/main/integrations/decision/operation/scope.mjs',fields,combined,base+'combined/summary.json',base+'fields/summary.json',...['check','operation','check-ru','operation-ru'].map(stem=>fields.replace('/tree/','/blob/')+'/'+stem+'.txt'),home+'cases.html',url(lang)+'#reg-core',url(lang)+'ai-labs/decisions/',url(other)+'ai-labs/decisions/',
     ...['summary.json','changes.json','acceptance.json'].map(n=>ops+n)])
   assert.ok(links.includes(target),target);
 assert.doesNotMatch($('main').textContent,/action-3[0-9]|wave[- ]\d/i);
 for(const a of many('a[href^="#"]'))assert.ok(d.getElementById(a.hash.slice(1)));
 assert.equal(many('[data-profile]').length,10);
 for(const profile of many('[data-profile]')){
   const key=profile.dataset.profile,bytes=readFileSync(join(__dirname,'..',key));
   assert.equal(profile.querySelector('pre').textContent,bytes.toString('utf8'));
   assert.deepEqual(Buffer.from(profile.querySelector('a[download]').href.split(',')[1],'base64'),bytes);
   assert.equal(profile.querySelector('a').href,'https://github.com/beforeword/protocol/blob/main/research/action-33/'+key);
 }
 const local=$('#local').outerHTML,select=$('#compare');
 assert.equal(select.options.length,5);
 for(const [i,m] of ['all',...data.models].entries()){
   select.selectedIndex=i;select.dispatchEvent(new w.Event('change'));
   const [a,...extra]=many('article:not([hidden])');
   assert.equal(extra.length,0);assert.equal(a.dataset.scope,String(i));
   assert.equal(a.querySelectorAll('ol li').length,9);
   const first=a.querySelector('details');assert.equal(first.open,!!i);first.open=true;
   const auditRow=i?audit.models.find(r=>r.model===m):audit.totals;
   const row=mode=>data.runs.find(r=>r.model===m&&r.mode===mode);
   const follow=mode=>second.runs.find(r=>r.model===m&&r.mode===mode);
   const latest=mode=>third.runs.find(r=>r.model===m&&r.mode===mode);
   assert.equal(a.querySelector('table').dataset.view,'combined');
   assert.deepEqual([...a.querySelectorAll('[data-trial]')].map(e=>e.dataset.trial),['combined','fields','original']);
   const content=a.textContent.replace(/[,\s]/gu,'');
   assert.ok(content.indexOf('31400')>=0&&content.lastIndexOf('31400')>content.indexOf('31400')&&content.indexOf('57400')>content.lastIndexOf('31400'));
   for(const [view,colRows,count] of [
    ['combined',['fresh','repeat','open'].map(latest),15],
    ['combined-compare-repeat',[follow('fresh'),latest('repeat')],9],
    ['combined-compare-open',[follow('open'),latest('open')],9],
    ['combined-changes',[second.changes.find(r=>r.model===m),third.changes.find(r=>r.model===m)],4],
    ['fields',['fresh','repeat','open'].map(follow),15],
    ['compare-selected',[row('selected'),follow('repeat')],9],
    ['compare-public',[row('public'),follow('open')],9],
    ['field-changes',[data.changes.find(r=>r.model===m&&r.mode==='public'),second.changes.find(r=>r.model===m)],4]
   ]){
      const trs=a.querySelectorAll('table[data-view="'+view+'"] tr[data-key]');
      assert.equal(trs.length,count);
      assert.equal(new Set([...trs].map(tr=>tr.dataset.key)).size,count);
      for(const tr of trs) assert.deepEqual([...tr.querySelectorAll('td')].map(number),colRows.map(r=>r[tr.dataset.key]));
   }
   for(const [trial,view,source] of [['combined','combined-controls',latest],['fields','field-controls',follow]]){
     const section=a.querySelector('section[data-trial="'+trial+'"]');
     const controls=section.querySelectorAll('table[data-view="'+view+'"] tr[data-key]');
     assert.equal(controls.length,4);
     for(const tr of controls){
       const v=source('open')['control_'+tr.dataset.key];
       assert.deepEqual([...tr.querySelectorAll('td')].map(number),[v,(i?25:100)-v]);
     }
     const values=key=>section.querySelector('[data-total="'+key+'"]').textContent.replace(/[,\s]/gu,'').split('/').map(Number);
     assert.deepEqual(values('control'),[source('open').control_correct,i?100:400]);
     assert.deepEqual(values('tasks'),[source('fresh').tasks,i?1000:4000]);
     assert.deepEqual(values('other'),[source('fresh').other]);
   }
   const matrix=a.querySelector('section[data-trial=combined] table[data-view=matrix]');
   assert.equal(a.querySelectorAll('table[data-view=matrix]').length,1);
   assert.deepEqual([...matrix.querySelectorAll('thead span')].map(e=>e.textContent),labels);
   const controls=(i?replies[i-1]:replies.flat());
   const expected=labels.map((_,j)=>labels.map(v=>controls.filter(([,id,finish,choice])=>
      Math.floor(Number(id.slice(1))/25)===j&&finish==='stop'&&choice===v).length));
   assert.deepEqual([...matrix.querySelectorAll('tbody th')].map(e=>e.textContent),labels);
   assert.deepEqual([...matrix.querySelectorAll('tbody tr')].map(r=>[...r.querySelectorAll('td')].map(number)),expected);
   const wrong=expected.slice(1).reduce((s,r)=>s+r[0],0);
   assert.deepEqual(a.querySelector('[data-total=wrong-extract]').textContent.split('/').map(Number),[wrong,i?75:300]);
   assert.equal(latest('open').control_correct,expected.reduce((s,r,j)=>s+r[j],0));
   const previous=old.runs.find(r=>r.model===m&&r.mode==='public');
   for(const dd of a.querySelectorAll('dd'))assert.equal(number(dd),auditRow[dd.dataset.reason]);
   for(const [id,modes] of [['fresh',['baseline','literal']],['assisted',['selected','public']],['changes',['open','public']]]){
     const tests=a.querySelectorAll('table[data-view="'+id+'"] tr[data-key]');
     assert.equal(tests.length,{fresh:17,assisted:15,changes:4}[id]);
     for(const tr of tests)assert.deepEqual([...tr.querySelectorAll('td')].map(number),modes.map(mode=>
       (id==='changes'?data.changes.find(r=>r.model===m&&r.mode===mode):row(mode))[tr.dataset.key]));
   }
   for(const tr of a.querySelectorAll('table[data-view=open] tr[data-key]')){
     const key=tr.dataset.key;
     assert.equal(number(tr.cells[2]),row('open')[key]);
     if(key==='strict')assert.equal(number(tr.cells[1]),previous.strict_paths);
   }
   for(const tr of a.querySelectorAll('table[data-view=controls] tr[data-key]')){
     const v=row('public')['control_'+tr.dataset.key];
     assert.deepEqual([...tr.querySelectorAll('td')].map(number),[v,(i?25:100)-v]);
   }
   assert.equal($('#local').outerHTML,local);
 }
 for(const [view,summary] of [['local',data],['local-new',second],['local-combined',third]]){
   const rows=many('#local table[data-view="'+view+'"] tr[data-key]');
   assert.equal(rows.length,7);
   for(const tr of rows)assert.equal(number(tr.cells[1]),summary.local[tr.dataset.key]);
 }
 assert.deepEqual(errors,[]);w.close();
 const fallback=new JSDOM(raw);
 assert.equal(fallback.window.document.querySelectorAll('article:not([hidden])').length,5);
 fallback.window.close();
}
try{
 execFileSync('python3',[...args,src,tmp]);
 check('en','ru');check('ru','en');
 const bad=join(tmp,'bad.json'),follow=join(tmp,'fields','summary.json');
 const latest=join(tmp,'combined','summary.json');
 mkdirSync(join(tmp,'combined'));
 writeFileSync(latest,JSON.stringify(third));
 mkdirSync(join(tmp,'fields'));
 writeFileSync(follow,JSON.stringify(second));
 for(const mutate of [d=>d.runs.pop(),d=>d.changes[0].remaining++,d=>d.local.exact++,d=>d.runs.find(r=>r.mode==='public').control_correct++]){
   const invalid=structuredClone(data);mutate(invalid);writeFileSync(bad,JSON.stringify(invalid));
   const r=spawnSync('python3',[...args,bad,tmp],{encoding:'utf8'});
   assert.equal(r.status,1);assert.match(r.stderr,/ValueError:/);
 }
 writeFileSync(bad,JSON.stringify(data));
 for(const [path,summary] of [[follow,second],[latest,third]]){
 for(const mutate of [d=>d.completions--,d=>d.runs.find(r=>r.mode==='fresh').tasks++,d=>d.changes.pop(),d=>d.runs.find(r=>r.mode==='open').control_correct++]){
   const invalid=structuredClone(summary);mutate(invalid);writeFileSync(path,JSON.stringify(invalid));
   const r=spawnSync('python3',[...args,bad,tmp],{encoding:'utf8'});
   assert.equal(r.status,1);assert.match(r.stderr,/ValueError:/);
 }
 writeFileSync(path,JSON.stringify(summary));
 }
 const logs=join(tmp,'combined','logs'),hashes=join(tmp,'combined','responses.json');
 mkdirSync(logs);
 const logPaths=publicLogs.map((raw,i)=>{
   const p=join(logs,'m'+i+'-open.jsonl');writeFileSync(p,raw);return p;
 });
 const checkFailure=(bytes,rehash,why)=>{
   writeFileSync(logPaths[0],bytes);
   const copy=structuredClone(manifest);
   if(rehash)copy.logs['m0-open.jsonl']=digest(bytes);
   writeFileSync(hashes,JSON.stringify(copy));
   const result=spawnSync('python3',[...args,bad,tmp],{encoding:'utf8'});
   assert.equal(result.status,1);assert.match(result.stderr,why);
 };
 const raw=publicLogs[0].toString();
 checkFailure(raw+' ',false,/Digest mismatch/);
 checkFailure(raw.replace('C000','C001'),true,/Cannot represent/);
 const rows=raw.trimEnd().split('\n').map(line=>JSON.parse(line));
 const row=rows.find(r=>r[1]==='C000');
 row[3]=row[3]==='EXTRACT'?'HALT':'EXTRACT';
 checkFailure(rows.map(line=>JSON.stringify(line)).join('\n')+'\n',true,/Control disagreement/);
 console.log('Passed EN/RU × 5 scopes, 5 + 3 + 3 modes, matched pairs, controls, audit, three local tests, 10 downloads, links, public 4×4 matrices and 15 invalid inputs');
}finally{rmSync(tmp,{recursive:true,force:true});}
