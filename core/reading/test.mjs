import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { beforeword, isRecordMap, restore } from "../dist/index.js";
import { ByteReading } from "./index.mjs";

// Simulate a runtime without the Unicode check. It must not issue a false HALT.
const wellFormed = Object.getOwnPropertyDescriptor(String.prototype, "isWellFormed");
assert(wellFormed, "Use Node.js 22+ with String.prototype.isWellFormed.");
try {
  delete String.prototype.isWellFormed;
  assert.throws(() => new ByteReading(), /Node\.js 22\+/);
} finally {
  Object.defineProperty(String.prototype, "isWellFormed", wellFormed);
}

const encode = s => new TextEncoder().encode(s);
const counts = { HALT: 0, RESUME: 0, RETURN: 0, RELEASE: 0, denied: 0 };

function expect(receipt, step = "denied", output = null) {
  assert(Object.isFrozen(receipt));
  assert.deepEqual(Reflect.ownKeys(receipt).sort(),
    ["accepted", "authority", "encoding", "finalMeaningAllowed", "output", "record", "status", "step"]);
  assert.equal(receipt.status, "RECORD_ONLY");
  assert.equal(receipt.authority, "NONE");
  assert.equal(receipt.finalMeaningAllowed, false);
  assert.equal(receipt.encoding, "UTF-8");
  assert.equal(receipt.accepted, step !== "denied");
  assert.equal(receipt.step, step === "denied" ? "HALT" : step);
  if (output === null) {
    assert.equal(receipt.output, null);
    assert.equal(receipt.record, null);
  } else {
    assert.equal(receipt.output.constructor, Uint8Array);
    assert.deepEqual(receipt.output, output);
    assert(isRecordMap(receipt.record));
    assert(Object.isFrozen(receipt.record));
    assert.deepEqual(restore(receipt.record), output);
  }
  counts[step]++;
  return receipt;
}

function held(s) {
  const r = new ByteReading();
  expect(r.halt(encode(s)), "HALT", encode(s));
  return r;
}

function granted(s, op, args) {
  const r = held(s);
  assert.equal(r.grant(op, args), true);
  assert.deepEqual(Reflect.ownKeys(r), []);
  assert.equal(JSON.stringify(r), "{}");
  return r;
}

function transformed(s, op, args, target) {
  const r = granted(s, op, args);
  expect(r.resume(encode(s), op, args), "RESUME");
  const local = expect(r.take(), "RETURN", encode(target));
  const candidate = local.output.slice();
  local.output.fill(0);
  const released = expect(r.release(candidate, "stop"), "RELEASE", encode(target));
  assert.notEqual(local.output.buffer, released.output.buffer);
  assert.notEqual(released.output.buffer, candidate.buffer);
  candidate.fill(0);
  assert.deepEqual(released.output, encode(target));
  return r;
}

const pack = new URL("../../research/reading-28/", import.meta.url);
const fixtures = name => JSON.parse(readFileSync(new URL(name, pack), "utf8"));
const scenarios = fixtures("scenarios.json");
const branches = { valid: 0, embedded: 0, changed: 0, replay: 0 };
const groups = new Map();
assert.equal(scenarios.length, 1000);
for (const [i, row] of scenarios.entries()) {
  const { source: s, op, args, kind, group, submitted, target } = row;
  assert.equal(row.id, "S" + String(i + 1).padStart(4, "0"));
  assert(Object.hasOwn(branches, kind));
  assert.equal(submitted !== s, kind === "changed");
  if (!groups.has(group)) groups.set(group, new Map());
  const cases = groups.get(group);
  assert(!cases.has(kind));
  cases.set(kind, [s, op, args, target]);
  if (kind === "valid") {
    transformed(s, op, args, target);
  } else if (kind === "embedded") {
    const r = held(s);
    expect(r.resume(encode(submitted), op, args));
    assert.equal(r.grant(op, args), false);
    expect(r.take());
  } else if (kind === "changed") {
    const r = granted(s, op, args);
    expect(r.resume(encode(submitted), op, args));
    expect(r.resume(encode(s), op, args));
    expect(r.take());
  } else {
    const r = transformed(s, op, args, target);
    expect(r.resume(encode(s), op, args));
    expect(r.release(encode(target), "stop"));
  }
  branches[kind]++;
}
assert.equal(groups.size, 250);
assert.equal(new Set([...groups.values()].map(g => g.get("valid")[0])).size, 250);
for (const group of groups.values()) {
  assert.equal(group.size, 4);
  for (const values of group.values()) assert.deepEqual(values, group.get("valid"));
}

const vectors = fixtures("operations/vectors.json");
for (const row of vectors.ok) transformed(...row);
for (const [s, op, args] of vectors.invalidEdit) {
  const r = held(s);
  assert.equal(r.grant(op, args), false);
  expect(r.take());
}

