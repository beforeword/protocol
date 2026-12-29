import api from './selection.cjs'

const docs = new Map(), tickets = new Map()
const ask = 'beforeword.question', emit = 'beforeword.export'
let lang = 'en', state = 'new', serial = 0
const send = packet => {
  const body = JSON.stringify({ jsonrpc: '2.0', ...packet })
  process.stdout.write('Content-Length: ' + Buffer.byteLength(body) + '\r\n\r\n' + body)
}
const error = (id, code, message) => send({ id, error: {code, message} })
const invalidate = uri => {
  for (const [key, ticket] of tickets) if (ticket.uri === uri) tickets.delete(key)
}

function sync(method, params) {
  const {uri, version, text} = params.textDocument
  if (typeof uri !== 'string') return
  const prior = docs.get(uri)
  if (method === 'textDocument/didClose') {
    invalidate(uri)
    docs.delete(uri)
    return
  }
  if (!Number.isSafeInteger(version)) throw new RangeError()
  if (method === 'textDocument/didOpen') {
    invalidate(uri)
    docs.set(uri, { text: api.valid(text), version })
    return
  }
  if (!prior || version <= prior.version) return
  invalidate(uri)
  let next = prior.text
  for (const change of params.contentChanges) {
    const replacement = api.valid(change.text)
    if (change.range === undefined) next = replacement
    else {
      const [from,to] = api.offsets(next, change.range)
      next = next.slice(0,from) + replacement + next.slice(to)
    }
  }
  docs.set(uri, {text: next, version})
}

function dispatch(packet) {
  if (!packet || packet.jsonrpc !== '2.0' || typeof packet.method !== 'string') {
    return error(null,-32600,'Invalid Request')
  }
  const { id, method, params: p } = packet
  const notify = id === undefined
  const reply = result => send({id, result})
  if (method === 'exit' && notify) {
    process.exitCode = state === 'shutdown' ? 0 : 1
    state = 'exit'
    process.stdin.destroy()
    return
  }
  try {
    if (state === 'new') {
      if (notify) return
      if (method !== 'initialize') return error(id,-32002,'Server not initialized')
      lang = api.language(p?.initializationOptions?.language ?? p?.locale)
      state = 'running'
      return reply({capabilities: {
        positionEncoding: 'utf-16', textDocumentSync: {openClose: true, change: 2},
        codeActionProvider: true, executeCommandProvider: { commands: [ask, emit] }
      }})
    }
    if (state !== 'running' || method === 'initialize') {
      if (!notify) error(id,-32600,'Invalid lifecycle request')
      return
    }
    if (notify) {
      if (['textDocument/didOpen','textDocument/didChange','textDocument/didClose'].includes(method)) sync(method,p)
      return
    }
    if (method === 'shutdown') {
      state = 'shutdown'
      docs.clear()
      tickets.clear()
      return reply(null)
    }
    if (method === 'textDocument/codeAction') {
      const {uri} = p.textDocument
      const doc = docs.get(uri)
      if (!doc || p.context?.triggerKind === 2 || p.context?.only?.length ||
          !api.selection(doc.text,p.range)) return reply([])
      const actions = [ask,emit].map(command => {
        const key = String(++serial)
        tickets.set(key, {uri, version: doc.version, range: p.range, command})
        if (tickets.size > 256) tickets.delete(tickets.keys().next().value)
        return {title: words()[command === ask ? 'ask' : 'export'], command, arguments: [key]}
      })
      return reply(actions)
    }
    if (method === 'workspace/executeCommand') {
      const key = p.arguments?.[0], ticket = tickets.get(key)
      if (!ticket || ticket.command !== p.command) return error(id,-32801,words().invalid)
      tickets.delete(key)
      const doc = docs.get(ticket.uri)
      if (!doc || doc.version !== ticket.version) return error(id,-32801,words().invalid)
      if (p.command === emit) return reply(api.annotation(doc.text, ticket.range,lang))
      const {exact} = api.selection(doc.text,ticket.range)
      send({method: 'window/showMessage',params:{type: 3,message:exact+'\n\n'+words().question}})
      return reply(null)
    }
    error(id,-32601,'Method not found')
  } catch {
    // A broken edit must not leave an old snapshot eligible for export.
    if (notify && method.startsWith('textDocument/')) {
      const uri = p?.textDocument?.uri
      invalidate(uri)
      docs.delete(uri)
    } else if (!notify) error(id,-32602,words().invalid)
  }
}
const words = () => api.words[lang]

// Parse byte counts before UTF-8 decoding, including split and coalesced frames.
let pending = Buffer.alloc(0), size = null
process.stdin.on('data', chunk => {
  pending = Buffer.concat([pending,chunk])
  while (state !== 'exit') {
    if (size === null) {
      const split = pending.indexOf('\r\n\r\n')
      if (split < 0 && pending.length < 8192) return
      const headers = pending.subarray(0,Math.max(split,0)).toString('ascii').split('\r\n')
      const lengths = headers.filter(h=>/^Content-Length:/i.test(h))
      size = lengths.length === 1 && /^Content-Length:\s*\d+\s*$/i.test(lengths[0])
        ? Number(lengths[0].split(':')[1]) : -1
      if (split < 0 || split > 8192 || size < 0 || size > 32*1024*1024) {
        error(null,-32700,'Invalid framing')
        process.exitCode = 1
        process.stdin.destroy()
        return
      }
      pending = pending.subarray(split+4)
    }
    if (pending.length < size) return
    const raw = pending.subarray(0,size)
    pending = pending.subarray(size)
    size = null
    let packet
    try { packet = JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(raw)) }
    catch { error(null,-32700,'Parse error'); continue }
    dispatch(packet)
  }
})
