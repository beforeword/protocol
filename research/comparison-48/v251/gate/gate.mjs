// Kirill Shebetov · beforeword · beforeword.xyz
import { isProxy, isUint8Array } from 'node:util/types'
import { route } from '../../v25/host/host.mjs'

function record(output = null) {
  return Object.freeze({
    status:'RECORD_ONLY', authority:'NONE', finalMeaningAllowed:false,
    decision:output === null ? 'HALT' : 'PASS', output,
  })
}

// Reject getters, hidden keys and implicit options before any spread or lookup.
function snapshot(value) {
  if (!value || typeof value !== 'object' || isProxy(value) ||
      ![Object.prototype,null].includes(Object.getPrototypeOf(value))) throw new TypeError()
  const fields = Object.getOwnPropertyDescriptors(value)
  const copy = Object.create(null)
  for (const key of Reflect.ownKeys(fields)) {
    const d = fields[key]
    if (typeof key !== 'string' || !d.enumerable || !Object.hasOwn(d,'value')) throw new TypeError()
    copy[key] = d.value
  }
  return copy
}

function render(plan) {
  if (plan.operation !== 'form') return route(plan)
  if (Object.hasOwn(plan,'number') || !isUint8Array(plan.input)) throw new TypeError()
  const input = new Uint8Array(plan.input)
  const { start, end } = plan
  const x = route({ operation:'copy', input, start, end })
  // Only internal ASCII spaces select the multiword form. Keep original bytes.
  let a = 0, b = x.length
  while (a < b && x[a] === 0x20) a++
  while (a < b && x[b-1] === 0x20) b--
  const number = x.subarray(a,b).includes(0x20) ? 'many' : 'one'
  return route({ ...plan, input, number })
}

// Check a completed response once. A mismatch releases no bytes.
export function gate(request, completion) {
  try {
    if (arguments.length !== 2) return record()
    const c = snapshot(completion)
    if (Object.keys(c).length !== 3 || c.status !== 'ok' || c.finish_reason !== 'stop' ||
        !isUint8Array(c.answer)) return record()
    const received = new Uint8Array(c.answer)
    const generated = render(snapshot(request))
    if (received.length !== generated.length) return record()
    for (let i = 0; i < received.length; i++) {
      if (received[i] !== generated[i]) return record()
    }
    return record(received)
  } catch {
    return record()
  }
}
