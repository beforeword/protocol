(() => {
  'use strict';
  const elem = id => document.getElementById(id);
  const all = selector => [...document.querySelectorAll(selector)];
  const ru = document.documentElement.lang === 'ru';
  const t = (en,other) => ru ? other : en;
  const fmt = n => n.toLocaleString(ru ? 'ru-RU' : 'en-US');
  const languageLink = elem('locale'), languagePath = languageLink.getAttribute('href');
  const systemTheme = matchMedia('(prefers-color-scheme:dark)');
  const theme = () => (document.documentElement.dataset.mode || (systemTheme.matches ? 'dark' : 'light'));
  function paintTheme() {
    elem('theme').setAttribute('aria-pressed',String(theme()==='dark'));
  }
  paintTheme();
  systemTheme.addEventListener?.('change', paintTheme);
  elem('theme').onclick = () => {
    document.documentElement.dataset.mode = theme()==='light' ? 'dark' : 'light';
    try {sessionStorage.setItem('beforeword.bench.theme',theme());} catch {}
    paintTheme();
  };
  function node(tag,text,cls) {
    const e=document.createElement(tag);
    if (text!==undefined) e.textContent=text;
    if (cls) e.className=cls;
    return e;
  }
  const root='/benchmark/217/data/';
  const cache=new Map();
  async function load(name) {
    if (!cache.has(name)) cache.set(name,fetch(root+name+'.json').then(response=>{
      if(!response.ok)throw Error('File unavailable');
      return response.json();
    }).catch(error=>{cache.delete(name);throw error}));
    return cache.get(name);
  }
  const [series,sample,metric,model,subset,position,find,record,message,reader,permalink]=
    ['series','sample','metric','model','subset','position','find','record','message','reader','permalink'].map(elem);
  let written=false, sequence=0, page=0, items=[], loaded=false, data=null;
  const title={child:t('Child','Ребёнок'),self:'beforeword',numbers:t('Numbers','Числа'),equations:t('Equations','Равенства'),quotation:t('Quotes','Кавычки'),old:'2.16'};
  const statuses={withheld:t('Withheld','Скрыто'),error:t('Service error','Ошибка сервиса'),stop:t('Empty','Пустая строка'),length:t('Token limit','Лимит токенов'),missing:t('No reply','Нет ответа')};
  const key=()=>metric.value;
  function tables(){
    all('.view').forEach(v=>{
      v.hidden=(v.dataset.set!=='r'&&v.dataset.set!==series.value)||v.dataset.key!==key()||v.dataset.lang!==sample.value;
    });
  }
  elem('numbers').onclick=()=>{
    written=!written;elem('numbers').setAttribute('aria-pressed',String(written));
    elem('numbers').textContent=written?t('Show digits','Показать цифры'):t('Write counts in words','Записать числа словами');
    for (const e of all('[data-written]')) e.textContent=written?e.dataset.written:e.dataset.digits;
  };
  function codes(s){return Array.from(s,c=>'U+'+c.codePointAt(0).toString(16).toUpperCase().padStart(4,'0')).join(' ')}
  function highlight(source,text,el){
    if(source===text){el.textContent=text;return}
    const a=Array.from(source),b=Array.from(text);let l=0,r=0,limit=Math.min(a.length,b.length);
    while(l<limit&&a[l]===b[l])l++;
    while(r<limit-l&&a[a.length-r-1]===b[b.length-r-1])r++;
    const span=node('mark',b.slice(l,b.length-r).join('')||'∅');
    el.append(b.slice(0,l).join(''),span,b.slice(b.length-r).join(''));
  }
  function renderRow(name,source,answer,request,language){
    const block=node('div'),head=node('div',undefined,'spread'),text=node('code'),details=node('details');
    const isSource=!answer,body=isSource?source:answer.text;
    const grade=isSource?'':answer[key()]==null?(answer.text?t('No glyph','Нет знака в шрифте'):statuses[answer.state]||'—'):answer[key()]===1?t('Match','Совпало'):t('Difference','Различие');
    text.lang=language;head.append(node('span',name),node('small',grade));block.append(head);
    if(body){highlight(source,body,text);block.append(text)}
    details.append(node('summary',isSource?t('Character codes','Коды знаков'):t('Request and character codes','Запрос и коды знаков')));
    if(request){
      const [sys,user]=request;
      details.append(node('small',t('System','Системная инструкция')),node('pre',sys||'—'),node('small',t('User','Запрос')),node('pre',user+source));
    }
    if(body)details.append(node('small',t('Exact text','Точная запись')),node('pre',JSON.stringify(body)),node('pre',codes(body)));
    if(body&&text.querySelector('mark')?.textContent==='∅'&&!body.includes('∅'))details.append(node('small',t('∅ marks a deletion in the display only.','∅ обозначает пропуск только при показе.')));
    block.append(details);record.append(block);
  }
  function show(update=false) {
    record.replaceChildren();const count=items.length;
    elem('back').disabled=!count||page<=0;elem('next').disabled=!count||page>=count-1;
    position.max=String(count||1);position.disabled=!count;position.value=count?String(page+1):'';
    elem('count').textContent='/ '+fmt(count);permalink.hidden=!count;
    if(!count){message.textContent=t('No lines for this selection.','Для этого выбора строк нет.');return}
    const {lines,panel,summary,windowed,retest,losses,revision,again,prior}=data,i=items[page], [l,s,g]=lines[i];
    const h='#line/'+[series.value,model.value,sample.value,key(),i,subset.value].join('/');
    permalink.href=h;languageLink.href=languagePath+h;
    if(update||location.hash.startsWith('#line/'))history.replaceState(null,'',h);
    message.textContent=[model.selectedOptions[0].textContent,prior?'2.16':summary.version,l.toUpperCase(),title[g]||g,'ID '+i].join(' · ');
    renderRow(t('Source','Исходная строка'),s,null,null,l);
    const draw=(label,r,k,v=summary)=>{if(r)renderRow(label,s,r,[v.rules[l][k],v.copy[l]],l)};
    if(prior){
      draw('2.17',panel.arms[3][i],3);draw('2.17.1',again?.[i],3,revision);
    }else{
      draw(summary.version,panel.arms[2][i],2);
      if(retest)draw('2.17.1 · '+t('replay','повтор'),retest.arms[3][i],3,revision);
      draw(t('User only','Только запрос'),panel.arms[0][i],0);
      if(windowed)draw(t('User only · 1,024 tokens','Только запрос · 1 024 токена'),windowed[i],0);
      draw(t('Copy directions','Только копирование'),panel.arms[1][i],1);
    }
  }
  function filter(target=null,update=false){
    if(!data)return;
    const {lines,panel,losses,prior}=data;
    items=Object.keys(lines).map(Number).filter(i=>{
      const [l,s,g]=lines[i];
      if((sample.value!=='all'&&sample.value!==l)||!s.includes(find.value))return false;
      const tag=subset.value;
      if(prior)return tag==='old'||losses.has(i);
      const r=panel.arms[2][i],c=panel.arms[0][i];
      switch(tag){
        case 'full':return true;
        case 'paired':return !!c;
        case 'different':return r?.[key()]===0;
        case 'excluded':return r?.[key()]==null;
        case 'gain':return r?.[key()]===1&&c?.[key()]===0;
        case 'lossNow':return r?.[key()]===0&&c?.[key()]===1;
        default:return tag===g;
      }
    });
    if(target!==null&&!items.includes(target)&&lines[target]){
      subset.value=prior?'old':'full';sample.value='all';find.value='';tables();filter(target,update);return;
    }
    page=Math.max(0,items.indexOf(target));show(update);
  }
  async function open(target=null,update=false) {
    loaded=true;const epoch=++sequence;data=null;
    const prior=['old','loss'].includes(subset.value);
    if(prior)series.value='0';
    tables();const b=series.value==='1',folder=b?'follow/':'',m=model.value;
    message.textContent=t('Loading lines…','Загрузка строк…');record.replaceChildren();permalink.hidden=true;
    try{
      const [raw,panel,summary,windowed,retest,revision,old,r]=await Promise.all([
        load(prior?'legacy':folder+'inputs'),load(folder+m),load(folder+'summary'),
        m==='1'&&!prior?load('window'):null,!b&&!prior?load('follow/'+m):null,!b?load('follow/summary'):null,
        prior?load('revisit'):null,prior?load('regression'):null]);
      if(epoch!==sequence)return;
      const lines=prior?Object.fromEntries(raw.map(([i,l,s])=>[i,[l,s,'old']])):raw.lines;
      const lost=r?.models.find(row=>row.index===Number(m))?.all[key()].lost216;
      data={prior,lines,panel,summary,windowed:windowed?.[series.value].records,retest,revision,
        losses:new Set(lost?[...lost.sameIds,...lost.differentIds,...lost.missingIds]:[]),
        again:old?.models.find(row=>row.index===Number(m))?.records};
      filter(target,update);
    }catch(e){
      if(epoch!==sequence)return;
      message.replaceChildren(node('span',t('Could not open these rows. ','Строки не загрузились. ')));
      const retry=node('button',t('Retry','Повторить'));retry.onclick=()=>open(target,update);message.append(retry);
    }
  }
  function readHash(){
    const parts=location.hash.split('/');
    if(parts[0]!=='#line'||parts.length!==7)return false;
    const fields=[series,model,sample,metric,null,subset],vals=parts.slice(1);
    if(fields.some((el,n)=>el?!Array.from(el.options).some(o=>o.value===vals[n]):!/^([0-9]{1,4}|any)$/.test(vals[n])))return false;
    fields.forEach((el,n)=>{if(el)el.value=vals[n]});find.value='';
    open(vals[4]==='any'?null:Number(vals[4]));reader.focus({preventScroll:true});reader.scrollIntoView({block:'start'});return true;
  }
  for(const e of [series,sample,metric,model,subset])e.onchange=()=>{
    if(e===series&&['loss','old'].includes(subset.value))subset.value='paired';
    if(e===subset)find.value='';
    tables();if(loaded||e===model||e===subset)open(null,false);
  };
  elem('back').onclick=()=>{if(data&&page>0){--page;show(true)}};
  elem('next').onclick=()=>{if(data&&page+1<items.length){++page;show(true)}};
  position.onchange=()=>{if(data&&items.length){page=Math.min(items.length-1,Math.max(0,Math.floor(Number(position.value)||1)-1));show(true)}};
  find.oninput=()=>filter();window.addEventListener('hashchange',readHash);
  tables();document.documentElement.classList.add('live');
  if(!readHash()){
    if('IntersectionObserver'in window){
      const io=new IntersectionObserver(entries=>{if(entries.some(e=>e.isIntersecting)){io.disconnect();if(!loaded)open()}},{rootMargin:'360px'});
      io.observe(reader);
    }else open();
  }
})();
