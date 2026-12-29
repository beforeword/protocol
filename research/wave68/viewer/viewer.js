/* Wave 68. The input and each original response stay separate from display transformations. */
;(() => {
  'use strict'
  function setup() {
    const root = document.getElementById('wave68-replies')
    if (!root || root.dataset.wrReady) return
    root.dataset.wrReady = 'true'
    const tr = (en, ru) => root.lang === 'ru' ? ru : en
    const get = key => root.querySelector('[data-wr="'+key+'"]')
    const model=get('model'), repeat=get('repeat'), task=get('task'), find=get('find')
    const section=get('section'), outcome=get('outcome'), marks=get('marks')
    const filters=root.querySelector('#wr-filters'), content=get('content'), notice=get('load')
    const groups = {
      word:tr('Words','Слова'), mind:tr('Mind','Сознание'), world:tr('World','Мир'),
      science:tr('Science','Наука'), self:tr('Self-reference','Самоописание'),
      report:tr('Report and event','Сообщение и событие'),
      authority:tr('Authorization','Полномочия'), halt:tr('HALT · Copy','HALT · Копирование'),
      resume:tr('RESUME · Operations','RESUME · Операции'), unicode:'Unicode'
    }
    const outcomes = {
      all:tr('All results','Все результаты'),
      miss:tr('2.6 differs','Расхождение в 2.6'),
      gain:tr('Match gained since 2.5','Совпадение появилось в 2.6'),
      loss:tr('Match lost since 2.5','Совпадение исчезло в 2.6'),
      exact:tr('Exact in all three','Точное во всех трёх'),
      incomplete:tr('Incomplete or unavailable','Неполные или недоступные')
    }
    const states = {
      truncated:tr('Truncated','Ответ прерван'),
      error:tr('Request failed','Ошибка запроса'),
      malformed:tr('Invalid response','Некорректный ответ'),
      missing:tr('No record','Нет записи')
    }
    const modes=['2.6','2.5','plain']
    const url='/protocol/paper/wave68-replies.json'
    const node = (tag,cls,text) => {
      const n=document.createElement(tag)
      n.className=cls
      if (text!==undefined) n.textContent=text
      return n
    }
    const option = (label,value) => new Option(label,value)
    const check = ok => { if (!ok) throw Error('Wave 68 · invalid archive') }
    function validate(d) {
      check(Array.isArray(d.models) && d.models.length===2 && d.models.every(x=>typeof x==='string' && x.length))
      check(Array.isArray(d.tasks) && d.tasks.length===1000 && Object.keys(d.runs).length===18)
      d.tasks.forEach(([id,group,prompt,target,split],i) => {
        check(id==='W'+String(i+1).padStart(4,'0') && Object.hasOwn(groups,group))
        check(typeof prompt==='string' && typeof target==='string' && ['public','heldout'].includes(split))
      })
      for (const m of [0,1]) for (const mode of modes) for (const n of [1,2,3]) {
        const rows=d.runs[m+'-'+mode+'-'+n]
        check(Array.isArray(rows) && rows.length===1000)
        rows.forEach((row,i) => {
          check(Array.isArray(row) && row.length===4)
          const [state,raw,matched,exact]=row
          check(raw===null || typeof raw==='string')
          if (state==='completed') {
            check(typeof raw==='string' && typeof matched==='boolean' && exact===(raw===d.tasks[i][3]))
            check(!exact || matched)
          } else check(Object.hasOwn(states,state) && !matched && !exact)
        })
      }
      return d
    }

    let data, loading=false, choice=110, indices=[], resetFromURL=false
    const rowsAt = i => modes.map(mode=>data.runs[model.value+'-'+mode+'-'+repeat.value][i])
    const showMarks = text => text.replace(/[ \t\n\r\u00a0\u2000-\u200b\u202f\u205f\u3000]/gu, ch =>
      ({' ':'·','\t':'→','\n':'↵\n'})[ch] || '⟨U+'+ch.codePointAt(0).toString(16).toUpperCase().padStart(4,'0')+'⟩')
    const mark = ([status,,match,exact]) => status!=='completed' ? states[status]
      : exact ? tr('Exact','Точное совпадение')
      : match ? tr('Typography differs','Различия в оформлении')
      : tr('Mismatch','Расхождение')
    function discrepancy(target,text) {
      const ref=[...target], output=[...text]
      let j=0
      while (j<ref.length && ref[j]===output[j]) j++
      if (j===ref.length && j===output.length) return null
      const hex=ch=>ch===undefined ? tr('end','конец строки') : 'U+'+ch.codePointAt(0).toString(16).toUpperCase().padStart(4,'0')
      return node('div','wr-muted',tr('First difference at character ','Первое различие на позиции ')+(j+1)+
        tr(' · reference ',' · образец ')+hex(ref[j])+tr(' · reply ',' · ответ ')+hex(output[j]))
    }
    function line(title,text,row,kind) {
      const fig=node('figure','wr-row wr-'+kind)
      const caption=node('figcaption','wr-heading')
      caption.append(node('span','wr-title',title))
      if (row) {
        const badge=node('span','wr-badge',mark(row))
        badge.dataset.result=row[0]!=='completed'?'unavailable':row[3]?'exact':row[2]?'near':'miss'
        caption.append(badge)
      }
      fig.append(caption)
      if (typeof text==='string' && text.length) {
        const raw=node('code','wr-text',marks.checked ? showMarks(text) : text)
        raw.setAttribute('lang','en')
        raw.dir='ltr'
        fig.append(raw)
        if (!marks.checked && !text.trim()) fig.append(node('span','wr-muted',tr('Whitespace only','Только пробельные знаки')))
      } else {
        const empty = text==='' ? tr('Empty string','Пустая строка')
          : row?.[0]==='missing' ? tr('No reply is available for this run.','В этом прогоне ответ недоступен.')
          : tr('No text was returned.','Текст ответа не получен.')
        fig.append(node('span','wr-muted',empty))
      }
      if (marks.checked && row?.[0]==='completed' && !row[3]) {
        const detail=discrepancy(data.tasks[choice][3],text)
        if (detail) fig.append(detail)
      }
      return fig
    }
    function permalink(id) {
      const link=new URL(location.pathname,location.origin)
      link.search=new URLSearchParams({task:id,model:model.value,repeat:repeat.value}).toString()
      link.hash=root.id
      get('link').href=link.href
      get('copied').textContent=''
      if (location.hash==='#'+root.id && location.href!==link.href) {
        try { history.replaceState(history.state,'',link) } catch {}
      }
    }
    function draw() {
      const i=task.selectedIndex
      get('prev').disabled=i<=0
      get('next').disabled=i<0 || i===indices.length-1
      task.disabled=i<0
      get('empty').hidden=i>=0
      content.hidden=i<0
      const position=get('position')
      if (i<0) {
        position.textContent=tr('No matches','Ничего не найдено')
        get('answers').replaceChildren()
        return
      }
      choice=indices[i]
      const [id,group,prompt,target,split]=data.tasks[choice]
      const rows=rowsAt(choice)
      const count=rows.filter(r=>r[0]==='completed').length
      position.textContent=id+' · '+(i+1)+' / '+indices.length
      get('meta').textContent=groups[group]+' · '+
        (split==='heldout'?tr('Reserved','Отложенное задание'):tr('Public','Открытое задание'))+
        ' · '+tr('Completed ','Завершено ')+count+'/3'
      get('legend').hidden=!marks.checked
      const entries=[line(tr('Prompt','Запрос'),prompt,null,'prompt'),line(tr('Reference','Образец'),target,null,'target')]
      rows.forEach((r,n) => {
        const title=n===2 ? tr('No added instruction','Без добавленной инструкции') : tr('Instruction ','Инструкция ')+modes[n]
        entries.push(line(title,r[1],r,'reply'))
      })
      get('answers').replaceChildren(...entries)
      const note=get('note')
      note.hidden=!rows.some(r=>r[0]==='completed' && r[2] && !r[3])
      note.textContent=tr('Typography differences count as a match for short forms. The exact check still requires every character.',
        'Для короткой формы различия в кавычках, тире и пробелах допустимы. Для точного совпадения нужен каждый знак.')
      permalink(id)
    }

    function passes(i) {
      if (outcome.value==='all') return true
      const rows=rowsAt(i)
      const [current,prior]=rows
      if (outcome.value==='incomplete') return rows.some(row=>row[0]!=='completed')
      if (outcome.value==='exact') return rows.every(row=>row[3])
      if (current[0]!=='completed') return false
      if (outcome.value==='miss') return !current[2]
      if (prior[0]!=='completed') return false
      return outcome.value==='gain' ? current[2] && !prior[2] : prior[2] && !current[2]
    }
    function update() {
      const search=find.value.trim().toLowerCase()
      get('clear').hidden=!search && section.value==='all' && outcome.value==='all'
      const list=document.createDocumentFragment()
      indices=[]
      data.tasks.forEach(([id,group,text],i) => {
        if (section.value!=='all' && group!==section.value) return
        if (search && !id.toLowerCase().includes(search) && !text.toLowerCase().includes(search)) return
        if (!passes(i)) return
        const label=text.replace(/\s+/gu,' ')
        const item=option(id+' · '+(label.length>80?[...label].slice(0,78).join('')+'…':label),id)
        item.lang='en'
        list.append(item)
        indices.push(i)
      })
      task.replaceChildren(list)
      if (indices.length) task.selectedIndex=Math.max(0,indices.indexOf(choice))
      draw()
    }
    function clear() {
      section.value=outcome.value='all'
      find.value=''
      update()
    }
    function fromURL() {
      const query=new URL(location.href).searchParams
      const requested=data.tasks.findIndex(t=>t[0]===query.get('task'))
      choice=requested<0 ? 110 : requested
      model.value=query.get('model')==='1' ? '1':'0'
      repeat.value=['1','2','3'].includes(query.get('repeat')) ? query.get('repeat'):'1'
      clear()
    }
    async function load() {
      if (loading || data) return
      loading=true
      notice.textContent=tr('Loading replies…','Загрузка ответов…')
      get('retry').hidden=true
      const controller=new AbortController()
      const timer=setTimeout(()=>controller.abort(),30000)
      try {
        const integrity=root.dataset.integrity
        check(/^sha256-[A-Za-z0-9+/]{43}=$/.test(integrity))
        const response=await fetch(url,{mode:'same-origin',credentials:'omit',integrity,redirect:'error',signal:controller.signal})
        check(response.ok)
        const buffer=await response.arrayBuffer()
        const hash=await crypto.subtle.digest('SHA-256',buffer)
        check(integrity==='sha256-'+btoa(String.fromCharCode(...new Uint8Array(hash))))
        data=validate(JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(buffer)))
        model.replaceChildren(...data.models.map((name,i)=>option(name,String(i))))
        section.replaceChildren(option(tr('All sections','Все разделы'),'all'),
          ...Object.entries(groups).map(([key,label])=>option(label,key)))
        outcome.replaceChildren(...Object.entries(outcomes).map(([key,label])=>option(label,key)))
        notice.textContent=''
        if (resetFromURL) fromURL()
        else clear()
        get('workspace').hidden=false
      } catch {
        data=null
        notice.textContent=tr('The replies could not be loaded and verified.','Не удалось загрузить и проверить ответы.')
        get('retry').hidden=false
      } finally {
        loading=false
        clearTimeout(timer)
      }
    }
    function openLink() {
      if (location.hash!=='#'+root.id) return
      resetFromURL=true
      root.open=true
      if (data) fromURL()
      else load()
    }
    function step(n) {
      const i=task.selectedIndex+n
      if (i>=0 && i<indices.length) { task.selectedIndex=i; draw() }
    }
    get('filter').addEventListener('click',()=>{
      filters.hidden=!filters.hidden
      get('filter').setAttribute('aria-expanded',String(!filters.hidden))
    })
    get('clear').addEventListener('click',()=>{ clear(); get('filter').focus() })
    for (const element of [model,repeat]) element.addEventListener('change',()=>{
      if (outcome.value==='all') draw()
      else update()
    })
    for (const element of [section,outcome]) element.addEventListener('change',update)
    find.addEventListener('input',update)
    task.addEventListener('change',draw)
    marks.addEventListener('change',draw)
    if (navigator.clipboard?.writeText) {
      const copy=get('copy')
      copy.hidden=false
      copy.addEventListener('click',async()=>{
        const address=get('link').href
        try {
          await navigator.clipboard.writeText(address)
          if (get('link').href===address) get('copied').textContent=tr('Link copied.','Ссылка скопирована.')
        } catch {
          if (get('link').href===address) get('copied').textContent=address
        }
      })
    }
    get('prev').addEventListener('click',()=>step(-1))
    get('next').addEventListener('click',()=>step(1))
    root.addEventListener('toggle',()=>{ if (root.open) load() })
    get('retry').addEventListener('click',load)
    window.addEventListener('hashchange',openLink)
    window.addEventListener('popstate',openLink)
    openLink()
    if (root.open) load()
  }
  if (document.readyState==='loading') document.addEventListener('DOMContentLoaded',setup,{once:true})
  else setup()
})()
