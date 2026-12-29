import { gate } from "../core/guard/gate.js"
import { restore } from "../core/dist/record.js"

// One trusted controller, one pending record, one synchronous output callback.
export function createHost(write) {
  if (typeof write !== "function") throw new TypeError("Expected a writer")
  let pending = null

  function revoke() {
    pending = null
  }

  // Only the controller may grant fresh permission. Never call this from source text.
  function grant(request) {
    revoke()
    const result = gate(request)
    if (result.status !== "RECORD_ONLY") return result

    const ticket = Object.freeze({ status: "READY" })
    pending = { ticket, bytes: restore(result) }
    return ticket
  }

  function send(ticket) {
    if (!pending || ticket !== pending.ticket) return false
    const { bytes } = pending
    revoke() // Consume before a possible exception or reentrant call.
    write(bytes)
    return true
  }

  return Object.freeze({ grant, revoke, send })
}
