(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const config = JSON.parse($('index').textContent);
  const {groups, models, topics, rules, kinds, modeNames, chunk, files} = config;
  const lang = document.documentElement.lang, ru = lang === 'ru';
  const t = (en, r) => ru ? r : en;
  const names = ru
    ? ['Копия', 'Операция', 'Недостаточно данных', 'Достаточно данных']
    : ['Copy', 'Operation', 'Insufficient evidence', 'Sufficient evidence'];
  for (const m of models) {
    for (const key of Object.keys(m.lexical)) m.lexical[key]=new Set(m.lexical[key]);
    for (let a=0;a<3;a++) {
      const set=new Set();
      for (let i=0;i<kinds.length;i++) if(kinds[i]==='2' && m.state[3*i+a]==='0') set.add(Math.floor(i/4));
      m.lexical['other'+a]=set;
    }
  }
  const states = {
    '1': t('Match', 'Совпадение'), '0': t('Difference', 'Различие'),
    e: t('Service error', 'Ошибка сервиса'), l: t('Token limit', 'Лимит токенов'),
    z: t('Empty reply', 'Пустой ответ'), w: t('Withheld', 'Скрыто'),
    '?': t('Missing', 'Пропуск'), '-': t('Outside the sample','Вне выборки'),
    '_': t('Mode not run', 'Режим не запускался')
  };
  const locale = $('locale'), other = locale.pathname;
  const node = (tag, text, cls) => {
    const element = document.createElement(tag);
    if (text !== undefined) element.textContent = text;
    if (cls) element.className = cls;
    return element;
  };
  const link = (href, text) => {
    const a = node('a', text);
    a.setAttribute('href', href);
    return a;
  };
  const button = (txt, handler, cls = '') => {
    const b = node('button', txt, cls);
    b.type = 'button';
    b.onclick = handler;
    return b;
  };
  const fragment = (...arr) => {
    const f = document.createDocumentFragment();
    f.append(...arr);
    return f;
  };
  const anchor = (model, id, mode) =>
    '#case/' + model.key + '/' + id + (mode === null || mode === undefined ? '' : '/' + mode);
  const code = (m, id, a) => m.state[3 * id + a];
  const assigned = (m, g) => code(m, g*4, 0) !== '-';
  const quartet = (m, g, a) => {
    const pos = g * 12 + a;
    return m.state[pos] + m.state[pos+3] + m.state[pos+6] + m.state[pos+9];
  };
  const complete = str => /^[01]{4}$/.test(str);
  const pass = str => str === '1111';
  const cohort = (l, topic) => groups.reduce((ids, [s, u], g) => {
    if ((l === '*' || l === s) && (topic === '*' || Number(topic) === u)) ids.push(g);
    return ids;
  }, []);
  const change = (m, g, control) => {
    const a = quartet(m,g,control), b = quartet(m,g,2);
    return complete(a) && complete(b) ? Number(pass(b)) - Number(pass(a)) : null;
  };

  // Only presentation counts are rewritten. Requests, identifiers, code and
  // replies are immutable, including digits that appear in their text.
  const small = (ru ? 'ноль один два три четыре пять шесть семь восемь девять десять одиннадцать двенадцать тринадцать четырнадцать пятнадцать шестнадцать семнадцать восемнадцать девятнадцать' :
    'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen').split(' ');
  const tens = (ru ? '  двадцать тридцать сорок пятьдесят шестьдесят семьдесят восемьдесят девяносто' :
    '  twenty thirty forty fifty sixty seventy eighty ninety').split(' ');
  const hundreds = ' сто двести триста четыреста пятьсот шестьсот семьсот восемьсот девятьсот'.split(' ');
  function words(n) {
    if (!(Number.isInteger(n) && n >= 0 && n < 1000000)) return String(n);
    if (!n) return small[0];
    const parts = [];
    function group(x, feminine) {
      const h = Math.floor(x/100);
      if (h) parts.push(ru ? hundreds[h] : small[h] + ' hundred');
      x %= 100;
      if (x >= 20) {
        const top = tens[Math.floor(x/10)];
        x %= 10;
        if (!ru) { parts.push(top + (x ? '-' + small[x] : '')); return; }
        parts.push(top);
      }
      if (x) parts.push(ru && feminine && x < 3 ? x === 1 ? 'одна' : 'две' : small[x]);
    }
    const k = Math.floor(n/1000);
    if (k) {
      group(k,true);
      parts.push(!ru ? 'thousand' : k%100 >= 11 && k%100 <= 14 ? 'тысяч' :
                 k%10 === 1 ? 'тысяча' : k%10 >= 2 && k%10 <= 4 ? 'тысячи' : 'тысяч');
    }
    group(n%1000,false); return parts.join(' ');
  }
  const digits = n => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, t(',', '\u202f'));
  let written = false;
  const n = v => {
    const b = node('span', written ? words(v) : digits(v));
    b.dataset.number = v; return b;
  };
  const ratio = (a,b) => fragment(n(a),node('span',' / ','slash'),n(b));
  $('numbers').onclick = () => {
    written = !written;
    document.documentElement.classList.toggle('written',written);
    $('numbers').setAttribute('aria-pressed', String(written));
    $('numbers').textContent = written ? t('Show digits', 'Показать цифры') : t('Write counts in words','Записать числа словами');
    for (const el of document.querySelectorAll('[data-number]')) {
      const v = Number(el.dataset.number);
      el.textContent = written ? words(v) : digits(v);
    }
  };
  const prefers = window.matchMedia('(prefers-color-scheme:dark)');
  const dark = () => (document.documentElement.dataset.mode || (prefers.matches ? 'dark' : 'light')) === 'dark';
  const applyTheme = () => $('theme').setAttribute('aria-pressed', String(dark()));
  if (prefers.addEventListener) prefers.addEventListener('change',applyTheme);
  $('theme').onclick = () => {
    const mode = dark() ? 'light' : 'dark';
    document.documentElement.dataset.mode = mode;
    try { sessionStorage.setItem('beforeword.bench.theme',mode); } catch {}
    applyTheme();
  };
  applyTheme();

  function row(headings, head, cells) {
    const tr = node('tr'), th = node('th');
    th.scope = 'row'; th.append(head); tr.append(th);
    cells.forEach((v, j) => {
      const td = node('td');
      td.dataset.label = headings[j+1]; td.append(v); tr.append(td);
    });
    return tr;
  }
  function table(headings, rows) {
    const root = node('table'), head = node('thead'), tr = node('tr'), tbody = node('tbody');
    for (const title of headings) {
      const th = node('th',title); th.scope = 'col'; tr.append(th);
    }
    head.append(tr); tbody.append(...rows); root.append(head,tbody); return root;
  }
  function score(m, gs, mode) {
    const byTask = [0,0,0,0], statuses = {'0':0,'1':0,'?':0,e:0,l:0,z:0,w:0};
    let same = 0, lost = 0;
    for (const g of gs) {
      const q = quartet(m, g, mode);
      if (!complete(q)) ++lost;
      if (pass(q)) ++same;
      for (let j=0; j<4; j++) {
        ++statuses[q[j]];
        if (q[j]==='1') ++byTask[Number(kinds[4*g+j])];
      }
    }
    return {same,lost,byTask,statuses};
  }
  function taskOf(g,kind) { return 4*g+kinds.slice(4*g,4*g+4).indexOf(String(kind)); }
  function firstRelevant(m,g,tag,preferred=0) {
    if (Object.hasOwn(m.lexical,tag)) return taskOf(g,tag.startsWith('halt')?3:2);
    const items=[preferred,0,1,2,3].map(k=>taskOf(g,k));
    return items.find(id=>{
      const q=m.state.slice(3*id,3*id+3);
      if (tag==='changed') return q.includes('0');
      if (tag==='miss') return /[elzw?]/.test(q);
      if (tag==='diff2') return q[2]==='0';
      if (tag.startsWith('gain')) return q[Number(tag.at(-1))]==='0';
      if (tag.startsWith('loss')) return q[2]==='0';
      return true;
    }) ?? items[0];
  }
  const inCommon = g => models.every(m=>assigned(m,g));
  const allSame = groups.every((_,g)=>inCommon(g)||!models.some(m=>assigned(m,g)));
  $('commonWrapper').hidden = $('readerCommonWrapper').hidden = allSame;
  function results() {
    const l = $('scoresLanguage').value, topic = $('scoresTopic').value;
    const selectedSets = cohort(l,topic), shared = selectedSets.filter(inCommon);
    const all = $('common').checked ? shared : selectedSets;
    $('commonNote').replaceChildren(t('Shared sets','Общих комплектов'),' · ',n(shared.length));
    const body = $('scoresBody'), pairs = $('pairs'), coverage = $('coverage');
    const patterns=$('patterns');
    body.replaceChildren(); pairs.replaceChildren(); coverage.replaceChildren(); patterns.replaceChildren();
    const headline = [t('Model','Модель'), ...modeNames];
    const pairsHead = [t('Control','Контроль'), t('Pairs','Пар'), t('Control → beforeword','Контроль → beforeword'), t('Gains','Прирост'), t('Losses','Потери')];
    const tasksHead = [t('Mode','Режим'), ...names];
    const patternHead = [t('Mode','Режим'), t('All differences from HALT','Все отличия от HALT'), t('Of these, digits only','Из них только цифры'), t('HALT for digits','HALT вместо цифр')];
    for (const m of models) {
      const ids = all.filter(g => assigned(m,g)), total = ids.length;
      const jump = (g, tag, mode) => anchor(m, firstRelevant(m,g,tag), mode) + '?' + new URLSearchParams({l,t:topic,f:tag,...($('common').checked?{s:'common'}:{})});
      const modelLink = total ? link(jump(ids[0],'assigned'), m.name+' ↘') : m.name;
      const parts = m.modes.map(a => [a, score(m,ids,a)]);
      const counts = new Map(parts);
      const totals = [0,1,2].map(a => {
        if (!counts.has(a)) return t('Not run','Без запуска');
        if (!total) return t('No sets','Нет комплектов');
        const {same,lost} = counts.get(a);
        const f = ratio(same,total);
        if (lost) {
          const label = node('small');
          label.append(t('Incomplete sets','Неполных комплектов'),' · ',n(lost));
          f.append(label);
        }
        return f;
      });
      body.append(row(headline,fragment(modelLink,node('small',m.provider)),totals));
      if (!total) continue;
      const pairedRows = [];
      for (const a of [0,1]) {
        if (!counts.has(a) || !counts.has(2)) continue;
        let off=0,on=0,both=0;
        const gains=[], losses=[];
        for (const g of ids) {
          const delta=change(m,g,a);
          if (delta===null) continue;
          ++both; off += Number(pass(quartet(m,g,a))); on += Number(pass(quartet(m,g,2)));
          if (delta>0) gains.push(g);
          if (delta<0) losses.push(g);
        }
        const picked = (list,tag) => {
          if (!list.length) return n(0);
          const aNode = link(jump(list[0],tag+a));
          aNode.append(n(list.length),' ↘');
          return aNode;
        };
        pairedRows.push(row(pairsHead,modeNames[a],[n(both),fragment(n(off),' → ',n(on)),
          picked(gains,'gain'),picked(losses,'loss')]));
      }
      if (pairedRows.length) pairs.append(node('h4', m.name),table(pairsHead, pairedRows));
      const bars = m.modes.map(a=>row(patternHead,modeNames[a],['other','digits','halt'].map(prefix=>{
        const tag=prefix+a, found=ids.filter(g=>m.lexical[tag].has(g));
        if (!found.length) return n(0);
        const open=link(jump(found[0],tag));
        open.append(n(found.length),' ↘');return open;
      })));
      patterns.append(node('h4',m.name),table(patternHead,bars));
      const rows = parts.map(([mode,{byTask}]) => row(tasksHead,modeNames[mode],byTask.map(v=>ratio(v,total))));
      coverage.append(node('h4',m.name),table(tasksHead,rows));
      for (const [mode,{statuses}] of parts) {
        const grid = node('div',undefined,'status-grid');
        for (const key of ['1','0','?','e','l','z','w']) {
          const block = node('div'), label=node('b');
          label.append(n(statuses[key])); block.append(node('small',states[key]),label); grid.append(block);
        }
        coverage.append(node('p',modeNames[mode]),grid);
      }
    }
    if (!pairs.childElementCount) pairs.append(node('p',t('No paired runs for this selection.', 'Для этого выбора нет парных прогонов.')));
    if (!patterns.childElementCount) patterns.append(node('p',t('No assigned sets.', 'Назначенных комплектов нет.')));
    if (!coverage.childElementCount) coverage.append(node('p',t('No assigned sets.', 'Назначенных комплектов нет.')));
  }
  $('scoresLanguage').onchange = $('scoresTopic').onchange = $('common').onchange = results;
  $('resetScores').onclick = () => {
    $('scoresLanguage').value = $('scoresTopic').value = '*'; $('common').checked=false; results();
  };
  results();

  // Preserve the exact string in textContent. A pure deletion is shown with
  // a CSS symbol. Character-level alignment is a visual aid, never a score.
  const split = text => Array.from(text);
  const codes = s => split(s).map(c=>'U+'+c.codePointAt(0).toString(16).toUpperCase().padStart(4,'0')).join(' ');
  function diff(before, after, root) {
    if (before === after) { root.textContent=after; return; }
    const a=split(before), b=split(after);
    let first=0, final=0;
    while (first<Math.min(a.length,b.length) && a[first]===b[first]) first++;
    while (final<Math.min(a.length,b.length)-first && a.at(-1-final)===b.at(-1-final)) final++;
    root.append(b.slice(0,first).join(''));
    const x=a.slice(first,a.length-final), y=b.slice(first,b.length-final);
    const mark = (removed, added) => {
      if (!removed.length && !added.length) return;
      const label=node('mark',added.join(''));
      if (!added.length) {
        label.className='removed';
        label.setAttribute('aria-label', t('Deletion','Пропуск'));
      }
      if (removed.length) label.title=t('Expected','Ожидалось')+' · '+JSON.stringify(removed.join(''));
      root.append(label);
    };
    if (!x.length || !y.length || (x.length+1)*(y.length+1) > 65536) mark(x,y);
    else {
      const dp=Array.from({length:x.length+1},()=>new Uint16Array(y.length+1));
      for (let i=x.length-1; i>=0; i--) for (let j=y.length-1; j>=0; j--)
        dp[i][j]=x[i]===y[j] ? 1+dp[i+1][j+1] : Math.max(dp[i+1][j],dp[i][j+1]);
      let i=0, j=0;
      while (i<x.length || j<y.length) {
        const k=i,l=j;
        while ((i<x.length || j<y.length) && x[i]!==y[j]) {
          if (i===x.length || j<y.length && dp[i][j+1]>dp[i+1][j]) j++;
          else i++;
        }
        mark(x.slice(k,i),y.slice(l,j));
        const start=j;
        while (i<x.length && j<y.length && x[i]===y[j]) { i++; j++; }
        if (j>start) root.append(y.slice(start,j).join(''));
      }
    }
    if (final) root.append(b.slice(-final).join(''));
  }

  const cache = new Map();
  async function getChunk(group) {
    const part = Math.floor(group/chunk);
    if (!cache.has(part)) {
      const [filename,expected] = files[part];
      const task = fetch('/benchmark/218/data/' + filename).then(async r => {
        if (!r.ok) throw Error('No records');
        const bytes = await r.arrayBuffer();
        if (window.crypto?.subtle) {
          const digest = await crypto.subtle.digest('SHA-256', bytes);
          const actual = Array.from(new Uint8Array(digest), c=>c.toString(16).padStart(2,'0')).join('');
          if (actual !== expected) throw Error('Data checksum mismatch');
        }
        const d = JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes));
        if (d.offset!==part*chunk*4 || !d.rows || !d.answers) throw Error('Invalid chunk');
        return d;
      }).catch(e=>{ cache.delete(part);throw e; });
      if (cache.size >= 10) cache.delete(cache.keys().next().value);
      cache.set(part,task);
    }
    return cache.get(part);
  }
  function copyButton(value, title) {
    let restore;
    const copy=button(t('Copy link','Скопировать ссылку'), async () => {
      clearTimeout(restore);
      try {
        await navigator.clipboard.writeText(new URL(value, location.href).href);
        copy.textContent=t('Link copied','Ссылка скопирована');
        $('notice').textContent=copy.textContent;
        restore=setTimeout(()=>{copy.textContent=t('Copy link','Скопировать ссылку');},2000);
      } catch {
        $('fallback').hidden=false;
        $('manual').value=new URL(value,location.href).href;
        $('manual').focus();$('manual').select();
      }
    },'text-button');
    copy.setAttribute('aria-label',copy.textContent+' · '+title);
    return copy;
  }
  function answer(m, id, mode, focus, language, expected, raw) {
    const flag=code(m,id,mode), isAssigned=flag!=='-' && flag!=='_';
    const text=flag==='1' ? expected : raw;
    if (flag==='0' && (typeof text!=='string' || text===expected)) throw Error('Invalid difference');
    const box=node('article',undefined,'answer'+(focus===mode ? ' highlight':''));
    box.id='answer-'+mode;
    box.tabIndex=-1;
    box.setAttribute('aria-label',modeNames[mode]);
    const head=node('div',undefined,'answer-header');
    head.append(node('b',modeNames[mode]));
    if (isAssigned) {
      const matches=Array.from(quartet(m,Math.floor(id/4),mode)).filter(ch=>ch==='1').length;
      const label=node('small');
      label.append(ratio(matches,4));
      label.title=t('Exact matches in this set','Совпадения в этом комплекте');
      head.append(label);
    }
    const status=node('span',states[flag],'status'+(flag==='1' ? ' match' : flag==='0' ? ' different' : ''));
    box.append(head,status);
    const present = typeof text==='string';
    if (present) {
      const body=node('code');
      body.lang=language;
      if (flag==='0') diff(expected,text,body);
      else body.textContent=text;
      box.append(body);
    } else {
      box.append(node('p',isAssigned?t('No complete reply to compare.','Нет полного ответа для сравнения.'):
        t('This combination was not assigned.','Такое сочетание не назначено.'),'no-text'));
    }
    const details=node('details');
    details.append(node('summary',t('Instruction and characters','Инструкция и знаки')));
    const add=(label,s,l=language) => {
      const body=node('pre',s);body.lang=l;details.append(node('small',label),body);
    };
    const rule=rules[language][mode];
    if (rule) add(t('Additional instruction','Дополнительная инструкция'),rule);
    else details.append(node('small',t('No additional instruction','Без дополнительной инструкции')));
    add(t('Expected · JSON','Ожидалось · JSON'),JSON.stringify(expected));
    add(t('Expected · code points','Ожидалось · коды знаков'),codes(expected));
    if (present) {
      add(t('Reply · JSON','Ответ · JSON'),JSON.stringify(text));
      add(t('Reply · code points','Ответ · коды знаков'),codes(text));
    }
    box.append(details);
    const tools=node('div',undefined,'tools'), href=anchor(m,id,mode);
    const direct=link(href,t('This reply','Этот ответ')+' ↗');
    if (!isAssigned || !present) direct.textContent=t('This mode','Этот режим')+' ↗';
    direct.setAttribute('aria-label',direct.textContent+' · '+modeNames[mode]);
    tools.append(direct,copyButton(href,modeNames[mode]));box.append(tools);
    return box;
  }
  // Fully paired records. Show only the changed line if the rest is byte-for-byte
  // identical; otherwise show the complete prompt in each column.
  function pairView(m,id,slab,language,expanded) {
    const g=Math.floor(id/4);
    const pair=[2,3].map(kind=>taskOf(g,kind));
    const lines=pair.map(q=>slab.rows[q-slab.offset][0].split('\n'));
    const changed=lines[0].map((v,i)=>v===lines[1][i]?-1:i).filter(i=>i>=0);
    const single=changed.length===1 && lines[0].length===lines[1].length;
    const texts=lines.map(arr=>single ? arr[changed[0]] : arr.join('\n'));
    const details=node('details',undefined,'pair');
    details.open=expanded;
    const summary=node('summary',single ? t('One line changed. Compare the two replies','Изменилась одна строка. Сравнить ответы') :
      t('Compare the two premises and replies','Сравнить условия и ответы'));
    const block=node('div',undefined,'variants');
    details.append(summary,block);
    for (let j=0;j<2;j++) {
      const r=pair[j], idx=r-slab.offset, expected=slab.rows[idx][1];
      const side=node('div');
      const header=node('div',undefined,'spread');
      header.append(node('b',names[kinds[r]]),link(anchor(m,r)+'?pair=1','ID '+r+' ↗'));
      const line=node('code',undefined,'premise');
      line.lang=language;
      const before=texts[1-j],after=texts[j];
      let l=0,h=0;
      const x=split(before),y=split(after);
      while(l<Math.min(x.length,y.length)&&x[l]===y[l])l++;
      while(h<Math.min(x.length,y.length)-l&&x.at(-1-h)===y.at(-1-h))h++;
      line.append(y.slice(0,l).join(''),node('mark',y.slice(l,y.length-h).join('')),y.slice(y.length-h).join(''));
      const values=node('div',undefined,'values');
      const add=(label,value,cls='')=>{
        const entry=node('div',undefined,'spread');
        const word=node('code',value,cls);
        word.lang=language;
        entry.append(node('small',label),word);values.append(entry);
      };
      add(t('Expected','Ожидалось'),expected);
      for (let a=0;a<3;a++){
        const flag=code(m,r,a);
        add(modeNames[a],flag==='1'?expected:flag==='0'?slab.answers[m.key][3*idx+a]:states[flag],flag==='0'?'different':'');
      }
      side.append(header,line,values);block.append(side);
    }
    const title=t('Paired tasks','Парные задания');
    const tools=node('div',undefined,'pairtools');
    const href=anchor(m,id)+'?pair=1';
    tools.append(link(href,title+' ↗'),copyButton(href,title));details.append(tools);
    return details;
  }
  function display(m, id, mode, slab, paired) {
    const i=id-slab.offset, [prompt,expected]=slab.rows[i], language=groups[Math.floor(id/4)][0];
    const question=node('div',undefined,'question');
    question.append(fragment(
      node('small',t('Request','Запрос')+' · ID '+id+' · '+language.toUpperCase())
    ));
    const ask=node('code',prompt,'prompt');
    ask.lang=language;question.append(ask);
    const key=node('div',undefined,'expected'), expectedCode=node('code',expected);
    expectedCode.lang=language;
    key.append(node('small',t('Expected reply','Ожидаемый ответ')),expectedCode);
    question.append(key);
    const answers=node('div',undefined,'answers');
    for (let a=0;a<3;a++) answers.append(answer(m,id,a,mode,language,expected,slab.answers[m.key][3*i+a]));
    const note=t('The fractions count exact matches in this set. Highlighting marks changed text. ∅ marks a deletion in the display only.',
                 'Дробь показывает число точных совпадений в комплекте. Подсветка отмечает изменения. Знак ∅ добавлен только при показе пропуска.');
    const view=[question];
    if (Number(kinds[id])>=2) view.push(pairView(m,id,slab,language,paired));
    view.push(answers,node('p',note,'caption'));
    $('case').replaceChildren(...view);
  }

  const fields=['model','language','topic','filter','readerCommon'].map($);
  const chosen=()=>models.find(m=>m.key===$('model').value);
  let selected=[], rowId=0, pinned=null, active=false, nonce=0;
  function matches(m,g,tag) {
    if (tag==='all') return true;
    if (!assigned(m,g)) return false;
    if (Object.hasOwn(m.lexical,tag)) return m.lexical[tag].has(g);
    const str=m.state.slice(12*g,12*g+12);
    switch(tag) {
      case 'miss': return /[elzw?]/.test(str);
      case 'changed':return str.includes('0');
      case 'diff2':return quartet(m,g,2).includes('0');
      case 'pass2':return pass(quartet(m,g,2));
      case 'gain1': case 'gain0':return change(m,g,Number(tag.at(-1)))===1;
      case 'loss1': case 'loss0':return change(m,g,Number(tag.at(-1)))===-1;
      default:return true;
    }
  }
  function updateFilter() {
    const m=chosen(), tag=$('filter').value;
    selected=cohort($('language').value,$('topic').value).filter(g=>(!$('readerCommon').checked||inCommon(g)) && matches(m,g,tag));
  }
  function setHash(h) {
    locale.href=other+h;
    if (h!==location.hash) history.replaceState(null,'',h);
  }
  function idle() {
    nonce++;
    $('prev').disabled=$('next').disabled=true;
    $('place').textContent='0 / 0';
    $('empty').hidden=false;$('current').hidden=true;
    $('case').replaceChildren();$('share').replaceChildren();$('tabs').replaceChildren();
    $('fallback').hidden=true;$('seek').value='';
    if (location.hash.startsWith('#case/')) setHash('#reader');
  }
  function selectCurrent(m, id, prioritize=false, relevant=false) {
    updateFilter();
    const g=Math.floor(id/4);
    if (!selected.includes(g) && prioritize) {
      $('language').value=$('topic').value='*';
      $('readerCommon').checked=false;
      $('filter').value=assigned(m,g)?'assigned':'all'; updateFilter();
    }
    if (!selected.length) return null;
    if (selected.includes(g)) return relevant ? firstRelevant(m,g,$('filter').value,kinds[id]):id;
    return firstRelevant(m,selected[0],$('filter').value,kinds[id]);
  }
  function moveFocus(target) {
    target.focus({preventScroll:true});
    target.scrollIntoView({block:'start'});
  }
  async function show(id, mode=null, {write=true,scroll=false,keep=false,relevant=false,paired=false}={}) {
    active=true;
    const m=chosen();
    const row=selectCurrent(m,id,keep,relevant);
    if (row===null) {idle();return;}
    rowId=row;pinned=mode;
    const g=Math.floor(row/4), ix=selected.indexOf(g), [language,topic]=groups[g];
    const epoch=++nonce;
    $('empty').hidden=true;$('current').hidden=false;$('fallback').hidden=true;
    $('prev').disabled=ix===0;$('next').disabled=ix===selected.length-1;
    $('place').textContent=digits(ix+1)+' / '+digits(selected.length);
    $('seek').value=row;
    $('meta').textContent=[m.name,topics[topic][lang],language.toUpperCase(),t('Set','Комплект')+' '+g].join(' · ');
    $('notice').textContent=$('meta').textContent+' · '+names[kinds[row]];
    const path=anchor(m,row);
    $('share').replaceChildren(link(path,t('All three modes','Все три режима')+' ↗'),copyButton(path,t('Task','Задание')+' '+row));
    const tabs=$('tabs'), wasTab=tabs.contains(document.activeElement);
    tabs.replaceChildren();
    for (let j=0;j<4;j++) {
      const target=taskOf(g,j);
      const b=button(names[kinds[target]],()=>show(target));
      b.setAttribute('aria-pressed',String(target===row));
      b.setAttribute('aria-controls','case');
      tabs.append(b);
    }
    if (wasTab) tabs.children[Number(kinds[row])].focus({preventScroll:true});
    if (write) {
      const params=new URLSearchParams();
      if (paired) params.set('pair','1');
      if ($('readerCommon').checked) params.set('s','common');
      if ($('language').value!=='*') params.set('l',$('language').value);
      if ($('topic').value!=='*') params.set('t',$('topic').value);
      if ($('filter').value!=='assigned') params.set('f',$('filter').value);
      setHash(anchor(m,row,mode)+(params.toString() ? '?'+params.toString() : ''));
    }
    const msg=$('loading');
    msg.hidden=false;msg.textContent=t('Opening the record…','Загрузка записи…');
    $('case').replaceChildren();
    if (scroll) moveFocus($('reader'));
    try {
      const data=await getChunk(g);
      if (epoch!==nonce) return;
      display(m,row,mode,data,paired);
      msg.hidden=true;
      if (scroll && mode!==null) moveFocus($('answer-'+mode));
      else if (scroll && paired && $('case').querySelector('.pair')) moveFocus($('case').querySelector('.pair summary'));
    } catch {
      if (epoch!==nonce) return;
      msg.replaceChildren(t('Could not open this record.','Не удалось открыть запись.'),
        button(t('Retry','Повторить'),()=>show(row,mode,{scroll,keep:true,paired})));
    }
  }
  function move(step) {
    const ix=selected.indexOf(Math.floor(rowId/4));
    if (ix<0 || selected[ix+step]===undefined) return;
    show(firstRelevant(chosen(),selected[ix+step],$('filter').value,kinds[rowId]),pinned);
  }
  $('prev').onclick=()=>move(-1);
  $('next').onclick=()=>move(1);
  $('go').onclick=()=>{
    const v=$('seek').value;
    if (!/^\d{1,4}$/.test(v) || Number(v)>=groups.length*4) {
      $('seek').setCustomValidity(t('Use a task ID from 0 to ','Введи ID задания от 0 до ')+(groups.length*4-1));
      $('seek').reportValidity();return;
    }
    $('seek').setCustomValidity('');
    show(Number(v),null,{keep:true});
  };
  $('seek').oninput=()=>$('seek').setCustomValidity('');
  $('seek').onkeydown=e=>{ if (e.key==='Enter') $('go').click(); };
  $('reset').onclick=()=>{
    $('language').value=$('topic').value='*';$('filter').value='assigned';$('readerCommon').checked=false;
    show(taskOf(0,0));
  };
  fields.forEach(el=>el.onchange=()=>show(rowId,el.id==='model'?pinned:null,{relevant:el.id==='filter'}));
  function parseHash() {
    const h=location.hash;
    locale.href=other+h;
    if (h==='#reader' && !active) { show(taskOf(0,0),null,{write:false});return true; }
    const match=/^#case\/([A-Za-z0-9_.-]+)\/(\d{1,4})(?:\/([0-2]))?(?:\?(.*))?$/.exec(h);
    if (!match || !models.some(m=>m.key===match[1]) || Number(match[2])>=groups.length*4) return false;
    const p=new URLSearchParams(match[4]||'');
    $('model').value=match[1];
    $('readerCommon').checked=p.get('s')==='common';
    for (const [key,name,initial] of [['l','language','*'],['t','topic','*'],['f','filter','assigned']]) {
      const val=p.get(key), el=$(name);
      el.value=Array.from(el.options).some(o=>o.value===val)?val:initial;
    }
    show(Number(match[2]),match[3]===undefined?null:Number(match[3]),{scroll:true,keep:true,paired:p.get('pair')==='1'});
    return true;
  }
  addEventListener('hashchange',parseHash);
  document.documentElement.classList.add('live');
  if (!parseHash()) {
    if ('IntersectionObserver' in window) {
      const observer=new IntersectionObserver(rows=>{
        if (rows.some(x=>x.isIntersecting)) {
          observer.disconnect();
          if (!active) show(taskOf(0,0),null,{write:false});
        }
      },{rootMargin:'240px'});
      observer.observe($('reader'));
    } else show(taskOf(0,0),null,{write:false});
  }
})();

