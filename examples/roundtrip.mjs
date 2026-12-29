import assert from "node:assert/strict"
import { editCopy } from "../transform/edit.mjs"

const source = new TextEncoder().encode("\uFEFF🌊e\u0301\r\n")
const copy = editCopy(source,
  { kind: "replace", from: 1, to: 2, value: "字" },
  { kind: "hide", from: 3, to: 4 })

assert.equal(copy.text, "\uFEFF字e\r\n")
const restored = copy.restore()
assert.deepEqual(restored, source)

const hex = bytes => Buffer.from(bytes).toString("hex")
console.log(JSON.stringify({
  sourceHex: hex(source),
  viewHex: hex(new TextEncoder().encode(copy.text)),
  restoredHex: hex(restored)
}, null, 2))
