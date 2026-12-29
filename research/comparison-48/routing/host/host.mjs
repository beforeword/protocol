// Kirill Shebetov · beforeword · beforeword.xyz
import { isProxy, isUint8Array } from 'node:util/types'
import { copyUtf8 } from '../../exact/copy.mjs'
import { renderForm } from '../../exact/form.mjs'

function reject() {
  throw new TypeError('INVALID_REQUEST')
}

// Exactly one flat data object. Do not invoke accessors or resolve inherited fields.
function check(record, payload) {
  if (record === null || typeof record !== 'object' || isProxy(record) ||
      ![null, Object.prototype].includes(Object.getPrototypeOf(record))) reject()
  const fields = Object.getOwnPropertyDescriptors(record)
  const mode = fields.operation?.value
  const keys = ['operation', payload, 'start', 'end']
  if (mode === 'form') keys.push('language', 'number', 'decline')
  else if (mode !== 'copy') reject()
  if (Reflect.ownKeys(fields).length !== keys.length) reject()
  for (const key of keys) {
    if (!Object.hasOwn(fields, key) || !Object.hasOwn(fields[key], 'value')) reject()
  }
  if (!Number.isSafeInteger(record.start) || !Number.isSafeInteger(record.end) ||
      Object.is(record.start, -0) || Object.is(record.end, -0)) reject()
}

export function route(request) {
  if (arguments.length !== 1) reject()
  check(request, 'input')
  const { operation, input, start, end } = request
  if (operation === 'copy') return copyUtf8(operation, input, start, end)
  const { language, number, decline } = request
  return renderForm(operation, input, { language, number, decline, start, end })
}

// Transport adapter. Decode UTF-8 and parse one JSON object with primitive fields.
// JSON.parse collapses duplicate keys. Every field of a flat object has exactly
// one colon outside strings, even when different escape spellings name one key.
export function routeJson(bytes) {
  if (arguments.length !== 1 || !isUint8Array(bytes)) reject()
  const raw = new TextDecoder('utf-8', {fatal:true, ignoreBOM:true}).decode(bytes)
  const line = raw.replace(/\r?\n$/, '')
  if (/[\r\n]/u.test(line)) reject()
  const data = JSON.parse(line)
  check(data, 'text')
  const syntax = line.replace(/"(?:[^"\\]|\\.)*"/gu, '""')
  if ((syntax.match(/:/g) ?? []).length !== Object.keys(data).length ||
      /-|[0-9][.Ee]/u.test(syntax)) reject()
  const { text, ...options } = data
  if (typeof text !== 'string' || /[\ud800-\udfff]/u.test(text)) reject()
  return route({ ...options, input:new TextEncoder().encode(text) })
}
