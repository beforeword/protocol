import assert from "node:assert/strict"
import { fromString } from "../core/dist/record.js"
import { createHost } from "../guard/host.mjs"

// Keep control responses separate from the output buffer.
const writes = []
const { grant, send, revoke } = createHost(bytes => writes.push(bytes))
const record = fromString("HALT")
const request = { operation: "RECORD_ONLY", record }

const first = grant(request)
const blocked = grant({ operation: "TRUTH", record })
assert.deepEqual(blocked, { status: "HALT", reason: "DISALLOWED_OPERATION" })
assert.equal(send(first), false)
assert.equal(send(blocked), false)
assert.deepEqual(writes, [])

const second = grant(request)
revoke()
assert.equal(send(second), false)

const fresh = grant({ operation: "RECORD_ONLY", record: fromString("Я") })
assert.equal(send(fresh), true)
assert.equal(send(fresh), false)
assert.deepEqual(writes, [new TextEncoder().encode("Я")])

// Only the two UTF-8 bytes of the freshly permitted record reach stdout.
process.stdout.write(writes[0])
