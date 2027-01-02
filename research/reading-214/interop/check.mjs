// Node.js 24. No third-party imports. Count directly in the supplied byte sequence.
import { readFileSync } from 'node:fs'
import { isDeepStrictEqual } from 'node:util'
import { pathToFileURL } from 'node:url'

class Fault extends Error {
  constructor(code, offset = null) {
    super(code)
    this.result = { code, offset }
  }
}

function stringBytes(text) {
  if (typeof text !== 'string') throw new Fault('INVALID_STRING')
  for (let i = 0; i < text.length; ++i) {
    const cp = text.codePointAt(i)
    if (cp >= 0xD800 && cp <= 0xDFFF) throw new Fault('INVALID_UTF16', i)
    if (cp > 0xFFFF) i++
  }
  return Buffer.from(text, 'utf8')
}

function sourceBytes(q) {
  if (Object.hasOwn(q, 'hex') === Object.hasOwn(q, 'source')) throw new Fault('INVALID_INPUT')
  if (Object.hasOwn(q, 'source')) return stringBytes(q.source)
  if (typeof q.hex !== 'string' || q.hex.length % 2 || /[^0-9a-f]/.test(q.hex)) throw new Fault('INVALID_HEX')
  return Buffer.from(q.hex, 'hex')
}

function index(n, max = Number.MAX_SAFE_INTEGER) {
  if (!Number.isSafeInteger(n) || Object.is(n, -0) || n < 0 || n > max) throw new Fault('INVALID_RANGE')
  return n
}

function readScalar(bytes, at) {
  const x = bytes[at]
  if (x < 128) return [x, 1]
  if (x < 0xC2 || x > 0xF4) throw new Fault('INVALID_UTF8', at)
  const width = x < 0xE0 ? 2 : x < 0xF0 ? 3 : 4
  let cp = x & (127 >> width)
  for (let i = 1; i < width; ++i) {
    const b = bytes[at + i]
    if ((b & 0xC0) !== 0x80) throw new Fault('INVALID_UTF8', at)
    cp = (cp << 6) | (b & 0x3F)
  }
  if ((width === 3 && cp < 0x800) || (width === 4 && cp < 0x10000) ||
      cp > 0x10FFFF || (cp >= 0xD800 && cp <= 0xDFFF)) throw new Fault('INVALID_UTF8', at)
  return [cp, width]
}

export function extract(bytes, axis, from, to) {
  const edges = [[0, 0]], values = []
  const reverse = { byte: new Map([[0, 0]]), utf16: new Map([[0, 0]]) }
  let b = 0, u = 0
  while (b < bytes.length) {
    const [code, size] = readScalar(bytes, b)
    values.push(String.fromCodePoint(code))
    b += size
    u += code > 0xFFFF ? 2 : 1
    edges.push([b, u])
    reverse.byte.set(b, values.length)
    reverse.utf16.set(u, values.length)
  }
  const source = values.join('')
  function lineOffset(position) {
    if (!Array.isArray(position) || position.length !== 2) throw new Fault('INVALID_RANGE')
    const line = index(position[0]), column = index(position[1])
    let first = 0, n = 0
    for (let k = 0; k <= source.length; k++) {
      if (k < source.length && source[k] !== '\r' && source[k] !== '\n') continue
      if (n === line) return first + Math.min(k - first, column)
      n++
      if (source[k] === '\r' && source[k + 1] === '\n') k++
      first = k + 1
    }
    throw new Fault('INVALID_RANGE')
  }
  function edge(pos) {
    if (axis === 'scalar') return index(pos, values.length)
    if (axis !== 'byte' && axis !== 'utf16' && axis !== 'line') throw new Fault('INVALID_RANGE')
    const key = axis === 'line' ? 'utf16' : axis
    const offset = axis === 'line' ? lineOffset(pos) : index(pos, axis === 'byte' ? b : u)
    const value = reverse[key].get(offset)
    if (value === undefined) throw new Fault('NOT_BOUNDARY', offset)
    return value
  }
  const a = edge(from), z = edge(to)
  if (a > z) throw new Fault('INVALID_RANGE')
  const [byteStart, utf16Start] = edges[a], [byteEnd, utf16End] = edges[z]
  const exact = source.slice(utf16Start, utf16End)
  const part = Buffer.from(bytes.subarray(byteStart, byteEnd))
  if (!part.equals(stringBytes(exact)) || exact !== values.slice(a, z).join('')) throw Error('slice mismatch')
  return { span: { from: a, to: z, byteStart, byteEnd, utf16Start, utf16End }, exact, hex: part.toString('hex') }
}

export function select(q) {
  try {
    if (typeof q !== 'object' || q === null || Array.isArray(q)) throw new Fault('INVALID_INPUT')
    const result = extract(sourceBytes(q), q.axis, q.from, q.to)
    if (Object.hasOwn(q, 'repeat')) result.same = stringBytes(q.repeat).equals(Buffer.from(result.hex, 'hex'))
    return result
  } catch (e) {
    if (e instanceof Fault) return e.result
    throw e
  }
}

function parse(bytes) {
  return JSON.parse(new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(bytes))
}
// JSON.stringify would otherwise rewrite the negative-zero rejection case as zero.
const emit = obj => process.stdout.write(JSON.stringify(obj, (_k, v) =>
  Object.is(v, -0) ? JSON.rawJSON('-0') : v) + '\n')

function main(args) {
  const [mode, axis, from, to] = args
  if (mode === '--extract' && args.length === 4) {
    const output = extract(readFileSync(0), axis, JSON.parse(from), JSON.parse(to))
    return process.stdout.write(Buffer.from(output.hex, 'hex'))
  }
  if (args.length > 1) throw Error('unexpected arguments')
  if (mode === '--one') return emit(select(parse(readFileSync(0))))
  if (mode === '--batch') return emit(parse(readFileSync(0)).map(select))
  const rows = parse(readFileSync(new URL('./vectors.json', import.meta.url)))
  if (mode === '--requests') return emit(rows.map(r => r.request))
  if (![undefined, '--emit', '--verify'].includes(mode)) throw Error('unknown arguments')
  const output = mode === '--verify' ? parse(readFileSync(0)) : rows.map(r => select(r.request))
  if (!Array.isArray(output) || rows.length !== output.length || !rows.length) throw Error('answer count')
  for (let i = 0; i < rows.length; ++i) {
    if (!isDeepStrictEqual(output[i], rows[i].expected)) throw Error('mismatch ' + rows[i].id)
  }
  emit(mode === '--emit' ? output : { matched: rows.length, rejections: output.filter(x => Object.hasOwn(x, 'code')).length })
}

if (process.argv[1] && pathToFileURL(process.argv[1]).href === import.meta.url) {
  try {
    main(process.argv.slice(2))
  } catch (e) {
    console.error(e instanceof Fault ? JSON.stringify(e.result) : e.message)
    process.exitCode = 1
  }
}
