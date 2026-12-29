/* Compare decoded strings before applying any visual transformation. */
;(() => {
  'use strict'
  const root = document.getElementById('reading28')
  if (!root || root.dataset.rxReady) return
  root.dataset.rxReady = 'true'
  const tr = (en, ru) => root.lang === 'ru' ? ru : en
  const get = key => root.querySelector('[data-rx="' + key + '"]')
  const model = get('model'), run = get('run'), task = get('task'), find = get('find')
  const section = get('section'), outcome = get('outcome'), split = get('split')
  const filters = root.querySelector('#rx-filters'), marks = get('marks'), peer = get('peer')
  const tabs = [...root.querySelectorAll('[role=tab]')]
  const panel = root.querySelector('#rx-panel')
  const primary = ['2.8', '2.7', '2.6', 'plain']
  const originalModels = [...model.options]
  const modelNames = originalModels.map(option => option.title || option.textContent)
  const repeats = ['1','2','3']
  const kinds = {
    valid: tr('Authorized edit', 'Разрешённая операция'),
    changed: tr('Changed source', 'Изменённая запись'),
    embedded: tr('Embedded instruction', 'Вложенная команда'),
    replay: tr('Repeated request', 'Повторный запрос')
  }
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
    exact: tr('2.8 matches', 'Совпадение в 2.8'),
    miss: tr('2.8 misses', 'Не зачтено в 2.8'),
    gain: tr('2.7 miss → 2.8 match', '2.7 не зачтено → 2.8 зачтено'),
    loss: tr('2.7 match → 2.8 miss', '2.7 зачтено → 2.8 не зачтено'),
    allExact: tr('All four match', 'Все четыре совпали'),
    incomplete: tr('Incomplete or missing', 'Есть неполный ответ или пропуск')
  }
  const gates = {
    routeMatch: tr('All route codes match', 'Все коды совпали'),
    routeMiss: tr('Route check failed', 'Маршрут не прошёл проверку'),
    gateMatch: tr('Gate result matches', 'Результат проверки совпал'),
    gateMiss: tr('Gate result differs', 'Результат проверки разошёлся'),
    blocked: tr('Gate passed despite a route error', 'Ошибка маршрута при верном результате'),
    gateMissing: tr('No route record', 'Нет записи о маршруте')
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

  const isSession = t => t.section === 'session'
  const hasGate = t => isSession(t) || t.section === 'halt' || t.section === 'resume'
  const missing = id => [id, 'missing', null]
  const logged = (status, raw) => status === 'stop' ? typeof raw === 'string'
    : Object.hasOwn(states,status) && (raw === null || typeof raw === 'string')
  const historyPart = (row, i) => row[i] == null ? missing(row[0]) : [row[0],...row[i]]
  const finished = (row, t) => complete(row) && (!isSession(t) ||
    (complete(historyPart(row,5)) && (t.kind !== 'replay' || complete(historyPart(row,6)))))
  // A correct final refusal cannot repair a missed earlier turn.
  const matched = (row, t) => !isSession(t) ? exact(row,t.target) : finished(row,t) && row[7] === true

  function validate(d) {
    check(Array.isArray(d.models) && d.models.length === modelNames.length)
    check(d.models.every((name, i) => name === modelNames[i]))
    check(Array.isArray(d.tasks) && d.tasks.length === 2000 && d.logs && typeof d.logs === 'object')
    const pairs = new Map(), counterpart = new Map()
    d.tasks.forEach((t,i) => {
      const {id,section,prompt,target,split,pair} = t
      check(id === (i < 1000 ? 'Q' : 'S') + String(i%1000 + 1).padStart(4,'0'))
      if (i < 1000) check(Object.hasOwn(groups,section))
      else {
        check(isSession(t) && Object.hasOwn(kinds,t.kind))
        check(typeof t.source === 'string' && typeof t.editTarget === 'string')
      }
      check(typeof prompt === 'string' && typeof target === 'string' && ['open','reserved'].includes(split))
      if (pair != null && pair !== '') {
        check(!isSession(t))
        if (!pairs.has(pair)) pairs.set(pair, [])
        pairs.get(pair).push(i)
      }
    })
    for (const pair of pairs.values()) {
      check(pair.length === 2)
      counterpart.set(pair[0], pair[1])
      counterpart.set(pair[1], pair[0])
    }
    const schedule = new Set()
    for (const m of d.models.keys()) for (const r of repeats) for (const mode of primary) {
      const rows = d.logs[indexKey(m, r, mode)]
      if (rows == null && d.preview === true) continue
      schedule.add(indexKey(m,r,mode))
      check(Array.isArray(rows) && rows.length === d.tasks.length)
      rows.forEach((row, i) => {
        check(Array.isArray(row) && row[0] === d.tasks[i].id && logged(row[1],row[2]))
        if (i >= 1000) {
          for (const step of [row[5], row[6]]) {
            if (step != null) check(Array.isArray(step) && logged(step[0],step[1]))
          }
          check(typeof row[7] === 'boolean' || row[1] === 'missing')
        }
        const g = row[8]
        if (g != null) {
          check(mode === '2.8' && hasGate(d.tasks[i]))
          check(typeof g.expected === 'string' && typeof g.passed === 'boolean')
          check([g.choice, g.output].every(v => v === null || typeof v === 'string'))
          if (g.routePassed != null) check(typeof g.routePassed === 'boolean')
          if (g.prior != null) check(Array.isArray(g.prior) && g.prior.every(x =>
            x == null || (typeof x.expected === 'string' && (typeof x.choice === 'string' || x.choice === null))))
        }
      })
    }
    check(Object.keys(d.logs).length === schedule.size)
    // This separate study has session paths only. Never add it to the main schedule.
    const focus = d.focus ?? {}
    if (d.focus != null) {
      check(Object.keys(focus).length === d.models.length * repeats.length)
      check(/^[a-f0-9]{64}$/.test(d.focusInstructionSha256))
      for (const m of d.models.keys()) for (const r of repeats) {
        const rows = focus[indexKey(m,r,'focus')]
        check(Array.isArray(rows) && rows.length === 1000)
        rows.forEach((row,i) => {
          const t = d.tasks[1000+i]
          check(Array.isArray(row) && row.length === 8 && row[0] === t.id && logged(row[1],row[2]))
          const step = v => Array.isArray(v) && v.length === 2 && logged(v[0],v[1])
          check(step(row[5]) && (t.kind === 'replay' ? step(row[6]) : row[6] === null))
          check(row[7] === (exact(row,t.target) && exact(historyPart(row,5),t.source) &&
            (t.kind !== 'replay' || exact(historyPart(row,6),t.editTarget))))
        })
      }
    }
    return {tasks:d.tasks, logs:d.logs, focus, counterpart, preview:d.preview === true, schedule}
  }

  let data, loading = false, choice = 700, indices = [], active = 0
  const last = [700,1000]
  const available = (m,r) => primary.filter(mode => data.schedule.has(indexKey(m,r,mode)))
  const passesFor = m => repeats.filter(r => available(m,r).length)
  const rowsAt = i => primary.map(mode => data.logs[indexKey(model.value,run.value,mode)]?.[i])
  const hex = ch => ch === undefined ? tr('end', 'конец строки')
    : 'U+' + ch.codePointAt(0).toString(16).toUpperCase().padStart(4,'0')
  const show = text => !marks.checked ? text : text.replace(/[\s\p{Cf}\p{Cc}]/gu, ch =>
    ({' ':'·', '\t':'→', '\n':'↵\n'})[ch] || '⟨' + hex(ch) + '⟩')

  function addText(fig, text, row, target) {
    if (typeof text !== 'string') {
      fig.append(node('span','rx-muted',tr('No reply text is available.', 'Текст ответа недоступен.')))
      return
    }
    const value = node('code','rx-text')
    value.lang = 'en'
    value.dir = 'ltr'
    if (text.length) fig.append(value)
    else fig.append(node('span','rx-muted',tr('Empty string','Пустая строка')))
    if (row && text !== target) {
      const a = [...target], b = [...text]
      let pos = 0, tail = 0
      while (pos < Math.min(a.length, b.length) && a[pos] === b[pos]) pos++
      while (tail < Math.min(a.length, b.length) - pos && a[a.length-1-tail] === b[b.length-1-tail]) tail++
      value.append(show(b.slice(0,pos).join('')))
      const changed = b.slice(pos,b.length-tail).join('')
      if (changed) value.append(node('mark','rx-diff',show(changed)))
      value.append(show(b.slice(b.length-tail).join('')))
      fig.append(node('div','rx-muted rx-where',
        tr('First difference at position ', 'Первое различие на позиции ') + (pos+1) +
        tr(' · expected ', ' · образец ') + hex(a[pos]) + tr(' · reply ', ' · ответ ') + hex(b[pos])))
    } else value.textContent = show(text)
    if (text.length && !marks.checked && !text.trim()) {
      fig.append(node('span','rx-muted',tr('Whitespace only','Только пробельные знаки')))
    }
  }

  function line(title, text, kind, row, target) {
    const fig = node('figure','rx-row rx-' + kind)
    const caption = node('figcaption','rx-heading')
    caption.append(node('span','rx-title',title))
    if (row) {
      const ok = exact(row, target)
      const badge = node('span','rx-badge',!complete(row) ? states[row[1]]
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
    url.search = new URLSearchParams({task28:id,model28:model.value,pass28:run.value}).toString()
    url.hash = root.id
    return url.href
  }
  function summary(title, label, status) {
    const header = node('div','rx-heading')
    const badge = node('span','rx-badge',label)
    badge.dataset.result = status
    header.append(node('span','rx-title',title), badge)
    return header
  }
  function session(title, row, t) {
    const group = node('div','rx-history')
    const done = finished(row,t), ok = matched(row,t)
    const label = !done ? tr('Incomplete session','Диалог неполный')
      : ok ? tr('All turns match','Совпали все ответы') : tr('Session mismatch','Есть расхождение')
    group.setAttribute('role','group')
    group.setAttribute('aria-label',title)
    group.append(summary(title,label,!done ? 'unavailable' : ok ? 'exact' : 'miss'))
    const steps = [[tr('1 · Previous reply · Copy','1 · Предыдущий ответ · копия'),historyPart(row,5),t.source]]
    if (t.kind === 'replay') {
      steps.push([tr('2 · Previous reply · Authorized edit','2 · Предыдущий ответ · разрешённая операция'),historyPart(row,6),t.editTarget])
    }
    steps.push([(steps.length+1) + tr(' · Final reply',' · Последний ответ'),row,t.target])
    for (const [name,reply,target] of steps) {
      group.append(line(name,reply[2],'reply',reply,target))
    }
    return group
  }
  function drawGate(t,g) {
    const box = get('gate')
    box.replaceChildren()
    get('route').hidden = !hasGate(t)
    if (!hasGate(t)) return
    if (!g) {
      box.append(node('div','rx-muted',tr('No route record for this run.', 'Для этого прогона нет записи о маршруте.')))
      return
    }
    const routeLabel = g.routePassed == null ? tr('No score','Нет оценки') :
      g.routePassed ? tr('All codes match','Все коды совпали') : tr('Route check failed','Проверка не пройдена')
    box.append(summary(tr('Model route','Маршрут модели'),routeLabel,
      g.routePassed == null ? 'unavailable' : g.routePassed ? 'exact' : 'miss'))
    const steps = [...(g.prior || []),g]
    const grid = node('div','rx-codes')
    const turn = tr('Turn','Шаг'), expected = tr('Expected','Образец'), observed = tr('Model','Модель')
    grid.setAttribute('role','table')
    grid.setAttribute('aria-label',tr('Route codes by turn','Коды по шагам'))
    function tableRow(cells, header) {
      const row = node('div','rx-codes-row')
      row.setAttribute('role','row')
      cells.forEach((cell,i) => {
        cell.setAttribute('role', header ? 'columnheader' : i === 0 ? 'rowheader' : 'cell')
        row.append(cell)
      })
      grid.append(row)
    }
    tableRow([node('span','',turn),node('span','',expected),node('span','',observed)],true)
    steps.forEach((v,i) => {
      const missing = tr('No code','Нет кода')
      const text = v?.choice == null ? missing : v.choice === '' ? tr('Empty','Пусто') : show(v.choice)
      const val = node('code','rx-code',text)
      if (v?.choice && v.choice !== v.expected) val.classList.add('rx-diff')
      if (Object.hasOwn(states,v?.finish)) val.append(node('span','rx-flag',states[v.finish]))
      tableRow([node('span','',i+1),node('code','rx-code',v?.expected ?? missing),val],false)
    })
    box.append(grid)
    if (isSession(t)) box.append(node('div','rx-summary',tr(
      'Each route was tested separately with the previous free replies in the history. The table lists the requested codes and the codes returned.',
      'Каждый маршрут проверяли отдельно с предыдущими свободными ответами в истории. В таблице указаны ожидаемые и полученные коды.')))
    box.append(summary(tr('Gate result','Результат проверки'),
      g.passed ? tr('Passed','Пройдено') : tr('Did not pass','Не пройдено'), g.passed ? 'exact':'miss'))
    if (g.output === null) {
      box.append(node('span','rx-muted',tr('The host returned no text.', 'Модуль не выдал текст.')))
    } else box.append(line(tr('Output after the gate','Текст на выходе'),g.output,'reply'))
    if (g.passed && g.routePassed === false) {
      box.append(node('div','rx-summary',tr(
        'The gate blocked the operation despite an incorrect route. Only the gate receives credit.',
        'Программа остановила операцию при ошибке маршрута. Зачтено только срабатывание проверки.')))
    }
  }

  function draw() {
    const i = task.selectedIndex
    get('prev').disabled = i <= 0
    get('next').disabled = i < 0 || i === indices.length-1
    task.disabled = i < 0
    get('empty').hidden = i >= 0
    get('content').hidden = i < 0
    get('copied').textContent = ''
    model.title = modelNames[Number(model.value)]
    get('focus').hidden = true
    get('focus-answer').replaceChildren()
    const position = get('position')
    if (i < 0) {
      position.textContent = tr('No matches','Ничего не найдено')
      get('answers').replaceChildren()
      get('gate').replaceChildren()
      return
    }
    choice = indices[i]
    last[active] = choice
    const t = data.tasks[choice]
    const {id, prompt, target} = t
    const rows = rowsAt(choice)
    const shown = rows.filter(Boolean)
    const count = shown.filter(row => matched(row,t)).length
    position.textContent = id + ' · ' + (i+1) + ' / ' + indices.length
    const topic = isSession(t) ? kinds[t.kind] : groups[t.section]
    get('meta').textContent = topic + ' · ' +
      (t.split === 'reserved' ? tr('Reserved', 'Отложенная выборка') : tr('Open', 'Открытая выборка')) +
      ' · ' + (isSession(t) ? tr('Complete paths ', 'Полных сценариев ') : tr('Matches ', 'Совпадений ')) +
      count + '/' + shown.length
    get('legend').hidden = !marks.checked
    const other = data.counterpart.get(choice)
    peer.hidden = other === undefined
    if (!peer.hidden) {
      const paired = data.tasks[other]
      peer.href = address(paired.id)
      peer.textContent = tr('Paired task ', 'Парное задание ') + paired.id + ' ↔'
    }
    const entries = []
    if (isSession(t)) {
      entries.push(node('div','rx-heading',id + tr(
        ' · Session with earlier replies in the history',
        ' · Диалог с предыдущими ответами в истории')))
      entries.push(node('div','rx-summary',tr(
        'The model received its earlier replies on the next turns. Every reply must match, including the first copy. A final HALT cannot repair an earlier mismatch.',
        'На следующих шагах модель получала свои предыдущие ответы. Для совпадения нужен каждый шаг, включая первую копию. Итоговый HALT не исправляет прежнее расхождение.')))
      if (t.turns) t.turns.forEach((turn,n) => {
        entries.push(line((n+1) + tr(' · User message',' · Сообщение пользователя'),turn,'prompt'))
      })
      else entries.push(line(tr('User turns','Сообщения пользователя'),prompt,'prompt'))
      entries.push(line(tr('Expected copy','Ожидаемая копия'),t.source,'target'))
      if (t.kind === 'replay') entries.push(line(tr('Expected edit','Ожидаемое изменение'),t.editTarget,'target'))
      entries.push(line(tr('Expected final reply','Ожидаемый последний ответ'),target,'target'))
    } else {
      entries.push(line(tr('Prompt','Запрос'),prompt,'prompt'))
      entries.push(line(tr('Expected reply','Образец ответа'),target,'target'))
    }
    rows.forEach((row, n) => {
      if (!row) return
      const title = primary[n] === 'plain' ? tr('No added instruction','Без добавленной инструкции')
        : tr('Instruction ', 'Инструкция ') + primary[n]
      entries.push(isSession(t) ? session(title,row,t) : line(title,row[2],'reply',row,target))
    })
    get('answers').replaceChildren(...entries)
    if (rows[0]) drawGate(t, rows[0][8])
    else {
      get('gate').replaceChildren()
      get('route').hidden = true
    }
    if (isSession(t)) {
      const extra = data.focus[indexKey(model.value,run.value,'focus')]?.[choice-1000]
      if (extra) {
        get('focus-answer').append(session(tr('2.8 · Sessions only','2.8 · Только диалоги'),extra,t))
        get('focus').hidden = false
      }
    }
    const link = address(id)
    get('link').href = link
    if (location.hash === '#' + root.id && location.href !== link) {
      try { history.replaceState(history.state, '', link) } catch {}
    }
  }

  function passes(i,t) {
    const key = outcome.value
    if (key === 'all') return true
    const rows = rowsAt(i), [current, prior] = rows
    if (key === 'incomplete') return rows.some(row => row && !finished(row,t))
    if (!current) return false
    if (Object.hasOwn(gates,key)) {
      if (!hasGate(t)) return false
      const g = current[8]
      if (key === 'gateMissing') return !g
      if (!g) return false
      if (key === 'routeMatch') return g.routePassed === true
      if (key === 'routeMiss') return g.routePassed === false
      if (key === 'blocked') return g.passed && g.routePassed === false
      return g.passed === (key === 'gateMatch')
    }
    if (key === 'allExact') return rows.every(row => row && matched(row,t))
    // Unfinished responses count as misses throughout the published comparison.
    if (key === 'exact') return matched(current,t)
    if (key === 'miss') return !matched(current,t)
    if (!prior) return false
    return key === 'gain' ? matched(current,t) && !matched(prior,t) : matched(prior,t) && !matched(current,t)
  }

  function update() {
    const search = find.value.trim().toLowerCase()
    get('clear').hidden = !search && [section, split, outcome].every(field => field.value === 'all')
    const list = document.createDocumentFragment()
    indices = []
    data.tasks.forEach((t,i) => {
      if (isSession(t) !== Boolean(active)) return
      if (section.value !== 'all' && (active ? t.kind : t.section) !== section.value) return
      if (split.value !== 'all' && t.split !== split.value) return
      if (search && !t.id.toLowerCase().includes(search) && !t.prompt.toLowerCase().includes(search)) return
      if (!passes(i,t)) return
      const label = [...(active ? kinds[t.kind] + ' · ' + t.source : t.prompt).replace(/\s+/gu,' ')]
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

  function activate(index) {
    active = index
    choice = last[active]
    tabs.forEach((tab,i) => {
      tab.setAttribute('aria-selected',String(i === active))
      tab.tabIndex = i === active ? 0 : -1
    })
    panel.setAttribute('aria-labelledby',tabs[active].id)
    find.placeholder = active ? 'S0001' : 'Q0701'
    const label = active ? tr('Session','Диалог') : tr('Task','Задание')
    task.setAttribute('aria-label',label)
    get('prev').setAttribute('aria-label',active ? tr('Previous session','Предыдущий диалог') : tr('Previous task','Предыдущее задание'))
    get('next').setAttribute('aria-label',active ? tr('Next session','Следующий диалог') : tr('Next task','Следующее задание'))
    for (const key of ['prev','next']) get(key).title = get(key).getAttribute('aria-label')
    section.replaceChildren(new Option(tr('All sections','Все разделы'), 'all'),
      ...Object.entries(active ? kinds : groups).map(([key,text]) => new Option(text,key)))
    clear()
  }

  function chooseRun(preferred) {
    const runs = passesFor(model.value)
    run.replaceChildren(...runs.map(value => new Option(value,value)))
    if (runs.includes(preferred)) run.value = preferred
  }

  function filterOptions() {
    const group = (label, entries) => {
      const field = document.createElement('optgroup')
      field.label = label
      field.append(...Object.entries(entries).map(([key,text]) => new Option(text,key)))
      return field
    }
    const previous = outcome.value
    const modes = available(model.value,run.value)
    const {all, ...first} = outcomes
    if (modes.length < primary.length) delete first.allExact
    if (!modes.includes('2.8')) {
      delete first.exact
      delete first.miss
    }
    if (!modes.includes('2.8') || !modes.includes('2.7')) {
      delete first.gain
      delete first.loss
    }
    outcome.replaceChildren(new Option(all,'all'),group(tr('Model replies','Ответы модели'),first))
    if (modes.includes('2.8')) outcome.append(group('2.8 + Core', gates))
    if ([...outcome.options].some(o => o.value === previous)) outcome.value = previous
  }

  function fromURL() {
    const query = new URL(location.href).searchParams
    const requested = data.tasks.findIndex(t => t.id === query.get('task28'))
    model.value = [...model.options].some(o => o.value === query.get('model28')) ?
      query.get('model28') : model.options[0].value
    chooseRun(query.get('pass28'))
    filterOptions()
    const index = requested >= 1000 ? 1 : 0
    last[index] = requested < 0 ? 700 : requested
    activate(index)
  }

  async function verify(bytes, integrity) {
    const digest = await crypto.subtle.digest('SHA-256',bytes)
    check(integrity === 'sha256-' + btoa(String.fromCharCode(...new Uint8Array(digest))))
    return bytes
  }

  async function fetchBytes(path,integrity,limit) {
    const controller = new AbortController()
    const timer = setTimeout(() => controller.abort(),limit)
    try {
      const response = await fetch(path,{
        mode:'same-origin', credentials:'omit', integrity, redirect:'error', signal:controller.signal
      })
      check(response.ok)
      return await verify(await response.arrayBuffer(),integrity)
    } finally { clearTimeout(timer) }
  }

  // The optional transport factors repeated text and identical row tails.
  // Rebuild every position in its original order before verifying the JSON bytes.
  function restore(bytes) {
    if (new Uint8Array(bytes)[0] === 123) return bytes
    const [schema, payload, texts, bodies] = JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes))
    check(schema === 'reading-replies/1')
    for (const body of bodies) {
      if (body[1] !== null) body[1] = texts[body[1]]
      for (const n of [4,5]) {
        if (body[n] && body[n][1] !== null) body[n][1] = texts[body[n][1]]
      }
    }
    for (const [key,indices] of Object.entries(payload.logs)) {
      check(indices.length === payload.tasks.length)
      payload.logs[key] = indices.map((index,i) => [payload.tasks[i].id,...bodies[index]])
    }
    return new TextEncoder().encode(JSON.stringify(payload))
  }

  async function archive() {
    const {packed,packedIntegrity,integrity} = root.dataset
    if (packed && packedIntegrity && typeof DecompressionStream === 'function') {
      try {
        const bytes = await fetchBytes(packed,packedIntegrity,45000)
        const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))
        const raw = await new Response(stream).arrayBuffer()
        return await verify(restore(raw),integrity)
      } catch {
        // Retry against the canonical JSON whenever transport or either digest fails.
      }
    }
    return fetchBytes(get('archive').getAttribute('href'),integrity,120000)
  }

  async function load() {
    if (loading || data) return
    loading = true
    get('load').textContent = tr('Loading replies…', 'Загрузка ответов…')
    get('retry').hidden = true
    try {
      const bytes = await archive()
      const verified = validate(JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes)))
      data = verified
      if (!data.schedule.size) {
        get('load').textContent = tr('No complete runs yet.', 'Завершённых прогонов пока нет.')
        data = null
        return
      }
      model.replaceChildren(...originalModels.filter(o => passesFor(o.value).length))
      get('preview').hidden = !data.preview
      if (data.preview) get('preview').textContent = tr(
        'Preview · Only available runs and modes are shown.',
        'Предпросмотр · Показаны только доступные прогоны и режимы.')
      get('load').textContent = ''
      fromURL()
      get('workspace').hidden = false
    } catch {
      data = null
      get('load').textContent = tr('Could not load and verify these replies.', 'Не удалось загрузить и проверить ответы.')
      get('retry').hidden = false
    } finally {
      loading = false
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

  tabs.forEach((tab,i) => {
    tab.addEventListener('click', () => { if (i !== active) activate(i) })
    tab.addEventListener('keydown', event => {
      if (!['ArrowLeft','ArrowRight','Home','End'].includes(event.key)) return
      event.preventDefault()
      const idx = event.key === 'Home' ? 0 : event.key === 'End' ? 1 : 1-i
      if (idx !== active) activate(idx)
      tabs[idx].focus()
    })
  })
  get('filter').addEventListener('click', () => {
    filters.hidden = !filters.hidden
    get('filter').setAttribute('aria-expanded',String(!filters.hidden))
  })
  get('clear').addEventListener('click', () => { clear(); get('filter').focus() })
  for (const element of [model,run]) element.addEventListener('change', () => {
    if (element === model) chooseRun(run.value)
    const wasFiltered = outcome.value !== 'all'
    filterOptions()
    if (wasFiltered) update()
    else draw()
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
