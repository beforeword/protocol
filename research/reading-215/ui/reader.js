(()=>{
'use strict';
const el=id=>document.getElementById(id);
const {strings:t,series}=JSON.parse(el('data').textContent);
const root=document.documentElement, color=matchMedia('(prefers-color-scheme: dark)');
function syncColor(){
 const dark=root.dataset.mode?root.dataset.mode==='dark':color.matches;
 el('theme').setAttribute('aria-pressed',String(dark));
}
el('theme').onclick=()=>{
 const next=el('theme').getAttribute('aria-pressed')==='true'?'light':'dark';
 root.dataset.mode=next;
 try{sessionStorage.setItem('beforeword.bench.theme',next)}catch{}
 syncColor()
};
color.addEventListener?.('change',syncColor);syncColor();
function open(id){
 const d=el(id);
 if(!d.open)d.showModal();
}
for(const button of document.querySelectorAll('.dismiss'))button.onclick=()=>button.closest('dialog').close();
el('language').onclick=()=>{
 for(const a of el('languages').querySelectorAll('a')){
  if(!pristine){a.target='_blank';a.rel='noopener noreferrer'}
  else{a.removeAttribute('target');a.removeAttribute('rel')}
 }
 open('languages')
};
const message=el('message');
function tell(title,notice='',name='',fn=null,manual=null){
 el('message-title').textContent=title;el('notice').textContent=notice;
 el('manual').hidden=manual===null;el('manual').value=manual??'';
 el('confirm').textContent=name;el('confirm').hidden=!fn;
 el('confirm').onclick=()=>{message.close();fn?.()};
 open('message');
 if(manual!==null){el('manual').focus();el('manual').select()}
}
function invalid(){tell(t.invalid)}
const VERSION='beforeword.reader/2.15';
const MAX_STEPS=2000, MAX_FIELD=65536, MAX_BYTES=4*1024*1024, MAX_URL=7800;
const well=s=>typeof s==='string'&&s.length<=MAX_FIELD&&!/[\uD800-\uDFFF]/u.test(s);
const isRange=(n,a,b)=>Number.isInteger(n)&&n>=a&&n<b;
const utf8=new TextEncoder(), utf8text=new TextDecoder('utf-8',{fatal:true});
const question=word=>t.prompt.replace('{word}',()=>word);
function ask(word,origin=null){return {word,q:question(word),text:null,origin}}
function initial(){return ask(t.seed)}
let frames=[initial()],cursor=0,pristine=true,drafts=new Map();
const current=()=>frames[cursor];
const snapshot=(rows=frames,pos=cursor)=>({format:VERSION,position:pos,steps:rows});
const fits=s=>utf8.encode(s).length<=MAX_BYTES;
function validate(raw){
 if(!fits(raw))throw Error();
 const x=JSON.parse(raw);
 if(x?.format!==VERSION||!Array.isArray(x.steps)||!isRange(x.steps.length,1,MAX_STEPS+1)||!isRange(x.position,0,x.steps.length))throw Error();
 const rows=[];
 for(const r of x.steps){
  const {word,q,text,origin}=r;
  if(!well(word)||!word.length||!well(q)||!q.length||!(text===null||well(text)))throw Error();
  if(origin!==null){
   const {row,field,start,end}=origin;
   if(!isRange(row,0,rows.length)||!['q','text'].includes(field))throw Error();
   const source=rows[row][field];
   if(typeof source!=='string'||!isRange(start,0,source.length)||!isRange(end,start+1,source.length+1)||source.slice(start,end)!==word)throw Error();
  }
  rows.push({word,q,text,origin:origin===null?null:{row:origin.row,field:origin.field,start:origin.start,end:origin.end}});
 }
 if(!fits(JSON.stringify(snapshot(rows,x.position))))throw Error();
 return {rows,pos:x.position};
}
function encodeLink(raw){
 if(raw.length>MAX_URL)throw Error();
 const b=utf8.encode(raw);
 if(b.length>MAX_URL)throw Error();
 const path=location.href.split('#',1)[0].split('?',1)[0];
 const url=path+'#history-215-'+btoa(String.fromCharCode(...b)).replaceAll('+','-').replaceAll('/','_').replace(/=+$/,'');
 if(url.length>MAX_URL)throw Error();
 return url;
}
function decodeLink(hash){
 if(hash.length>MAX_URL||!/^#history-215-[A-Za-z0-9_-]+$/.test(hash))throw Error();
 const chars=atob(hash.slice('#history-215-'.length).replaceAll('-','+').replaceAll('_','/'));
 return validate(utf8text.decode(Uint8Array.from(chars,c=>c.charCodeAt(0))));
}
function append(...items){
 const next=pristine?items:frames.concat(items);
 if(next.length>MAX_STEPS||!fits(JSON.stringify(snapshot(next,next.length-1))))return invalid();
 if(items.some(x=>!well(x.q)||!well(x.word)||!x.word||x.text!==null&&!well(x.text)))return invalid();
 frames=next;cursor=frames.length-1;pristine=false;paint(true)
}
function replace(data){
 setValue(el('input'),'');el('start').disabled=true;el('manual').value='';
 drafts.clear();frames=data.rows;cursor=data.pos;pristine=false;paint(true);
}
function loadData(data){
 if(pristine)replace(data);
 else tell(t.import,t.clear+' · '+t.history+'?',t.import,()=>replace(data))
}
let copyId=0;
async function copy(text,title,shared=false){
 const op=++copyId;
 try{
  await navigator.clipboard.writeText(text);
  if(op!==copyId)return;
  if(shared){tell(t.copied);return}
  el('copied').textContent=t.copied;
  setTimeout(()=>{if(op===copyId)el('copied').textContent=''},2300)
 }catch{if(op===copyId)tell(title,'','',null,text)}
}
el('copy').onclick=()=>copy(current().q,t.copy);
el('share').onclick=()=>{
 let link;
 try{link=encodeLink(JSON.stringify(snapshot()))}catch{return tell(t.share,t.limit)}
 tell(t.share,t.warn,t.share,()=>copy(link,t.share,true));
};
el('save').onclick=()=>{
 const a=document.createElement('a');
 const url=URL.createObjectURL(new Blob([JSON.stringify(snapshot())],{type:'application/json'}));
 a.href=url;a.download='beforeword-2.15.json';document.body.append(a);a.click();a.remove();
 setTimeout(()=>URL.revokeObjectURL(url),30000);
};
el('load').onclick=()=>{el('file').value='';el('file').click()};
el('file').onchange=async()=>{
 const file=el('file').files?.[0];if(!file)return;
 try{
  if(file.size>MAX_BYTES)throw Error();
  loadData(validate(utf8text.decode(await file.arrayBuffer())))
 }catch{invalid()}
};
function forgetHash(){
 if(location.hash)try{history.replaceState(null,'',location.pathname+location.search)}catch{}
}
el('clear').onclick=()=>tell(t.clear,t.history+'?',t.clear,()=>{
 drafts.clear();frames=[initial()];cursor=0;pristine=true;forgetHash();
 for(const id of ['entry','manual','input','file'])el(id).value='';
 el('start').disabled=true;el('steps').replaceChildren();paint(false);
});
const fields=new Map();
let segmenter;
try{segmenter=new Intl.Segmenter(t.tag,{granularity:'word'})}catch{}
function* words(s){
 if(segmenter){
  for(const x of segmenter.segment(s)){if(/\S/u.test(x.segment))yield [x.index,x.segment]}
 }else for(const x of s.matchAll(/[\p{L}\p{M}\p{N}_]+|\S/gu))yield [x.index,x[0]];
}
function scrollToNode(node){
 const box=node.getBoundingClientRect();
 if(box.top<0||box.top+Math.min(box.height,220)>innerHeight)node.scrollIntoView({block:'start'});
}
function reveal(node){
 const parent=node.parentElement;
 const p=parent.getBoundingClientRect(),b=node.getBoundingClientRect();
 if(b.left<p.left)parent.scrollLeft-=p.left-b.left+6;
 if(b.right>p.right)parent.scrollLeft+=b.right-p.right+6;
}
let chosen=null;
function resetPick(){
 chosen=null;el('selection').hidden=true;el('sample').textContent='';
}
function tokenField(id,raw,origin=null,initialToken=null){
 const host=el(id);
 const data={host,raw,origin};fields.set(host,data);
 host.replaceChildren();host.scrollTop=0;
 const list=document.createDocumentFragment();
 let end=0,n=0;
 for(const [i,s] of words(raw)){
  if(n>=2800)break;
  if(i>end)list.append(document.createTextNode(raw.slice(end,i)));
  const part=document.createElement('span');part.dataset.i=i;part.tabIndex=n? -1:0;part.setAttribute('role','button');
  part.textContent=s;
  if(initialToken===i)part.setAttribute('aria-current','true');
  list.append(part);end=i+s.length;n++
 }
 if(end<raw.length)list.append(document.createTextNode(raw.slice(end)));
 host.append(list);
 if(!host.dataset.bound){
  host.dataset.bound=1;
  host.addEventListener('click',e=>{
   if(!fields.has(host)||!window.getSelection()?.isCollapsed)return;
   const part=e.target.closest('[data-i]');
   if(part){selectPart(host,part);return}
   const point=document.caretPositionFromPoint?.(e.clientX,e.clientY);
   const range=point?null:document.caretRangeFromPoint?.(e.clientX,e.clientY);
   const node=point?.offsetNode||range?.startContainer;if(!node||!host.contains(node))return;
   const r=document.createRange();r.selectNodeContents(host);r.setEnd(node,point?.offset??range.startOffset);
   const pos=r.toString().length;
   const src=fields.get(host).raw;
   const x=segmenter?.segment(src).containing(pos);
   if(x&&/\S/u.test(x.segment)){activate(fields.get(host),x.index,x.index+x.segment.length);return}
   if(!segmenter)for(const [i,s] of words(src))if(i<=pos&&i+s.length>pos){activate(fields.get(host),i,i+s.length);break}
  });
  host.addEventListener('keydown',e=>{
   const part=e.target.closest('[data-i]');if(!part||e.altKey||e.ctrlKey||e.metaKey||e.shiftKey)return;
   if(e.key==='Enter'||e.key===' '){e.preventDefault();selectPart(host,part);return}
   const reverse=getComputedStyle(host).direction==='rtl';
   const next=({'ArrowRight':reverse?part.previousElementSibling:part.nextElementSibling,'ArrowLeft':reverse?part.nextElementSibling:part.previousElementSibling,Home:host.firstElementChild,End:host.lastElementChild})[e.key];
   if(next?.dataset?.i!==undefined){e.preventDefault();part.tabIndex=-1;next.tabIndex=0;next.focus()}
  });
 }
}
function selectPart(host,part){
 const start=Number(part.dataset.i);
 activate(fields.get(host),start,start+part.textContent.length)
}
function activate(data,start,end){
 const term=data.raw.slice(start,end);
 if(!term||!well(term)||!well(question(term)))return invalid();
 window.getSelection()?.removeAllRanges();resetPick();
 const origin=data.origin;
 if(origin?.example){
  const x=origin.example;
  const source={word:x.word||term,q:x.q,text:x.text,origin:null};
  const row=pristine?0:frames.length;
  append(source,ask(term,{row,field:origin.field,start,end}));return;
 }
 if(data.host.id==='left'&&pristine)pristine=false;
 const ref=origin&&!pristine?{row:cursor,field:origin.field,start,end}:null;

 append(ask(term,ref));
}
function captureSelection(){
 const selection=window.getSelection();
 if(!selection||selection.isCollapsed||selection.rangeCount!==1||document.querySelector('dialog[open]'))return resetPick();
 const r=selection.getRangeAt(0);
 for(const [host,data] of fields){
  if(!host.contains(r.startContainer)||!host.contains(r.endContainer))continue;
  const prefix=document.createRange();prefix.selectNodeContents(host);
  prefix.setEnd(r.startContainer,r.startOffset);const start=prefix.toString().length;
  prefix.setEnd(r.endContainer,r.endOffset);const end=prefix.toString().length;
  const exact=data.raw.slice(start,end);
  if(!exact.length||exact!==r.toString()||!well(exact))return resetPick();
  chosen={data,start,end};el('sample').textContent=exact.slice(0,250);el('selection').hidden=false;return
 }
 resetPick()
}
let selecting=0;
document.addEventListener('selectionchange',()=>{
 cancelAnimationFrame(selecting);selecting=requestAnimationFrame(captureSelection)
});
el('pick').addEventListener('pointerdown',e=>e.preventDefault());
el('pick').onclick=()=>{if(chosen)activate(chosen.data,chosen.start,chosen.end)};
function item(r,i){
 const b=document.createElement('button'),num=document.createElement('span'),name=document.createElement('bdi');
 b.type='button';num.className='number';num.textContent=i+1;
 name.className='label-text';name.textContent=r.word.slice(0,100);name.translate=false;
 b.append(num,name);b.setAttribute('aria-current',String(i===cursor));
 b.onclick=()=>{el('index').close();move(i)};return b;
}
function painter(){
 const links=document.createDocumentFragment();
 for(let i=0;i<frames.length;i++)links.append(item(frames[i],i));
 const nav=el('timeline');nav.replaceChildren(links);reveal(nav.children[cursor])
}
function paint(focus){
 resetPick();el('copied').textContent='';copyId++;
 const r=current();
 el('count').textContent=(cursor+1)+' / '+frames.length;
 el('back').disabled=!cursor;el('forward').disabled=cursor+1===frames.length;
 el('clear').disabled=pristine;el('jump').disabled=false;el('jump').setAttribute('aria-label',t.step+' '+el('count').textContent);
 el('left-label').textContent=r.word===r.q&&r.text===null?t.own:t.promptLabel;
 tokenField('left',r.q,{field:'q'});tokenField('right',r.text??'',{field:'text'});
 const custom=r.word===r.q&&r.text===null;
 el('tools').hidden=custom;el('reply').hidden=custom;el('text-note').hidden=!custom;
 el('editor').hidden=r.text!==null;el('answer').hidden=r.text===null;
 setValue(el('entry'),drafts.get(r)??'');
 el('submit').disabled=!el('entry').value;
 for(const host of [el('question'),el('name'),el('version'),el('rule'),el('hint')]){
  for(const x of host.querySelectorAll('[data-i]')){
   if(!['rule','hint'].includes(host.id)&&x.textContent===r.word)x.setAttribute('aria-current','true');else x.removeAttribute('aria-current')
  }
 }
 painter();
 if(focus){
  if(!document.querySelector('dialog[open]'))el('sheet').focus({preventScroll:true});
  scrollToNode(el('sheet'))
 }
}
function move(index){
 if(!isRange(index,0,frames.length))return;
 cursor=index;paint(true);
}
el('back').onclick=()=>move(cursor-1);
el('forward').onclick=()=>move(cursor+1);
el('jump').onclick=()=>{
 const list=el('steps');list.replaceChildren();
 for(let i=0;i<frames.length;i++){const li=document.createElement('li');li.append(item(frames[i],i));list.append(li)}
 open('index');list.children[cursor].firstElementChild.focus();
};
const original=new WeakMap();
function setValue(input,value){
 input.value=value;original.set(input,value)
}
function valueOf(input){return original.get(input)??input.value}
function edit(input,submit,act){
 const update=()=>{
  submit.disabled=!input.value;
  if(input.id==='entry'){
   if(input.value){drafts.set(current(),valueOf(input));pristine=false;el('clear').disabled=false}
   else drafts.delete(current());
  }
 };
 input.addEventListener('paste',e=>{
  const s=e.clipboardData?.getData('text/plain');
  if(typeof s!=='string'||!s||input.selectionStart!==0||input.selectionEnd!==input.value.length)return;
  e.preventDefault();setValue(input,s);input.setSelectionRange(input.value.length,input.value.length);update()
 });
 input.oninput=()=>{original.delete(input);update()};
 submit.onclick=()=>{
  const value=valueOf(input);if(!value)return;
  if(!well(value)){if(el('write').open)el('write').close();return invalid()}
  act(value)
 };
 input.onkeydown=e=>{if(e.key==='Enter'&&(e.metaKey||e.ctrlKey)&&!e.isComposing){e.preventDefault();submit.click()}}
}
el('own').onclick=()=>open('write');
edit(el('input'),el('start'),value=>{
 el('write').close();
 append({word:value,q:value,text:null,origin:null});
 setValue(el('input'),'');el('start').disabled=true;
});
edit(el('entry'),el('submit'),value=>{
 const old=current();
 if(old.text!==null)return;
 const changed={...old,text:value};
 const next=frames.slice();next[cursor]=changed;
 if(!fits(JSON.stringify(snapshot(next,cursor))))return invalid();
 drafts.delete(old);frames=next;pristine=false;paint(false);
 el('right').scrollIntoView({block:'nearest'})
});
const dropdown=el('series'),turnList=el('ex-count');
const firstSeries=series.length>1?1:0;
let chosenSeries=-1,exIndex=0;
function example(i,j,focus=false){
 const s=series[i];
 if(!s||!s.turns[j])return;
 if(chosenSeries>=0&&!focus){try{history.replaceState(null,'','#example-'+(i+1)+'-'+(j+1))}catch{}}
 if(chosenSeries!==i){
  chosenSeries=i;dropdown.selectedIndex=i;
  turnList.replaceChildren(...s.turns.map((_,k)=>new Option((k+1)+' / '+s.turns.length,String(k))));
  const steps=document.createDocumentFragment();
  s.turns.forEach((item,k)=>{
   const b=document.createElement('button');b.dir='auto';b.translate=false;
   b.textContent=(item.word||String(k+1)).slice(0,80);b.onclick=()=>example(i,k);
   steps.append(b)
  });
  el('progress').replaceChildren(steps)
 }
 const active=s.turns[j];exIndex=j;turnList.selectedIndex=j;resetPick();
 for(const [k,b] of Array.from(el('progress').children).entries())b.setAttribute('aria-current',String(k===j));
 reveal(el('progress').children[j]);
 el('prev-example').disabled=j===0;el('next-example').disabled=j===s.turns.length-1;
 for(const [host,field] of [['sample-left','q'],['sample-right','text']]){
  el(host).lang=s.lang;
  if(active[field]===null){
   const x=el(host);fields.delete(x);x.textContent='— · '+active.state
  }else tokenField(host,active[field],{field,example:active});
 }
 el('permalink').href='#example-'+(i+1)+'-'+(j+1);
 el('permalink').textContent='#'+(i+1)+'-'+(j+1)+' ↗';
 if(focus){el('examples').focus({preventScroll:true});el('examples').scrollIntoView({block:'start'})}
}
dropdown.replaceChildren(...series.map((s,k)=>new Option(s.version+' · '+s.word+' · '+s.model,String(k))));
dropdown.onchange=()=>example(dropdown.selectedIndex,0);
turnList.onchange=()=>example(chosenSeries,turnList.selectedIndex);
el('prev-example').onclick=()=>example(chosenSeries,exIndex-1);
el('next-example').onclick=()=>example(chosenSeries,exIndex+1);
function navigate(){
 const match=/^#example-([1-9]\d*)-([1-9]\d*)$/.exec(location.hash);
 if(match){example(Number(match[1])-1,Number(match[2])-1,true);return}
 if(location.hash.startsWith('#history-215-')){
  const hash=location.hash;forgetHash();
  try{loadData(decodeLink(hash))}catch{invalid()}
 }
}
for(const [id,v] of [['question',t.question],['hint',t.hint],['name','beforeword'],['version','2.15'],['rule',t.rule]])tokenField(id,v);
paint(false);example(firstSeries,0);
document.querySelector('.intro-actions a').href='#example-'+(firstSeries+1)+'-1';
for(const link of document.querySelectorAll('[href^="#example-"]'))link.addEventListener('click',()=>{if(link.hash===location.hash)navigate()});
window.addEventListener('hashchange',navigate);
navigate();
})();
