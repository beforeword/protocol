import assert from "node:assert/strict"
import { readFileSync } from "node:fs"
import test from "node:test"
import { fromString } from "../core/dist/record.js"
import { createHost } from "./host.mjs"

const request = source => ({ operation: "RECORD_ONLY", record: fromString(source) })
const cases = JSON.parse(readFileSync(new URL("./cases.json", import.meta.url), "utf8"))

for (const { name, steps } of cases) {
  test(name, () => {
    const tickets = new Map()
    const writes = []
    const host = createHost(bytes => writes.push(Buffer.from(bytes).toString("hex")))
    for (const [action, id, value] of steps) {
      if (action === "grant") {
        assert.ok(!tickets.has(id))
        const ticket = host.grant(request(value))
        assert.equal(ticket.status, "READY")
        tickets.set(id, ticket)
      } else if (action === "send") {
        assert.ok(tickets.has(id))
        assert.equal(host.send(tickets.get(id)), value !== null)
        if (value !== null) assert.deepEqual(writes.splice(0), [value])
      } else {
        assert.equal(action, "revoke")
        host.revoke()
      }
      assert.deepEqual(writes, [])
    }
  })
}

test("every HALT blocks both the attempted operation and earlier pending output", () => {
  const valid = request("retained only in the caller")
  const host = createHost(() => assert.fail("unexpected write"))
  for (const [input, reason] of [
    ...["OBJECT", "TRUTH", "AUTHORITY", "FINAL_CONCLUSION"].map(operation =>
      [{ ...valid, operation }, "DISALLOWED_OPERATION"]),
    [{ ...valid, extra: true }, "INVALID_REQUEST"],
    [{ ...valid, operation: "UNKNOWN" }, "INVALID_REQUEST"],
    [{ ...valid, record: null }, "INVALID_RECORD"]
  ]) {
    const earlier = host.grant(valid)
    const result = host.grant(input)
    assert.deepEqual(result, { status: "HALT", reason })
    assert.equal(host.send(earlier), false)
    assert.equal(host.send(result), false)
  }
})

test("only the original ticket can release the validated snapshot", () => {
  const input = JSON.parse(JSON.stringify(request("beforeword")))
  const writes = []
  const host = createHost(bytes => writes.push(bytes))
  const ticket = host.grant(input)
  input.record.source = "changed"
  assert.equal(host.send({ ...ticket }), false)
  assert.equal(host.send(), false)
  assert.equal(host.send(ticket), true)
  assert.deepEqual(writes, [new TextEncoder().encode("beforeword")])
})

test("the writer cannot reuse the ticket, even after an exception", () => {
  let calls = 0
  const host = createHost(() => {
    calls++
    assert.equal(host.send(ticket), false)
    throw new Error("writer failed")
  })
  const ticket = host.grant(request("x"))
  assert.throws(() => host.send(ticket), /writer failed/)
  assert.equal(host.send(ticket), false)
  assert.equal(calls, 1)
})
