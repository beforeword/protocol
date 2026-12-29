// beforeword · Kirill Shebetov · beforeword.xyz
import { constants as flags, lstatSync, openSync, fstatSync, readSync, closeSync } from 'node:fs'
import { createHash } from 'node:crypto'
import { isAbsolute } from 'node:path'
import { isAsyncFunction, isGeneratorFunction, isProxy } from 'node:util/types'

function record(decision, invoked) {
  return Object.freeze({ status:'RECORD_ONLY', authority:'NONE', finalMeaningAllowed:false,
    operation:'INSPECT_SNAPSHOT', decision, invoked })
}
const halt = record('HALT',false)

function stamp(st) {
  if (!st.isFile() || st.size > 1048576n) throw new Error()
  return [st.dev,st.ino,st.size,st.mtimeNs,st.ctimeNs].join('/')
}

function snapshot(path, expected, pinned) {
  const fd = openSync(path,flags.O_RDONLY | flags.O_NOFOLLOW | flags.O_NONBLOCK)
  try {
    const st = fstatSync(fd,{bigint:true})
    if (stamp(st) !== pinned) throw new Error()
    const bytes = Buffer.alloc(Number(st.size))
    for (let n=0; n < bytes.length;) {
      const count = readSync(fd,bytes,n,bytes.length-n,null)
      if (!count) throw new Error()
      n += count
    }
    if (readSync(fd,Buffer.alloc(1),0,1,null) ||
        createHash('sha256').update(bytes).digest('hex') !== expected ||
        stamp(fstatSync(fd,{bigint:true})) !== pinned ||
        stamp(lstatSync(path,{bigint:true})) !== pinned) throw new Error()
    return bytes
  } finally { closeSync(fd) }
}

// Only the trusted host constructs this closure and calls request().
export function bindFile(operation, path, sha256, inspect) {
  const valid = arguments.length === 4 && operation === 'INSPECT_SNAPSHOT' &&
    typeof path === 'string' && isAbsolute(path) && !path.includes('\0') &&
    path.isWellFormed() && typeof sha256 === 'string' && sha256.length === 64 &&
    /^[a-f0-9]+$/.test(sha256) && typeof inspect === 'function' && !isProxy(inspect) &&
    !isAsyncFunction(inspect) && !isGeneratorFunction(inspect) &&
    flags.O_NOFOLLOW > 0 && flags.O_NONBLOCK > 0
  let fresh = true, token = null, pinned
  function revoke() { fresh = false; token = null }
  function request() {
    if (!fresh || !valid || arguments.length) { revoke(); return halt }
    fresh = false
    try {
      pinned = stamp(lstatSync(path,{bigint:true}))
      token = Object.freeze(Object.create(null))
      return token
    } catch { return halt }
  }
  function run(ticket) {
    const allowed = token !== null && ticket === token && arguments.length === 1
    revoke()
    if (!allowed) return halt
    let bytes
    try { bytes = snapshot(path,sha256,pinned) } catch { return halt }
    try { inspect(bytes) } catch { return record('HALT',true) }
    return record('RETURNED',true)
  }
  return Object.freeze({request,run,revoke})
}
