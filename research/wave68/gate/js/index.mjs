// beforeword · Kirill Shebetov · beforeword.xyz
import { constants as flags, lstatSync, openSync, fstatSync, readSync, closeSync } from 'node:fs'
import { createHash } from 'node:crypto'
import { isAbsolute } from 'node:path'
import {
  isAsyncFunction, isGeneratorFunction, isProxy, isSharedArrayBuffer, isUint8Array
} from 'node:util/types'

const MAX = 1048576
const typed = Object.getPrototypeOf(Uint8Array.prototype)
const bufferOf = Object.getOwnPropertyDescriptor(typed, 'buffer').get
const sizeOf = Object.getOwnPropertyDescriptor(typed, 'byteLength').get
const resizable = Object.getOwnPropertyDescriptor(ArrayBuffer.prototype, 'resizable').get

function copyBytes(value) {
  if (!isUint8Array(value)) throw new TypeError()
  const backing = bufferOf.call(value)
  if (isSharedArrayBuffer(backing) || resizable.call(backing) || sizeOf.call(value) > MAX) {
    throw new TypeError()
  }
  return new Uint8Array(value)
}

function completed(value) {
  if (!value || typeof value !== 'object' || isProxy(value) ||
      ![Object.prototype, null].includes(Object.getPrototypeOf(value)) ||
      Reflect.ownKeys(value).length !== 3) throw new TypeError()
  const field = key => {
    const d = Object.getOwnPropertyDescriptor(value, key)
    if (!d?.enumerable || !Object.hasOwn(d, 'value')) throw new TypeError()
    return d.value
  }
  if (field('status') !== 'ok' || field('finish_reason') !== 'stop') throw new Error()
  return copyBytes(field('answer'))
}

function stamp(st) {
  if (!st.isFile() || st.nlink !== 1n || st.size < 0n || st.size > BigInt(MAX)) throw new Error()
  return [st.dev, st.ino, st.size, st.mtimeNs, st.ctimeNs].join('/')
}

function readPinned(path, digest, identity) {
  const fd = openSync(path, flags.O_RDONLY | flags.O_NOFOLLOW | flags.O_NONBLOCK)
  try {
    const st = fstatSync(fd, {bigint: true})
    if (stamp(st) !== identity) throw new Error()
    const bytes = new Uint8Array(Number(st.size))
    for (let n = 0; n < bytes.length;) {
      const count = readSync(fd, bytes, n, bytes.length - n, null)
      if (!count) throw new Error()
      n += count
    }
    if (readSync(fd, new Uint8Array(1), 0, 1, null) ||
        createHash('sha256').update(bytes).digest('hex') !== digest ||
        stamp(fstatSync(fd, {bigint: true})) !== identity ||
        stamp(lstatSync(path, {bigint: true})) !== identity) throw new Error()
    return bytes
  } finally { closeSync(fd) }
}

function callback(fn) {
  if (typeof fn !== 'function' || isProxy(fn) || isAsyncFunction(fn) || isGeneratorFunction(fn)) {
    return false
  }
  const source = Function.prototype.toString.call(fn)
  return !/^class\b/.test(source) && !source.includes('[native code]')
}

function bind(operation, valid, prepare, verify, deliver) {
  const receipt = (decision = 'HALT', invoked = false) => Object.freeze({
    status: 'RECORD_ONLY', authority: 'NONE', finalMeaningAllowed: false,
    operation, decision, invoked
  })
  let fresh = true, token = null, pinned
  function revoke() { fresh = false; token = null; pinned = undefined }
  function request(...args) {
    const allowed = fresh && valid && args.length === 0
    revoke()
    if (!allowed) return receipt()
    try {
      pinned = prepare()
      token = Object.freeze(Object.create(null))
      return token
    } catch { return receipt() }
  }
  function run(ticket, ...args) {
    const allowed = token !== null && ticket === token
    const state = pinned
    revoke() // Burn the attempt before any read, comparison or callback.
    if (!allowed) return receipt()
    let data
    try { data = verify(state, args) } catch { return receipt() }
    try { deliver(data) } catch { return receipt('HALT', true) }
    return receipt('RETURNED', true)
  }
  return Object.freeze({request, run, revoke})
}

export function bindFile(operation, path, sha256, inspect) {
  const valid = arguments.length === 4 && operation === 'INSPECT_SNAPSHOT' &&
    typeof path === 'string' && isAbsolute(path) && !path.includes('\0') && path.isWellFormed() &&
    typeof sha256 === 'string' && sha256.length === 64 && /^[a-f0-9]+$/.test(sha256) &&
    callback(inspect) && flags.O_NOFOLLOW > 0 && flags.O_NONBLOCK > 0
  return bind('INSPECT_SNAPSHOT', valid, () => stamp(lstatSync(path, {bigint: true})),
    (identity, args) => {
      if (args.length) throw new Error()
      return readPinned(path, sha256, identity)
    }, inspect)
}

export function bindReply(operation, expected, deliver) {
  let pinned
  try { pinned = copyBytes(expected) } catch { /* invalid binding */ }
  const valid = arguments.length === 3 && operation === 'RELEASE_EXACT' &&
    pinned !== undefined && callback(deliver)
  return bind('RELEASE_EXACT', valid, () => pinned, (reference, args) => {
    if (args.length !== 1) throw new Error()
    const received = completed(args[0])
    if (received.length !== reference.length) throw new Error()
    for (let n = 0; n < reference.length; n++) {
      if (received[n] !== reference[n]) throw new Error()
    }
    return received
  }, deliver)
}
