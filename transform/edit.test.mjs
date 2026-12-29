import assert from "node:assert/strict"
import test from "node:test"
import { editCopy } from "./edit.mjs"

const utf8 = text => new TextEncoder().encode(text)

test("all ranges refer to the original scalar sequence", () => {
  const source = utf8("\uFEFF🌊e\u0301\0\r\n")
  const copy = editCopy(source,
    { kind: "replace", from: 1, to: 2, value: "字字" },
    { kind: "hide", from: 3, to: 4 },
    { kind: "insert", from: 4, to: 4, value: "!" },
    { kind: "slot", from: 4, to: 5 })
  assert.equal(copy.text, "\uFEFF字字e![ ___ ]\r\n")
  assert.deepEqual(copy.restore(), source)
  assert.deepEqual(source, utf8("\uFEFF🌊e\u0301\0\r\n"))
})

test("restoration is independent of the input buffer and earlier copies", () => {
  const source = utf8("HALT")
  const copy = editCopy(source, { kind: "hide", from: 0, to: 4 })
  source.fill(0)
  copy.restore().fill(0)
  assert.equal(copy.text, "")
  assert.deepEqual(copy.restore(), utf8("HALT"))
})

test("the same view can come from different originals", () => {
  const insert = editCopy(utf8(""), { kind: "insert", from: 0, to: 0, value: "é" })
  const replace = editCopy(utf8("e\u0301"), { kind: "replace", from: 0, to: 2, value: "é" })
  assert.equal(insert.text, replace.text)
  assert.deepEqual(insert.restore(), utf8(""))
  assert.deepEqual(replace.restore(), utf8("e\u0301"))
})

test("reject invalid UTF-8, overlapping edits and invalid scalar boundaries", () => {
  const source = utf8("🌊x")
  const hide = { kind: "hide", from: 0, to: 2 }
  assert.throws(() => editCopy(Uint8Array.of(0xff), hide), { code: "INVALID_UTF8" })
  assert.throws(() => editCopy(source, hide, { ...hide, from: 1 }), { code: "OVERLAP" })
  assert.throws(() => editCopy(source, { ...hide, to: 3 }), { code: "INVALID_RANGE" })
  assert.deepEqual(source, utf8("🌊x"))
})
