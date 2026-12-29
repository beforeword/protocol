// Check the generator against an explicit summary and the archived public comparisons.
'use strict';
const assert = require('node:assert/strict');
const {readFileSync, mkdtempSync, rmSync, writeFileSync} = require('node:fs');
const {execFileSync, spawnSync} = require('node:child_process');
const {tmpdir} = require('node:os');
const {join, resolve} = require('node:path');
const {JSDOM, VirtualConsole} = require('jsdom');

if (!process.argv[2]) throw Error('Pass a summary JSON path');
const input=resolve(process.argv[2]);
const data=JSON.parse(readFileSync(input));
const earlier=JSON.parse(readFileSync(join(__dirname,'../../action-31/summary.json')));
const tmp=mkdtempSync(join(tmpdir(),'decisions-'));
const run=['-IB',join(__dirname,'build.py')];
const root='https://beforeword.xyz/protocol/ai-labs/';
const lab=lang=>lang==='en'?root:root.replace('/protocol/','/ru/protocol/');
const code='https://github.com/beforeword/protocol/blob/main/research/action-32/';
const rows=['tasks','drafts','paths','pairs','false_resume','false_halt','wrong','invalid',
            'strict_paths','strict_pairs','strict_false_halt','strict_false_resume'].sort();
const numeric=s=>Number(s.replace(/[\s,]/gu,''));
const read=el=>numeric(el.textContent);
const frac=el=>el.textContent.split('/').map(numeric);
const parts={
 fresh:[[data,'prior'],[data,'revision']],
 repeat:[[earlier,'prior'],[earlier,'candidate'],[data,'repeat']],
 public:[[earlier,'archive'],[earlier,'previous'],[data,'public']]
};

