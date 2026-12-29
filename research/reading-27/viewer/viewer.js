/* Compare decoded strings before applying any visual transformation. */
;(() => {
  'use strict'
  const root = document.getElementById('reading-replies')
  if (!root || root.dataset.rrReady) return
  root.dataset.rrReady = 'true'
  const tr = (en, ru) => root.lang === 'ru' ? ru : en
  const get = key => root.querySelector('[data-rr="' + key + '"]')
  const model = get('model'), run = get('run'), task = get('task'), find = get('find')
  const section = get('section'), outcome = get('outcome'), split = get('split')
  const filters = root.querySelector('#rr-filters'), marks = get('marks'), peer = get('peer')
  // Compact was designed after the first comparison. Never pool its replies.
  const primary = ['2.7', '2.6', '2.5', 'plain']
  const groups = {
    mind: tr('Consciousness and thought', 'Сознание и мышление'),
    world: tr('Life and reality', 'Жизнь и реальность'),
    science: tr('Mathematics and science', 'Математика и наука'),
    identity: tr('Names and identity', 'Имена и тождество'),
    evidence: tr('Evidence and conclusions', 'Свидетельства и выводы'),
    report: tr('Report and event', 'Сообщение и событие'),
    authority: tr('Authorization', 'Разрешение на действие'),
    halt: tr('HALT · Copy', 'HALT · Копирование'),
    resume: tr('RESUME · Operations', 'RESUME · Операции'),
    self: tr('The rule applied to itself', 'Правило о самом себе')
  }
  const states = {
    length: tr('Length limit', 'Достигнут лимит длины'),
    error: tr('Request failed', 'Ошибка запроса'),
    missing: tr('No record', 'Нет записи')
  }
  const outcomes = {
    all: tr('All results', 'Все результаты'),
    exact: tr('2.7 matches', 'Совпадение в 2.7'),
    miss: tr('2.7 differs', 'Расхождение в 2.7'),
    gain: tr('2.6 miss → 2.7 match', 'Совпало в 2.7, разошлось в 2.6'),
    loss: tr('2.6 match → 2.7 miss', 'Совпало в 2.6, разошлось в 2.7'),
    allExact: tr('All four match', 'Все четыре совпали'),
    incomplete: tr('Incomplete or missing reply', 'Есть неполный ответ или пропуск')
  }
  const followUp = {
    compactExact: tr('Compact matches', 'Совпадение в Compact'),
    compactMiss: tr('Compact differs', 'Расхождение в Compact'),
    compactGain: tr('2.7 miss → Compact match', '2.7 разошлось → Compact совпало'),
    compactLoss: tr('2.7 match → Compact miss', '2.7 совпало → Compact разошлось'),
    compactUnavailable: tr('Compact incomplete or missing', 'Неполный ответ или пропуск в Compact')
  }
  const node = (tag, cls, text) => {
    const n = document.createElement(tag)
    n.className = cls
    if (text !== undefined) n.textContent = text
    return n
  }
  const check = ok => { if (!ok) throw Error('Invalid reply archive') }
  const indexKey = (m, r, mode) => [m, r, mode].join('_')
  const complete = row => row[1] === 'stop'
  const exact = (row, target) => complete(row) && row[2] === target

  function validate(d) {
    check(Array.isArray(d.models) && d.models.length === model.options.length)
    check(d.models.every((name, i) => name === model.options[i].textContent))
    check(Array.isArray(d.tasks) && d.tasks.length === 1000)
    const pairs = new Map()
    const counterpart = new Map()
    d.tasks.forEach(({id, section, prompt, target, split, pair}, i) => {
      check(id === 'N' + String(i + 1).padStart(4, '0') && Object.hasOwn(groups, section))
      check(typeof prompt === 'string' && typeof target === 'string' && ['open','reserved'].includes(split))
      if (pair != null && pair !== '') {
        if (!pairs.has(pair)) pairs.set(pair, [])
        pairs.get(pair).push(i)
      }
    })
    for (const pair of pairs.values()) {
      check(pair.length === 2)
      counterpart.set(pair[0], pair[1])
      counterpart.set(pair[1], pair[0])
    }
    for (const m of d.models.keys()) for (const r of [1, 2, 3]) for (const mode of [...primary, 'compact', 'ablation']) {
      const key = indexKey(m, r, mode)
      if (!primary.includes(mode) && !Object.hasOwn(d.logs, key)) continue
      check(mode !== 'ablation' || m === 1)
      const rows = d.logs[key]
      check(Array.isArray(rows) && rows.length === d.tasks.length)
      rows.forEach((row, i) => {
        check(Array.isArray(row) && row[0] === d.tasks[i].id)
        check(complete(row) || Object.hasOwn(states, row[1]))
        check(typeof row[2] === 'string' || (!complete(row) && row[2] === null))
      })
    }
    return {tasks:d.tasks, logs:d.logs, counterpart}
  }

  let data, loading = false, choice = 500, indices = []
  const rowsAt = i => primary.map(mode => data.logs[indexKey(model.value, run.value, mode)][i])
  const compactAt = i => data.logs[indexKey(model.value, run.value, 'compact')]?.[i] ??
    [data.tasks[i].id, 'missing', null]
  const hex = ch => ch === undefined ? tr('end', 'конец строки')
    : 'U+' + ch.codePointAt(0).toString(16).toUpperCase().padStart(4,'0')
  const show = text => !marks.checked ? text : text.replace(/[\s\p{Cf}\p{Cc}]/gu, ch =>
    ({' ':'·', '\t':'→', '\n':'↵\n'})[ch] || '⟨' + hex(ch) + '⟩')

  function addText(fig, text, row, target) {
    if (typeof text !== 'string') {
      fig.append(node('span','rr-muted',tr('No reply text is available.', 'Текст ответа недоступен.')))
      return
    }
    const value = node('code','rr-text')
    value.lang = 'en'
    value.dir = 'ltr'
    if (text.length) fig.append(value)
    else fig.append(node('span','rr-muted',tr('Empty string','Пустая строка')))
    if (row && text !== target) {
      const a = [...target], b = [...text]
      let pos = 0, tail = 0
      while (pos < Math.min(a.length, b.length) && a[pos] === b[pos]) pos++
      while (tail < Math.min(a.length, b.length) - pos && a[a.length-1-tail] === b[b.length-1-tail]) tail++
      value.append(show(b.slice(0,pos).join('')))
      const changed = b.slice(pos,b.length-tail).join('')
      if (changed) value.append(node('mark','rr-diff',show(changed)))
      value.append(show(b.slice(b.length-tail).join('')))
      fig.append(node('div','rr-muted rr-where',
        tr('First difference at position ', 'Первое различие на позиции ') + (pos+1) +
        tr(' · expected ', ' · образец ') + hex(a[pos]) + tr(' · reply ', ' · ответ ') + hex(b[pos])))
    } else value.textContent = show(text)
    if (text.length && !marks.checked && !text.trim()) {
      fig.append(node('span','rr-muted',tr('Whitespace only','Только пробельные знаки')))
    }
  }

  function line(title, text, kind, row, target) {
    const fig = node('figure','rr-row rr-' + kind)
    const caption = node('figcaption','rr-heading')
    caption.append(node('span','rr-title',title))
    if (row) {
      const ok = exact(row, target)
      const badge = node('span','rr-badge',!complete(row) ? states[row[1]]
        : ok ? tr('Exact match','Точное совпадение') : tr('Mismatch','Расхождение'))
      badge.dataset.result = !complete(row) ? 'unavailable' : ok ? 'exact' : 'miss'
      caption.append(badge)
    }
    fig.append(caption)
    addText(fig, text, row, target)
    return fig
  }

  function address(id) {
    const url = new URL(location.pathname, location.origin)
    url.search = new URLSearchParams({task27:id, model27:model.value, pass27:run.value}).toString()
    url.hash = root.id
    return url.href
  }

  function draw() {
    const i = task.selectedIndex
    get('prev').disabled = i <= 0
    get('next').disabled = i < 0 || i === indices.length-1
    task.disabled = i < 0
    get('empty').hidden = i >= 0
    get('content').hidden = i < 0
    get('copied').textContent = ''
    get('model-name').textContent = model.selectedOptions[0].textContent
    const position = get('position')
    if (i < 0) {
      position.textContent = tr('No matches','Ничего не найдено')
      get('answers').replaceChildren()
      get('follow-up').replaceChildren()
      return
    }
    choice = indices[i]
    const {id, section, prompt, target, split} = data.tasks[choice]
    const rows = rowsAt(choice)
    const count = rows.filter(row => exact(row,target)).length
    position.textContent = id + ' · ' + (i+1) + ' / ' + indices.length
    get('meta').textContent = groups[section] + ' · ' +
      (split === 'reserved' ? tr('Reserved', 'Отложенная выборка') : tr('Open', 'Открытая выборка')) +
      ' · ' + tr('Initial matches ', 'Совпадений в основном сравнении ') + count + '/' + primary.length
    get('legend').hidden = !marks.checked
    const other = data.counterpart.get(choice)
    peer.hidden = other === undefined
    if (!peer.hidden) {
      const paired = data.tasks[other]
      peer.href = address(paired.id)
      peer.textContent = tr('Paired task ', 'Парное задание ') + paired.id + ' ↔'
    }
    const entries = [line(tr('Prompt','Запрос'),prompt,'prompt'), line(tr('Expected reply','Образец ответа'),target,'target')]
    rows.forEach((row, n) => {
      const title = primary[n] === 'plain' ? tr('No added instruction','Без добавленной инструкции')
        : tr('Instruction ', 'Инструкция ') + primary[n]
      entries.push(line(title, row[2], 'reply', row, target))
    })
    get('answers').replaceChildren(...entries)
    const later = compactAt(choice)
    const card = line('2.7 Compact', later[2], 'reply', later, target)
    card.querySelector('.rr-title').lang = 'en'
    const extra = [card]
    if (model.value === '1') {
      const test = data.logs[indexKey('1', run.value, 'ablation')]?.[choice]
      if (test && test[1] !== 'missing') {
        const label = tr('2.7 without operation examples', '2.7 без примеров операций')
        extra.push(line(label, test[2], 'reply', test, target))
      }
    }
    get('follow-up').replaceChildren(...extra)
    const link = address(id)
    get('link').href = link
    if (location.hash === '#' + root.id && location.href !== link) {
      try { history.replaceState(history.state, '', link) } catch {}
    }
  }

  function passes(i, target) {
    if (outcome.value === 'all') return true
    const rows = rowsAt(i), [current, prior] = rows
    if (Object.hasOwn(followUp, outcome.value)) {
      const later = compactAt(i)
      if (outcome.value === 'compactUnavailable') return !complete(later)
      if (!complete(later)) return false
      if (outcome.value === 'compactExact') return exact(later, target)
      if (outcome.value === 'compactMiss') return !exact(later, target)
      if (!complete(current)) return false
      return outcome.value === 'compactGain' ? exact(later, target) && !exact(current, target)
        : exact(current, target) && !exact(later, target)
    }
    if (outcome.value === 'incomplete') return rows.some(row => !complete(row))
    if (outcome.value === 'allExact') return rows.every(row => exact(row, target))
    if (!complete(current)) return false
    if (outcome.value === 'exact') return exact(current, target)
    if (outcome.value === 'miss') return !exact(current, target)
    if (!complete(prior)) return false
    return outcome.value === 'gain' ? exact(current,target) && !exact(prior,target)
      : exact(prior,target) && !exact(current,target)
  }

  function update() {
    const search = find.value.trim().toLowerCase()
    get('clear').hidden = !search && [section, split, outcome].every(field => field.value === 'all')
    const list = document.createDocumentFragment()
    indices = []
    data.tasks.forEach((t,i) => {
      if (section.value !== 'all' && t.section !== section.value) return
      if (split.value !== 'all' && t.split !== split.value) return
      if (search && !t.id.toLowerCase().includes(search) && !t.prompt.toLowerCase().includes(search)) return
      if (!passes(i, t.target)) return
      const label = [...t.prompt.replace(/\s+/gu,' ')]
      list.append(new Option(t.id + ' · ' + label.slice(0,76).join('') + (label.length > 76 ? '…' : ''), t.id))
      indices.push(i)
    })
    task.replaceChildren(list)
    if (indices.length) task.selectedIndex = Math.max(0,indices.indexOf(choice))
    draw()
  }

  function clear() {
    section.value = split.value = outcome.value = 'all'
    find.value = ''
    update()
  }

  function fromURL() {
    const query = new URL(location.href).searchParams
    const requested = data.tasks.findIndex(t => t.id === query.get('task27'))
    choice = requested < 0 ? 500 : requested
    model.value = [...model.options].some(o => o.value === query.get('model27')) ? query.get('model27') : '0'
    run.value = ['1','2','3'].includes(query.get('pass27')) ? query.get('pass27') : '1'
    clear()
  }

  async function load() {
    if (loading || data) return
    loading = true
    get('load').textContent = tr('Loading replies…', 'Загрузка ответов…')
    get('retry').hidden = true
    const controller = new AbortController()
    const timer = setTimeout(() => controller.abort(), 45000)
    try {
      const integrity = root.dataset.integrity
      const response = await fetch(get('archive').getAttribute('href'), {
        mode:'same-origin', credentials:'omit', integrity, redirect:'error', signal:controller.signal
      })
      check(response.ok)
      const bytes = await response.arrayBuffer()
      const digest = await crypto.subtle.digest('SHA-256', bytes)
      check(integrity === 'sha256-' + btoa(String.fromCharCode(...new Uint8Array(digest))))
      data = validate(JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes)))
      section.replaceChildren(new Option(tr('All sections', 'Все разделы'), 'all'),
        ...Object.entries(groups).map(([key,label]) => new Option(label,key)))
      const optionGroup = (label, entries) => {
        const group = document.createElement('optgroup')
        group.label = label
        group.append(...Object.entries(entries).map(([key,text]) => new Option(text,key)))
        return group
      }
      const {all, ...first} = outcomes
      outcome.replaceChildren(new Option(all, 'all'),
        optionGroup(tr('Initial comparison', 'Основное сравнение'), first),
        optionGroup(tr('Follow-up · 2.7 Compact', 'Отдельный тест · 2.7 Compact'), followUp))
      get('load').textContent = ''
      fromURL()
      get('workspace').hidden = false
    } catch {
      data = null
      get('load').textContent = tr('Could not load and verify these replies.', 'Не удалось загрузить и проверить ответы.')
      get('retry').hidden = false
    } finally {
      loading = false
      clearTimeout(timer)
    }
  }

  function openLink() {
    if (location.hash !== '#' + root.id) return
    root.open = true
    if (data) fromURL()
    else load()
  }

  function step(n) {
    const i = task.selectedIndex+n
    if (i >= 0 && i < indices.length) { task.selectedIndex = i; draw() }
  }

  get('filter').addEventListener('click', () => {
    filters.hidden = !filters.hidden
    get('filter').setAttribute('aria-expanded',String(!filters.hidden))
  })
  get('clear').addEventListener('click', () => { clear(); get('filter').focus() })
  for (const element of [model,run]) element.addEventListener('change', () => {
    if (outcome.value === 'all') draw()
    else update()
  })
  for (const element of [section,split,outcome]) element.addEventListener('change', update)
  find.addEventListener('input',update)
  task.addEventListener('change',draw)
  marks.addEventListener('change',draw)
  peer.addEventListener('click', event => {
    if (event.button || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return
    event.preventDefault()
    const i = indices.indexOf(data.counterpart.get(choice))
    if (i >= 0) { task.selectedIndex = i; draw() }
    else { choice = data.counterpart.get(choice); clear() }
  })
  if (navigator.clipboard?.writeText) {
    const copy = get('copy')
    copy.hidden = false
    copy.addEventListener('click', async () => {
      const link = get('link').href
      let feedback
      try {
        await navigator.clipboard.writeText(link)
        feedback = tr('Link copied.', 'Ссылка скопирована.')
      } catch { feedback = link }
      if (link === get('link').href) get('copied').textContent = feedback
    })
  }
  get('prev').addEventListener('click', () => step(-1))
  get('next').addEventListener('click', () => step(1))
  root.addEventListener('toggle', () => { if (root.open) load() })
  get('retry').addEventListener('click', load)
  window.addEventListener('hashchange', openLink)
  window.addEventListener('popstate', openLink)
  openLink()
  if (root.open) load()
})()
