/* Recheck the published report against every model, set, method and paired delta.
   node checked.test.cjs <directory of html pages> <data directory> */
"use strict";
const {JSDOM,VirtualConsole}=require('jsdom');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {webcrypto}=require('node:crypto');
const [pages,data]=process.argv.slice(2);
const read=(folder,file)=>fs.readFileSync(path.join(folder,file));
const raw=read(data,'checked.jsonl');
const report=JSON.parse(read(data,'checked.json'));
async function test(lang,mode){
  const url=mode==='file'?'file:///report/'+lang+'.html':mode==='site'?'https://beforeword.xyz/'+(lang==='ru'?'ru/':'')+'protocol/ai-labs/reading-213/order/':'https://example.test/index.html';
  const errors=[];
  const dom=new JSDOM(read(pages,lang+'.html').toString(),{url,runScripts:'dangerously',
    virtualConsole:new VirtualConsole().on("jsdomError",e=>errors.push(String(e))),beforeParse(w){
      w.TextDecoder=TextDecoder;
      w.fetch=async(u,opts)=>{
        assert.equal(u,mode==='site'?'https://beforeword.xyz/protocol/ai-labs/reading-213/order/checked.jsonl':'https://example.test/checked.jsonl');
        assert.equal(opts.credentials,'omit');
        return {ok:true,arrayBuffer:async()=>Uint8Array.from(raw).buffer};
      };
      Object.defineProperty(w,'crypto',{value:{subtle:{digest:async(n,b)=>webcrypto.subtle.digest(n,Uint8Array.from(new w.Uint8Array(b)))}}});
    }});
  const w=dom.window,d=w.document,id=k=>d.getElementById(k);
  const set=(k,v)=>{id(k).value=String(v);id(k).dispatchEvent(new w.Event('change'));};
  assert.equal(d.querySelectorAll('#checked table').length,3);
  const ids=Array.from(d.querySelectorAll('[id]'),el=>el.id);
  assert.equal(new Set(ids).size,ids.length);
  for(const a of d.links)if(a.hash&&a.getAttribute('href').startsWith('#'))assert.ok(id(a.hash.slice(1)));
  if(mode==='file'){
    Object.defineProperty(id('local'),'files',{value:[new w.File([raw],"checked.jsonl")]});
    id('local').dispatchEvent(new w.Event('change'));
  }else id('load').click();
  for(let i=0;i<600&&id('load').disabled;i++)await new Promise(resolve=>setTimeout(resolve,10));
  assert.equal(id('panel').hidden,false,id('load-note').textContent);
  const count=()=>id('browse').hidden?0:Number(id('position').max);
  for(const [source,summary] of Object.entries(report.cohorts)){
    set('cohort',source);set('effect','');
    assert.equal(count(),summary.tasks);
    assert.equal(d.querySelectorAll('#pair .side').length,2);
    for(let n=0;n<4;n++){
      set('model',n);
      const expected=summary.by_model[report.models[n]];
      for(const m of [4,3,2,1]){
        set('method',m);
        set('effect','gain');assert.equal(count(),expected.gains[m]);
        set('effect','loss');assert.equal(count(),expected.losses[m]);
      }
    }
  }
  id('reset').click();assert.equal(id('cohort').value,'holdout');
  assert.deepEqual(errors,[]);
  w.close();console.log('PASS',lang,mode,'all four sets and 128 gain/loss counts');
}
(async()=>{for(const lang of ['en','ru'])for(const mode of ['site','space','file'])await test(lang,mode)})().catch(e=>{console.error(e);process.exitCode=1});