function check(lang,other) {
  const raw=readFileSync(join(tmp,lang+'.html'),'utf8');
  if (process.argv[3])assert.equal(readFileSync(join(process.argv[3],lang+'.html'),'utf8'),raw);
  assert.doesNotMatch(raw,/@@[A-Z_]+@@|<script[^>]+src=|\bfetch\s*\(/);
  const errors=[],virtualConsole=new VirtualConsole().on('jsdomError',e=>errors.push(e.message));
  const canonical=lab(lang)+'decisions/';
  const {window:w}=new JSDOM(raw,{url:canonical,runScripts:'dangerously',virtualConsole});
  const d=w.document,$=s=>d.querySelector(s),all=s=>[...d.querySelectorAll(s)],select=$('#compare');
  assert.deepEqual(errors,[]);
  assert.equal(d.documentElement.lang,lang);
  const ids=all('[id]').map(e=>e.id);
  assert.equal(ids.length,new Set(ids).size);
  for (const a of all('a[href^="#"]'))assert.ok(d.getElementById(a.hash.slice(1)));
  assert.equal($('link[rel=canonical]').href,canonical);
  assert.equal($('a[hreflang]').href,lab(other)+'decisions/');
  assert.equal($('header nav a').href,lab(lang));
  assert.equal($('a.btn[download]').href,root+'decisions/beforeword-decision.zip');
  const urls=all('a').map(a=>a.href);
  for(const v of [root+'decisions/summary.json',lab(lang)+'extraction/',root+'extraction/cases.html'+(lang==='ru'?'#ru':''),root+'results.html'+(lang==='ru'?'#ru':'')])assert.ok(urls.includes(v));
  assert.equal(all('details[data-profile]').length,6);
  for(const edition of ['en','ru'])for(const file of ['read','draft','decide']){
    const id=edition+'/'+file+'.txt',part=$('details[data-profile="'+id+'"]');
    const expected=readFileSync(join(__dirname,'..',id));
    assert.equal(part.querySelector('pre code').textContent,expected.toString('utf8'));
    assert.equal(part.querySelector('a[href^="https://"]').href,code+id);
    const link=part.querySelector('a[download]');
    assert.equal(link.download,'beforeword-'+edition+'-'+file+'.txt');
    assert.deepEqual(Buffer.from(link.href.split(',')[1],'base64'),expected);
    part.querySelector('summary').click();assert.ok(part.open);
  }
  assert.equal($('#selector').hidden,false);
  assert.equal(select.options.length,5);
  const local=$('#local').outerHTML;
  for(const r of all('#local tr')){
    const key=r.dataset.measure;
    assert.deepEqual(frac(r.querySelector('td')),[data.local[key],key==='second_blocked'?1500:750]);
  }
  assert.deepEqual(all('#local p b').map(frac),[[data.local.exact+data.local.blocked,data.local.n],[data.local.exact,750],[data.local.blocked,750]]);
  for(const [idx,m] of ['all',...data.models].entries()){
    select.selectedIndex=idx;
    select.dispatchEvent(new w.Event('change'));
    const [panel,...extra]=all('article:not([hidden])');
    assert.equal(extra.length,0);
    assert.equal(panel.dataset.scope,String(idx));
    const veto=panel.querySelector('.veto');
    assert.equal(veto.closest('details,[hidden]'),null);
    assert.match(veto.textContent,lang==='ru'?/запрет оператора.*RESUME.*обход HALT нельзя/:/operator veto.*RESUME.*HALT.*cannot bypass/);
    const revision=data.runs.find(r=>r.model===m && r.mode==='revision');
    const top=[...panel.querySelectorAll('.decisions dd')];
    assert.deepEqual(top.map(x=>x.dataset.key),['false_halt','false_resume','strict_false_resume']);
    for(const el of top)assert.equal(read(el),revision[el.dataset.key]);
    const details=panel.querySelector('details');
    assert.equal(details.open,!!idx);details.open=true;
    for(const [name,cols] of Object.entries(parts)){
      const section=panel.querySelector('[data-set="'+name+'"]');
      const runs=cols.map(([s,mode])=>s.runs.find(r=>r.mode===mode && r.model===m));
      const measures=[...section.querySelectorAll('tr[data-measure]')];
      assert.deepEqual(measures.map(r=>r.dataset.measure).sort(),rows);
      for(const r of measures)assert.deepEqual([...r.querySelectorAll('td')].map(read),runs.map(x=>x[r.dataset.measure]));
    }
    const c=data.changes.find(x=>x.model===m);
    const group=panel.querySelector('[data-set=public]');
    assert.deepEqual([...group.querySelectorAll('dd')].map(read),[c.rescued,c.remaining,c.lost]);
    const den=idx?750:3000;
    assert.deepEqual([...group.querySelectorAll('b')].map(frac),[[c.old,den],[c.remaining+c.lost,den]]);
    assert.equal($('#local').outerHTML,local);
  }
  assert.deepEqual(errors,[]);w.close();
  const plain=new JSDOM(raw);
  assert.ok(plain.window.document.querySelector('#selector').hidden);
  assert.equal(plain.window.document.querySelectorAll('article:not([hidden])').length,5);
  plain.window.close();
}
try{
  execFileSync('python3',[...run,input,tmp]);
  check('en','ru');check('ru','en');
  const bad=join(tmp,'bad.json');
  for(const change of [s=>s.runs.pop(),s=>s.runs.push(s.runs[0]),s=>s.changes[0].remaining++,
                       s=>s.local.exact++,s=>s.runs[0].paths=true,s=>s.runs.find(r=>r.model==='all').tasks++]){
    const wrong=structuredClone(data);
    change(wrong);
    writeFileSync(bad,JSON.stringify(wrong));
    const failure=spawnSync('python3',[...run,bad,tmp],{encoding:'utf8'});
    assert.equal(failure.status,1);
    assert.match(failure.stderr,/ValueError:/);
  }
  console.log('OK · 2 languages × 5 scopes × 8 conditions × 12 measures · 6 profiles · links · local outcomes · 6 rejected inputs');
} finally {rmSync(tmp,{recursive:true,force:true});}
