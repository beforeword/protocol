'use strict';
const get=id=>document.getElementById(id);
const ru=document.documentElement.lang==='ru';
const tr=(a,b)=>ru?a:b;
const {models,arms,labels,masks,unicode,extra}=JSON.parse(get('summary').textContent);
const num=n=>n.toLocaleString(ru?'ru-RU':'en-US');
const make=(name,txt,cls='')=>{let e=document.createElement(name);e.className=cls;e.textContent=txt;return e};
const fetchJSON=async url=>{
 const r=await fetch('/benchmark/215/lines/'+url+'.json',{credentials:'omit',referrerPolicy:'no-referrer'});
 if(!r.ok)throw Error('http');
 const x=await r.json();
 if((x.rows||x).length!==10000)throw Error('size');
 return x
};
let lines, active, cache, row=1, renderID=0, filtered=[];
const model=get('model'),target=get('row'),codes=get('codes'),mode=get('mode'),lang=get('lang'),limit=get('limit'),destination=get('rows'),statusText=get('status');
function theme(){
 let dark=document.documentElement.dataset.mode?document.documentElement.dataset.mode==='dark':matchMedia('(prefers-color-scheme: dark)').matches;
 get('theme').setAttribute('aria-pressed',String(dark));return dark
}
get('theme').onclick=()=>{
 let value=theme()?'light':'dark';document.documentElement.dataset.mode=value;
 try{sessionStorage.setItem('beforeword.bench.theme',value)}catch{}
 theme()
};
theme();
function onPair(m,r,keep=true){
 const parts=[];
 if(mode.value!=='masks')parts.push('view='+mode.value);
 if(lang.value!=='all')parts.push('lang='+lang.value);
 if(keep&&limit.value!=='all')parts.push('filter='+limit.value);
 if(codes.checked)parts.push('codes=1');
 if(get('bare').checked)parts.push('bare=1');
 return '#pair-'+(Number(m)+1)+'-'+r+(parts.length?'?'+parts.join('&'):'')
}
function updateLink(save=true){
 const h=filtered.length&&cache&&active===model.value?onPair(active,row):'#inspector';
 if(save&&h!==location.hash)history.replaceState(null,'',h);
 get('locale').hash=h
}
function table(){
 const group=lang.value, stats=mode.value==='masks'?masks:unicode;
 const frag=document.createDocumentFragment();
 models.forEach((m,i)=>{
    let r=make('tr',''),title=make('th',''),link=make('a',m[0],'toPair');
    title.scope='row';link.href=onPair(i,row,false);link.onclick=event=>{
      if(event.button||event.ctrlKey||event.metaKey||event.shiftKey||event.altKey)return;
      event.preventDefault();model.value=i;limit.value='all';load(row,true)
    };
    title.append(link,make('small',m[1]));r.append(title);
    for(const a of arms){
      let c=stats[i][group].arms[a],td=make('td','');
      td.append(make('span',c.stop?num(c.same):'—'),make('small',num(c.stop)+' / '+num(c.rows)));
      r.append(td);
    }
    frag.append(r)
 });
 get('counts').replaceChildren(frag);
 if(extra){
    const list=extra[mode.value];
    for(let k=0;k<4;k++)for(let cap of ['56','256']){
      const c=list[arms[k]][cap];
      get('extra-'+k+'-'+cap).textContent=(c.stop?num(c.same):'—')+' / '+num(c.stop)
    }
    get('extra-mode').textContent=mode.selectedOptions[0].textContent
 }
 const cd=stats[model.value][group].paired;
 let info=get('compare');info.replaceChildren();
 for(const [a,b] of [[0,1],[0,2],[0,3],[2,3]]){
    const c=cd[arms[b]+'_vs_'+arms[a]];
    info.append(make('li',labels[a]+' → '+labels[b]+'　+'+num(c.gains)+' / −'+num(c.losses)+'　'+num(c.both)+' '+tr('пар','pairs')))
 }
 get('compName').textContent=models[model.value][0];
}
function diff(k,i){
 const item=cache[k];
 if(mode.value==='masks')return item.mask[i];
 const [s,t]=item.rows[i];
 return s!=='stop'?'x':t===lines[i][1]?'1':'0'
}
function selectRows(){
 filtered=[];
 for(let i=0;i<10000;i++){
    if(lang.value!=='all'&&lang.value!==lines[i][0])continue;
    let v=limit.value;
    if(v!=='all'){
        let seq=arms.map((_,k)=>diff(k,i));
        if(v==='gain'&&!(seq[0]==='0'&&seq[1]==='1'))continue;
        if(v==='loss'&&!(seq[0]==='1'&&seq[1]==='0'))continue;
        if((v==='x'||v==='0')&&!seq.includes(v))continue;
        if(v==='other'&&!cache.some((obj,k)=>obj.mask[i]==='1'&&obj.rows[i][1]!==lines[i][1]))continue
    }
    filtered.push(i+1)
 }
}
const statnames={
 missing:tr('Нет запроса или пакета','No request or batch'),withheld:tr('Текст скрыт','Text withheld'),
 length:tr('Предел длины','Length limit'),error:tr('Ошибка запроса','Request error')
};
function fmtCode(t){return [...t].map(c=>'U+'+c.codePointAt(0).toString(16).toUpperCase().padStart(4,'0')).join(' ')}
function block(label,txt,s,isSource=false,state=null){
 const body=make('div','','pair'+(isSource?' head':'')+(s==='0'?' different':''));
 let hd=make('p','');hd.append(make('span',label));
 if(isSource)hd.append(make('span','#'+row+' · '+lines[row-1][0].toUpperCase()));
 if(!isSource)hd.append(make('span',s==='0'?tr('Различие','Different'):s==='1'?tr('Совпадение','Match'):tr('Без сверки','Unscored')));
 const str=make('code',txt===null?statnames[state]||'—':txt===''?'∅':txt,txt===null?'empty':'');
 str.dir='ltr';str.lang=lines[row-1][0];body.append(hd,str);
 if(txt!==null)body.append(make('span',txt===''?tr('Пустая строка','Empty string'):fmtCode(txt),'codes'));
 return body
}
function switchBusy(flag){
 for(let e of [get('next'),get('prev'),target,get('share')])e.disabled=flag;
 destination.setAttribute('aria-busy',String(flag))
}
function display(n,save=true){
 if(!cache||active!==model.value)return;
 let at=filtered.indexOf(n);
 if(at<0)at=0;
 destination.replaceChildren();
 get('feedback').textContent='';
 if(!filtered.length){
    statusText.textContent=tr('По этому фильтру строк нет.','No rows match this filter.');
    switchBusy(true);destination.setAttribute('aria-busy','false');updateLink();target.value='';return
 }
 row=filtered[at];target.value=row;
 statusText.textContent=tr('Строк в отборе — ','Selected rows · ')+num(filtered.length)+'　'+(at+1)+' / '+num(filtered.length);
 destination.append(block(tr('Предъявлено','Source'),lines[row-1][1],'',true));
 for(let j=0;j<4;j++){
    const [s,t]=cache[j].rows[row-1];
    destination.append(block(labels[j],t,diff(j,row-1),false,s))
 }
 switchBusy(false);get('prev').disabled=at===0;get('next').disabled=at===filtered.length-1;
 updateLink(save);table()
}
async function load(wanted,jump=false,save=true){
 const id=++renderID;let k=model.value;
 table();switchBusy(true);
 if(jump)get('inspector').scrollIntoView();
 if(active!==k||!cache){
    destination.replaceChildren();statusText.textContent=tr('Загрузка четырёх ответов…','Loading replies…');
    try{
      let data=await Promise.all([lines||fetchJSON('lines'),...arms.map(a=>fetchJSON(k+'.'+a))]);
      if(id!==renderID)return;
      lines=data.shift();active=k;cache=data;
    }catch{
      if(id!==renderID)return;
      active=null;cache=null;statusText.textContent=tr('Данные недоступны.','Data unavailable.');
      const retry=make('button',tr('Повторить','Retry'));retry.onclick=()=>load(wanted);
      destination.replaceChildren(retry);destination.setAttribute('aria-busy','false');return
    }
 }
 selectRows();display(wanted,save);
 if(jump)get('inspector').scrollIntoView()
}
function visit(){
 const [anchor,opts]=location.hash.split('?');
 const m=/^#pair-([1-7])-([1-9]\d{0,4})$/.exec(anchor);
 if(m&&Number(m[2])<=10000){
  const p=new URLSearchParams(opts||'');
  model.value=m[1]-1;
  for(const [select,key] of [[lang,'lang'],[mode,'view'],[limit,'filter']]){
    select.value=p.get(key)||'';if(select.selectedIndex<0){if(select===lang)select.value='all';else select.selectedIndex=0}
  }
  get('bare').checked=p.get('bare')==='1';codes.checked=p.get('codes')==='1';
  destination.classList.toggle('show',codes.checked);
  destination.classList.toggle('bare',get('bare').checked);
  return load(+m[2],true)
 }
 else return load(row,false,false)
}
function go(){
 if(!target.checkValidity()){
    get('feedback').textContent=tr('Введи целое число от 1 до 10 000.','Enter a whole number from 1 to 10,000.');
    target.value=row;return
 }
 if(!filtered.includes(+target.value)){
    lang.value=limit.value='all';load(+target.value)
 }else display(+target.value)
}
get('prev').onclick=()=>display(filtered[filtered.indexOf(row)-1]);
get('next').onclick=()=>display(filtered[filtered.indexOf(row)+1]);
target.onchange=go;target.onblur=()=>{if(!target.checkValidity())target.value=row};
target.onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();go()}};
for(const el of [model,lang,mode,limit])el.onchange=()=>load(row);
codes.onchange=()=>{destination.classList.toggle('show',codes.checked);updateLink();table()};
get('bare').onchange=e=>{destination.classList.toggle('bare',e.target.checked);updateLink();table()};
get('share').onclick=async()=>{
 let link=location.origin+location.pathname+onPair(active,row);
 try{await navigator.clipboard.writeText(link);get('feedback').textContent=tr('Ссылка скопирована','Link copied')}
 catch{let a=make('a',link);a.href=link;get('feedback').replaceChildren(a)}
};
addEventListener('hashchange',()=>{if(location.hash.startsWith('#pair-'))visit()});
const originalHash=location.hash;
const untilReady=new AbortController();
let moved=false;
for(const event of ['wheel','touchstart','pointerdown','keydown'])addEventListener(event,()=>{moved=true},{passive:true,once:true,signal:untilReady.signal});
Promise.all([visit(),document.fonts.ready]).then(()=>{
   untilReady.abort();
   if(moved||location.hash!==originalHash)return;
   const id=originalHash.substring(1);
   if(['english','method','chains','inspector'].includes(id))get(id)?.scrollIntoView();
   if(id.startsWith('pair-'))get('inspector').scrollIntoView()
});
