// Use a public or synthetic summary, the generated output directory and jsdom 26.1.0.
'use strict';
const fs=require('node:fs'), path=require('node:path'),assert=require('node:assert/strict');
const {JSDOM,VirtualConsole}=require('jsdom');
const [input,output]=process.argv.slice(2);
const data=JSON.parse(fs.readFileSync(input,'utf8'));
const host='https://beforeword.xyz';
const lab=host+'/protocol/ai-labs/';
const ruLab=host+'/ru/protocol/ai-labs/';
function number(str){return Number(str.replace(/[,\s]/g,''))}
const keys=['tasks','drafts','paths','pairs','false_resume','false_halt','invalid','wrong',
            'strict_paths','strict_pairs','strict_false_resume','strict_false_halt'];
for(const lang of ['en','ru']){
 const ru=lang==='ru',current=ru?ruLab:lab,alt=ru?lab:ruLab;
 const html=fs.readFileSync(path.join(output,lang+'.html'),'utf8');
 const vc=new VirtualConsole(), errors=[];
 vc.on('jsdomError',e=>errors.push(e));
 const dom=new JSDOM(html,{url:'https://example.test/',virtualConsole:vc,runScripts:'dangerously',
    beforeParse(w){w.fetch=()=>{throw Error('Unexpected network call')}}});
 const w=dom.window, d=w.document;
 const one=(s,node=d)=>node.querySelector(s),all=(s,node=d)=>[...node.querySelectorAll(s)];
 assert.deepEqual(errors,[]);
 assert.equal(d.documentElement.lang,lang);
 assert.equal(one('[rel="canonical"]').href,current+'extraction/');
 const links=all('a[href]').map(a=>a.getAttribute('href'));
 for(const link of [current,alt+'extraction/',lab+'extraction/cases.html'+(ru?'#ru':''),
       lab+'extraction/beforeword-extraction.zip','https://github.com/beforeword/protocol/tree/main/research/action-31',
       'https://github.com/beforeword/protocol/tree/main/integrations/host-extract']){
   assert(links.includes(link),link);
 }
 assert.equal(all('script[src],img,link[rel="stylesheet"],iframe,form').length,0);
 assert.equal(all('script').length,1);
 assert.equal(all('[id]').length,new Set(all('[id]').map(n=>n.id)).size);
 const chooser=one('#compare');
 assert.equal(chooser.options.length,5);
 assert.equal(chooser.closest('div').hidden,false);
 const local=one('#local').textContent;
 assert.deepEqual(all('#local tr td').map(td=>number(td.textContent.split('/')[0])),
     ['exact','blocked','wrong','false_halt','false_resume','second_blocked','both'].map(k=>data.local[k]));
 function compare(table,model,modes,expected){
   const rows=all('tbody tr',table);
   assert.equal(rows.length,expected.length);
   for(const [i,key] of expected.entries()){
     const actual=all('td',rows[i]).map(td=>number(td.textContent));
     const wanted=modes.map(mode=>data.runs.find(r=>r.model===model&&r.mode===mode)[key]);
     assert.deepEqual(actual,wanted,model+' · '+key);
   }
 }
 for(const [i,name] of ['all',...data.models].entries()){
   chooser.value=String(i);chooser.dispatchEvent(new w.Event('change'));
   const [panel]=all('#panels article:not([hidden])');
   assert.equal(all('#panels article:not([hidden])').length,1);
   assert.equal(Number(panel.dataset.scope),i);
   if(i)assert.equal(one('.eyebrow',panel).textContent,name);
   const change=data.changes.find(c=>c.model===name);
   assert.deepEqual(all('.stats dd',panel).map(x=>number(x.textContent)),[change.rescued,change.remaining,change.lost]);
   const den=i?750:3000;
   assert.deepEqual(all('.total b',panel).map(x=>x.textContent.split('/').map(number)),[[change.old,den],[change.remaining+change.lost,den]]);
   const tables=all('table',panel);
   compare(tables[0],name,['archive','previous'],keys);
   compare(tables[1],name,['plain','prior','candidate'],['paths','strict_paths']);
   compare(tables[2],name,['plain','prior','candidate'],keys.filter(k=>!['paths','strict_paths'].includes(k)));
   const detail=one('details',panel);
   assert.equal(detail.open,Boolean(i));
   detail.open=true;
   assert.equal(one('#local').textContent,local);
 }
 assert.deepEqual(errors,[]);
 dom.window.close();
 const plain=new JSDOM(html);
 assert.equal(plain.window.document.querySelectorAll('#panels article:not([hidden])').length,5);
 assert.equal(plain.window.document.getElementById('selector').hidden,true);
 plain.window.close();
 console.log('PASS',lang,'all published fields, totals, links, model selector, disclosures and fallback without scripts');
}
