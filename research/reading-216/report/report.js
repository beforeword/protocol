(() => {
  'use strict';
  const elem = id => document.getElementById(id);
  const all = selector => [...document.querySelectorAll(selector)];
  const ru = document.documentElement.lang === 'ru';
  const t = (en,other) => ru ? other : en;
  const fmt = n => n.toLocaleString(ru ? 'ru-RU' : 'en-US');
  const model = elem('model'), sample = elem('sample'), measure = elem('measure');
  const record = elem('record'), query = elem('query'), filter = elem('filter'), seed = elem('seed');
  const counter = elem('counter'), status = elem('status');
  const base = '/benchmark/216/data/';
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
  function addOption(menu,key,title) {
    const opt=node('option',title);
    opt.value=String(key);
    menu.append(opt);
  }
  const filters = [
    ['all',t('All lines','Все строки')],
    ['paired',t('Graded in both conditions','Две оценки')],
    ['gain',t('Matched only with instruction','Совпало только с инструкцией')],
    ['loss',t('Matched only without','Совпало только без неё')],
    ['ink',t('Same marks, different Unicode','Те же начертания, другой Unicode')],
    ['different',t('Different with instruction','Различие с инструкцией')],
    ['ungraded',t('Ungraded with instruction','Нет оценки с инструкцией')]
  ];
  filters.forEach(([id,title])=>addOption(filter,id,title));
  const withRule=t('With instruction','С инструкцией'),withoutRule=t('Without instruction','Без инструкции');
  const sourceName=t('Source line','Исходная строка'),writeName=t('Generated line','Ответ модели');
  const copyName=t('Copy with instruction','Копия с инструкцией');
  const noRecord=t('No record available','Нет записи');
  const marks=t('Marks','Начертания');
  const reason={
    error:t('Service error','Ошибка сервиса'), length:t('Token limit reached','Достигнут лимит токенов'),
    withheld:t('Reply withheld','Ответ скрыт'), missing:noRecord
  };
  const word = v => v===1 ? t('same','совпало') : v===0 ? t('different','различие') : t('ungraded','без оценки');
  const code = c => c===undefined ? t('end','конец') : 'U+'+c.codePointAt(0).toString(16).padStart(4,'0').toUpperCase();
  const codeList = s => Array.from(s,code).join(' ');
  function delta(src,reply) {
    const a=Array.from(src),b=Array.from(reply);
    let p=0;
    while(p<a.length && a[p]===b[p]) p++;
    return t('First difference at position ','Первое различие на позиции ')+(p+1)+' · '+code(a[p])+' → '+code(b[p]);
  }
  function line(title,r,lang,original=null,absence=noRecord) {
    const div=node('div',undefined,original===null?'line target':'line');
    const body=node('div');
    div.append(node('div',title,'label'),body);
    if (typeof r?.text!=='string') {
      body.append(node('p',r ? reason[r.state] || t('Reply unavailable','Ответ недоступен') : absence,'empty'));
      return div;
    }
    const pre=node('pre',r.text);
    pre.lang=lang;
    body.append(pre);
    if (r.text==='') body.append(node('p',t('Empty reply','Пустой ответ'),'empty'));
    if (original!==null) {
      body.append(node('span','Unicode · '+word(r.unicode)+'　'+marks+' · '+word(r.marks),'grade'));
      if (r.unicode===0) body.append(node('span',delta(original,r.text),'delta'));
    }
    return div;
  }
  function details(title,items,lang,showCodes=false) {
    const box=node('details',undefined,'record-details'),list=node('dl');
    box.append(node('summary',title),list);
    for(const [label,s] of items) if(typeof s==='string'){
      const group=node('div'),value=node('dd'),pre=node('pre',showCodes?codeList(s):s,showCodes?'codes':'');
      pre.lang=lang;
      value.append(pre);
      group.append(node('dt',label),value);
      list.append(group);
    }
    return box;
  }
  let data,summary,control,active,exact=true,loading=false;
  const selected={'exact':null,'no-exceptions':null};
  let ids=[],pos=-1,ticket=0;
  const page = () => exact ? 'exact':'no-exceptions';
  const metric = () => measure.value;
  const supportedModels = [...model.options].map(o=>o.value);
  const cache = new Map();
  function getJSON(name) {
    if (!cache.has(name)) cache.set(name,fetch(base+name,{credentials:'omit'}).then(response=>{
      if(!response.ok) throw Error();
      return response.json();
    }).catch(e=>{cache.delete(name);throw e;}));
    return cache.get(name);
  }
  function question(lang,original,step) {
    const list=[];
    if(step) list.push([t('Generate','Написать'),step.question]);
    if(typeof original==='string'){
      list.push([t('System · copy','Система · повтор'),summary.rules[lang]]);
      list.push([t('User · copy','Запрос · повтор'),summary.copy[lang]+original]);
    }
    return details(t('Read the prompts','Посмотреть запросы'),list,lang);
  }
  function unicode(items,lang) {
    return details(t('Inspect code points','Сравнить кодовые точки'),items,lang,true);
  }
  function showExact(id) {
    const [lang,src]=data.lines[id],off=active?.control[id],on=active?.lines[id];
    const offMsg=control.has(id)?noRecord:t('Outside the control sample','Вне контрольной выборки');
    record.append(line(sourceName,{text:src},lang),line(withoutRule,off,lang,src,offMsg),line(withRule,on,lang,src));
    record.append(unicode([[sourceName,src],[withoutRule,off?.text],[withRule,on?.text]],lang),question(lang,src));
  }
  function showChain(id) {
    const [lang]=data.seeds[id],chain=active?.recursive[id]||[];
    for(const step of chain) {
      const block=node('div',undefined,'step'),meta=node('div',undefined,'meta');
      const start=node('strong',step.word);
      start.lang=lang;
      meta.append(node('span',t('Step ','Шаг ')+step.depth+' / 4'),start);
      block.append(meta,line(writeName,step.generation,lang));
      const src=step.generation?.text;
      if(typeof src==='string'){
        block.append(line(copyName,step.copy,lang,src),unicode([[writeName,src],[copyName,step.copy?.text]],lang));
      }
      block.append(question(lang,src,step));
      if(step.depth<4 && step.nextWord){
        const next=node('p',t('Next starting word','Следующее слово')+' → ','caption');
        const text=node('strong',step.nextWord);
        text.lang=lang;
        next.append(text);
        block.append(next);
      }
      record.append(block);
    }
    if(chain.length<4){
      const last=chain.at(-1);
      record.append(node('p',last&&!last.nextWord?
        t('The chain stops here. No eligible next word.','Цепочка остановилась. Нет подходящего следующего слова.'):
        chain.length ? t('No record for the next step.','Для следующего шага нет записи.') : noRecord,'notice'));
    }
  }
  function hash() {
    return '#'+[page(),model.value,sample.value,metric(),...(ids[pos]!=null?[ids[pos]]:[])].join('/');
  }
  function sync(write) {
    const suffix=hash();
    languageLink.setAttribute('href',languagePath+suffix);
    if(write) history.replaceState(null,'',suffix);
    elem('fallback')?.remove();
  }
  function render(write) {
    const id=ids[pos];
    status.textContent='';
    record.replaceChildren();
    elem('prev').disabled=pos<=0;
    elem('next').disabled=pos<0||pos>=ids.length-1;
    elem('share').disabled=id==null;
    if(id==null){
      counter.textContent='0';
      status.textContent=t('No entries for this selection.','Для этого выбора нет записей.');
      sync(write);
      return;
    }
    selected[page()]=id;
    const lang=(exact ? data.lines : data.seeds)[id][0];
    counter.textContent=fmt(pos+1)+' / '+fmt(ids.length)+'　·　'+lang.toUpperCase()+'　·　ID '+id;
    if(exact) showExact(id);
    else {seed.value=String(id);showChain(id);}
    sync(write);
  }
  function match(i) {
    const a=active?.lines[i]?.[metric()],b=active?.control[i]?.[metric()];
    switch(filter.value) {
      case 'paired': return a!=null && b!=null;
      case 'gain': return a===1 && b===0;
      case 'loss': return a===0 && b===1;
      case 'ink': return active?.lines[i]?.marks===1 && active?.lines[i]?.unicode===0;
      case 'different': return a===0;
      case 'ungraded': return a==null;
      default: return true;
    }
  }
  function list(wanted,write,strict=false) {
    if(!data||loading) return;
    const items=exact ? data.lines:data.seeds;
    const q=query.value.toLowerCase();
    ids=[];
    items.forEach(([lang,s],id)=>{
      if(sample.value!=='all'&&lang!==sample.value) return;
      if(exact&&(!match(id)||!s.toLowerCase().includes(q))) return;
      ids.push(id);
    });
    if(!exact) {
      ids.sort((x,y)=>items[x][1].localeCompare(items[y][1],sample.value==='ru'?'ru':'en'));
      seed.replaceChildren();
      for(const i of ids) addOption(seed,i,items[i][1]+' · '+items[i][0].toUpperCase());
    }
    pos=ids.indexOf(wanted);
    if(strict && pos<0) {
      render(false);
      status.textContent=t('This link has no matching record. ','По этой ссылке нет подходящей записи. ');
      const start=node('button',t('Show all','Показать все'));
      start.onclick=()=>{resetFilters();list(null,true);};
      status.append(start);
      return;
    }
    if(pos<0&&ids.length){
      if(!exact) pos=ids.findIndex(id=>items[id][1]==='beforeword');
      else if(!q&&filter.value==='all') pos=ids.findIndex(i=>active?.lines[i]?.[metric()]!=null&&active?.control[i]?.[metric()]!=null);
      if(pos<0) pos=0;
    }
    render(write);
  }
  function panel() {
    for(const a of all('[data-page]')){
      if(a.dataset.page===page()) a.setAttribute('aria-current','page');
      else a.removeAttribute('aria-current');
    }
    elem('exact').hidden=!exact;
    elem('no-exceptions').hidden=exact;
    elem('readTitle').textContent=exact?t('Inspect a line','Сравнить строку'):t('Follow a chain','Проследить цепочку');
    elem('seedwrap').hidden=exact;
    elem('querywrap').hidden=elem('filterwrap').hidden=!exact;
    all('[data-set]').forEach(d=>d.hidden=d.dataset.set!==sample.value+'-'+metric());
    all('[data-model]').forEach(a=>a.closest('tr').toggleAttribute('data-selected',a.dataset.model===model.value));
  }
  function focusReader() {
    elem('readTitle').focus({preventScroll:true});
    elem('reader').scrollIntoView({block:'start'});
  }
  async function refresh(wanted,write=false,focus=false,strict=false) {
    const myTicket=++ticket;
    const index=model.value;
    loading=true;
    panel();
    elem('reader').setAttribute('aria-busy','true');
    status.textContent=t('Loading records…','Загрузка записей…');
    record.replaceChildren();
    counter.textContent='';
    for(const id of ['next','prev','seed','share']) elem(id).disabled=true;
    if(focus) focusReader();
    try {
      const [inputs,overview]=await Promise.all([getJSON('inputs.json'),getJSON('summary.json')]);
      if(myTicket!==ticket)return;
      data=inputs;summary=overview;control=new Set(inputs.control);
      const exists=summary.models.some(m=>String(m.index)===index);
      const rows=exists?await getJSON(index+'.json'):null;
      if(myTicket!==ticket)return;
      if(rows && (String(rows.index)!==index||rows.lines.length!==data.lines.length||rows.recursive.length!==data.seeds.length)) throw Error();
      active=rows;
      loading=false;
      elem('seed').disabled=false;
      list(wanted,write,strict);
    } catch {
      if(myTicket!==ticket)return;
      status.textContent=t('The records could not be loaded. ','Загрузить записи не удалось. ');
      const retry=node('button',t('Retry','Повторить'));
      retry.onclick=()=>refresh(wanted,write,false,strict);
      status.append(retry);
    } finally {
      if(myTicket===ticket) elem('reader').removeAttribute('aria-busy');
    }
  }
  function resetFilters() {filter.value='all';query.value='';}
  function navigate() {
    const [name,index,language,mode,number,...extra]=location.hash.slice(1).split('/');
    if(name && !['exact','no-exceptions','exact-reader','no-exceptions-reader'].includes(name)){
      if(!data) refresh(null);
      return;
    }
    exact=!name.startsWith('no-exceptions');
    if(supportedModels.includes(index)) model.value=index;
    if(['en','ru','all'].includes(language)) sample.value=language;
    if(['unicode','marks'].includes(mode)) measure.value=mode;
    const hasID=/^\d{1,5}$/.test(number||'');
    const outcome=exact&&['gain','loss'].includes(number);
    const bad=index!==undefined&&(extra.length>0||!supportedModels.includes(index)||
      !['en','ru','all'].includes(language)||!['unicode','marks'].includes(mode)||
      (number!==undefined&&!hasID&&!outcome));
    const wanted=bad ? -1 : hasID ? Number(number) : selected[page()];
    resetFilters();
    if(outcome) filter.value=number;
    refresh(wanted,false,index!==undefined||name.endsWith('-reader'),bad||hasID);
  }
  function switchPage(isExact) {
    exact=isExact;
    resetFilters();
    refresh(selected[page()],true);
  }
  all('[data-page]').forEach(a=>a.onclick=e=>{
    if(e.ctrlKey||e.metaKey||e.altKey||e.shiftKey)return;
    e.preventDefault();switchPage(a.dataset.page==='exact');
  });
  all('.goto').forEach(a=>a.onclick=e=>{
    if(e.ctrlKey||e.metaKey||e.altKey||e.shiftKey)return;
    e.preventDefault();focusReader();if(!loading)sync(true);
  });
  all('[data-model]').forEach(a=>a.onclick=e=>{
    if(e.ctrlKey||e.metaKey||e.altKey||e.shiftKey)return;
    e.preventDefault();model.value=a.dataset.model;resetFilters();
    if(a.dataset.outcome) filter.value=a.dataset.outcome;
    refresh(a.dataset.outcome?null:selected[page()],true,true);
  });
  for(const el of [model,sample,measure]) el.onchange=()=>{
    if(el===sample)query.value='';
    refresh(selected[page()],true);
  };
  filter.onchange=()=>list(null,true);
  query.oninput=()=>list(null,true);
  seed.onchange=()=>{pos=ids.indexOf(Number(seed.value));render(true);};
  elem('prev').onclick=()=>{if(pos>0){pos--;render(true);}};
  elem('next').onclick=()=>{if(pos<ids.length-1){pos++;render(true);}};
  elem('share').onclick=async()=>{
    sync(true);
    const url=new URL(location.pathname+hash(),location.origin).href;
    try {
      await navigator.clipboard.writeText(url);
      status.textContent=t('Link copied.','Ссылка скопирована.');
    } catch {
      const fallback=node('input');
      fallback.readOnly=true;fallback.id='fallback';fallback.value=url;
      fallback.setAttribute('aria-label',t('Link to the record','Ссылка на запись'));
      status.textContent=t('Copy this link. ','Скопируй ссылку. ');
      status.append(fallback);
      fallback.focus();fallback.select();
    }
  };
  function present(written) {
    document.documentElement.classList.toggle('written',written);
    elem('digits').setAttribute('aria-pressed',String(!written));
    elem('written').setAttribute('aria-pressed',String(written));
    all('[data-written]').forEach(x=>x.textContent=written?x.dataset.written:x.dataset.digits);
  }
  elem('written').onclick=()=>present(true);
  elem('digits').onclick=()=>present(false);
  document.documentElement.classList.add('live');
  addEventListener('hashchange',navigate);
  navigate();
})();