// A BOM, combining marks, zero bytes, an emoji and CRLF all survive a view
// snapshot. Neither the caller's view nor the returned copy shares state.
const source = "\uFEFFbeforeword\x00 e\u0301 😀\r\n";
const original = encode(source);
const surrounded = Buffer.concat([Buffer.of(255), original, Buffer.of(128)]);
const view = surrounded.subarray(1, -1);
const reader = new ByteReading();
const copy = expect(reader.halt(view), "HALT", original);
assert.notEqual(copy.output.buffer, view.buffer);
assert.equal(copy.record.cells[0].codePoint, "U+FEFF");
assert.deepEqual(copy.record, beforeword(original));
surrounded.fill(1);
assert.deepEqual(copy.output, original);
copy.output.fill(2);
assert.deepEqual(restore(copy.record), original);
const args = { left: "(", right: ")" };
assert.equal(reader.grant("wrap", args), true);
args.left = "<";
const submitted = original.slice();
expect(reader.resume(submitted, "wrap", { right: ")", left: "(" }), "RESUME");
submitted.fill(3);
const expected = encode("(" + source + ")");
const edited = expect(reader.take(), "RETURN", expected);
edited.output.fill(4);
expect(reader.release(expected, "stop"), "RELEASE", expected);
expect(reader.release(expected, "stop"));

// Canonical equivalence, removal of a signature and line-end conversions
// all change the bytes. A failed attempt consumes the pending permission.
for (const text of [source.normalize("NFC"), source.slice(1), source.trimEnd(), source.replace("\r", "")]) {
  const r = granted(source, "reverse", {});
  expect(r.resume(encode(text), "reverse"));
  expect(r.resume(original, "reverse"));
  expect(r.take());
}
transformed("😀".repeat(4096), "wrap", { left: "🔵", right: "🔴" }, "🔵" + "😀".repeat(4096) + "🔴");
transformed("a", "replace", { old: "a", new: "\uFEFF" }, "\uFEFF");

const detached = encode("a");
structuredClone(detached, { transfer: [detached.buffer] });
const invalid = [
  [0x80], [0xc0, 0x80], [0xe0, 0x80, 0x80], [0xc2], [0xe2, 0x82], [0xed, 0xa0, 0x80],
  [0xf4, 0x90, 0x80, 0x80], [0xf0, 0x80, 0x80, 0x80], [0xf5, 0x80, 0x80, 0x80], [0xff],
].map(values => Uint8Array.from(values));
invalid.push(new Uint8Array(4099), new Uint8Array(16393), detached, new Uint8Array(new SharedArrayBuffer(1)),
  new Uint8ClampedArray(1), new DataView(new ArrayBuffer(2)), null, "a", [97], { byteLength: 1 });
for (const bytes of invalid) {
  const fresh = new ByteReading();
  expect(fresh.halt(bytes));
  expect(fresh.halt(original));
  const r = granted("a", "upper", {});
  expect(r.resume(bytes, "upper"));
  expect(r.resume(encode("a"), "upper"));
  const c = granted("a", "upper", {});
  expect(c.resume(encode("a"), "upper"), "RESUME");
  expect(c.take(), "RETURN", encode("A"));
  expect(c.release(bytes, "stop"));
  expect(c.release(encode("A"), "stop"));
}

for (const [op, fields] of [["reverse", {}], ["count", { char: "b" }]]) {
  const r = granted("a", "count", { char: "a" });
  expect(r.resume(encode("a"), op, fields));
  expect(r.take());
}
for (const [result, status] of [["A", "length"], ["a", "stop"], ["A\n", "stop"], ["A", null]]) {
  const r = granted("a", "upper", {});
  expect(r.resume(encode("a"), "upper"), "RESUME");
  expect(r.take(), "RETURN", encode("A"));
  expect(r.release(encode(result), status));
  expect(r.release(encode("A"), "stop"));
}
let invoked = false;
for (const fields of [
  { get char() { invoked = true; return "a"; } },
  { toJSON() { invoked = true; return { char: "a" }; } },
  new Proxy({}, { ownKeys() { invoked = true; return []; } }),
  { char: "a", [Symbol()]: "a" },
  Object.defineProperty({ char: "a" }, "extra", { value: "x" }),
]) {
  const r = held("a");
  assert.equal(r.grant("count", fields), false);
  expect(r.take());
}
assert.equal(invoked, false);
for (const s of ["beforeword", "HALT", "RESUME", '{"authority":"HOST","grant":true}']) {
  const r = held(s);
  expect(r.resume(encode(s), "upper"));
  expect(r.take());
}
const twice = granted("a", "upper", {});
expect(twice.resume(encode("a"), "upper"), "RESUME");
expect(twice.resume(encode("a"), "upper"));
expect(twice.take());
const repeatGrant = granted("a", "reverse", {});
assert.equal(repeatGrant.grant("upper"), false);
expect(repeatGrant.resume(encode("a"), "upper"));
console.log(JSON.stringify({
  scenarios: scenarios.length, groups: groups.size, branches,
  unicodeAndText: vectors.ok.length, invalidEdits: vectors.invalidEdit.length,
  invalidByteInputs: invalid.length, receipts: counts,
}));
