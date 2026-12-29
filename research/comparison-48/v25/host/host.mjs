// Kirill Shebetov · beforeword · beforeword.xyz
import { isProxy, isUint8Array } from 'node:util/types'
import { route as render } from '../../routing/host/host.mjs'

function requireThat(ok) {
  if (!ok) throw new TypeError('INVALID_REQUEST')
}

const pair = ['otherStart', 'otherEnd']
const extras = {
  copy: [], form: ['language', 'number', 'decline'],
  length: [], reverse: [], hyphenate: [], upperFirst: [],
  contains: [...pair, 'format'], countField: pair, hasField: [...pair, 'format'],
  add: [...pair, 'radix'], field: ['position'], scope: ['available', 'required', 'format'],
}

// Accept only the exact fields of one operation. Never evaluate getter functions.
function check(data, payload) {
  requireThat(data !== null && typeof data === 'object' && !isProxy(data) &&
    [Object.prototype, null].includes(Object.getPrototypeOf(data)))
  const fields = Object.getOwnPropertyDescriptors(data)
  requireThat(Object.hasOwn(fields, 'operation') && Object.hasOwn(fields.operation, 'value'))
  const op = fields.operation.value
  requireThat(typeof op === 'string' && Object.hasOwn(extras, op))
  const keys = ['operation', payload, 'start', 'end', ...extras[op]]
  requireThat(Reflect.ownKeys(fields).length === keys.length)
  for (const key of keys) {
    requireThat(Object.hasOwn(fields, key) && Object.hasOwn(fields[key], 'value'))
    if (key !== payload) requireThat(['string','number','boolean'].includes(typeof fields[key].value))
  }
}

function bit(value, format) {
  if (format === 'bit') return value ? '1' : '0'
  if (format === 'en') return value ? 'Yes' : 'No'
  if (format === 'ru') return value ? 'Да' : 'Нет'
  throw new TypeError('INVALID_FORMAT')
}

function fields(text) {
  return text.split(/\p{White_Space}+/u).filter(Boolean)
}

function apply(r, text, other) {
  switch (r.operation) {
    case 'length': return String([...text].length)
    case 'reverse': return [...text].reverse().join('')
    case 'hyphenate': return text.replaceAll(' ', '-')
    case 'upperFirst': {
      const first = text[Symbol.iterator]().next().value
      requireThat(first !== undefined)
      return first.toUpperCase() + text.slice(first.length)
    }
    case 'field': {
      const words = fields(text)
      const n = r.position === 'last' ? words.length : r.position
      requireThat(Number.isSafeInteger(n) && n > 0 && n <= words.length)
      return words[n-1]
    }
    case 'contains':
      requireThat(other.length > 0)
      return bit(text.includes(other), r.format)
    case 'countField':
    case 'hasField': {
      requireThat(other.length > 0 && !/\p{White_Space}/u.test(other))
      let hits = 0
      for (const word of fields(text)) if (word === other) hits++
      return r.operation === 'countField' ? String(hits) : bit(hits > 0, r.format)
    }
    case 'add':
      requireThat(Number.isInteger(r.radix) && r.radix >= 2 && r.radix <= 36)
      requireThat(/^[0-9]+$/.test(text) && /^[0-9]+$/.test(other))
      return (BigInt(text) + BigInt(other)).toString(r.radix)
    case 'scope':
      // The caller supplies both labels. Equality checks only the declared scope.
      requireThat(text.trim().length > 0)
      for (const tag of [r.available,r.required]) {
        requireThat(typeof tag === 'string' && /^[a-z][a-z0-9_-]*$/.test(tag))
      }
      return bit(r.available === r.required, r.format)
    default: throw new TypeError('INVALID_OPERATION')
  }
}

export function route(request) {
  requireThat(arguments.length === 1)
  check(request, 'input')
  const { operation, input, start, end } = request
  if (operation === 'copy' || operation === 'form') return render(request)
  requireThat(isUint8Array(input))
  const snapshot = new Uint8Array(input)
  const decode = (a,b) => {
    const bytes = render({ operation:'copy', input:snapshot, start:a, end:b })
    return new TextDecoder('utf-8', { fatal:true, ignoreBOM:true }).decode(bytes)
  }
  const text = decode(start, end)
  const other = Object.hasOwn(request,'otherStart') ? decode(request.otherStart,request.otherEnd) : null
  return new TextEncoder().encode(apply(request, text, other))
}

export function routeJson(bytes) {
  requireThat(arguments.length === 1 && isUint8Array(bytes))
  const raw = new TextDecoder('utf-8', { fatal:true, ignoreBOM:true }).decode(bytes)
  const line = raw.replace(/\r?\n$/, '')
  requireThat(!/[\r\n]/u.test(line))
  const data = JSON.parse(line)
  check(data, 'text')
  // JSON.parse merges repeated keys. A flat object has one colon per unique key.
  const syntax = line.replace(/"(?:[^"\\]|\\.)*"/gu, '""')
  requireThat((syntax.match(/:/g) ?? []).length === Object.keys(data).length &&
    !/-|[0-9][.Ee]/u.test(syntax))
  const { text, ...options } = data
  requireThat(typeof text === 'string' && !/[\ud800-\udfff]/u.test(text))
  return route({ ...options, input:new TextEncoder().encode(text) })
}
