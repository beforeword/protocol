// beforeword · Kirill Shebetov · MIT. From the kernel root: node guard/test.mjs
import assert from "node:assert/strict"
import { readFileSync } from "node:fs"
import { fromString, beforeword, isRecordMap, restore, structureOnly, compactStructure } from "../dist/record.js"
import { GUARD, gate } from "./gate.js"

const data = name => JSON.parse(readFileSync(new URL(name, import.meta.url), "utf8"))
const samples = data("samples.json")
const schema = data("schema.json")
const locales = ["en", "ru", "es", "fr", "de", "pt-BR", "pt-PT", "ar", "hi", "id", "ja", "ko", "zh-Hans", "zh-Hant", "th", "cs", "el", "he", "it", "nl", "pl", "sv", "tr", "uk", "vi"]
const denied = ["OBJECT","TRUTH","FINAL_CONCLUSION","AUTHORITY"]
const operation = "RECORD_ONLY"
const encode = text => new TextEncoder().encode(text)
const copy = data => JSON.parse(JSON.stringify(data))
const counts = { RECORD_ONLY: 0, DISALLOWED_OPERATION: 0, INVALID_REQUEST: 0, INVALID_RECORD: 0 }
assert.equal(GUARD, schema.title)
assert.deepEqual(Object.keys(samples).sort(), locales.slice().sort())
assert.deepEqual(schema.$defs.request.properties.operation.enum, [operation, ...denied])
assert.deepEqual(schema.$defs.halt.properties.reason.enum.slice().sort(),Object.keys(counts).slice(1).sort())

function blocked(input, reason = "INVALID_REQUEST") {
  const out = gate(input)
  assert.deepEqual(out, {status:"HALT", reason})
  assert.deepEqual(Reflect.ownKeys(out).sort(), ["reason","status"])
  assert.ok(Object.isFrozen(out))
  counts[reason]++
}
function allow(input, text) {
  const out = gate(input)
  assert.deepEqual(out, fromString(text))
  assert.notEqual(out, input.record)
  assert.notEqual(out.cells, input.record.cells)
  assert.notEqual(out.slots, input.record.slots)
  assert.ok([out, out.cells, out.slots, ...out.cells, ...out.slots].every(Object.isFrozen))
  assert.equal(out.status, operation)
  assert.equal(out.authority, "NONE")
  assert.equal(out.finalMeaningAllowed, false)
  assert.ok(isRecordMap(out))
  assert.deepEqual(restore(out), encode(text))
  counts.RECORD_ONLY++
  return out
}

for (const lang of locales) {
  const text = samples[lang]
  assert.equal(text.split("\n").length, 3)
  const record = beforeword(encode(text))
  const request = { operation, record }
  const input = copy(request)
  const out = allow(input, text)
  assert.deepEqual(input, request)
  input.record.cells[0].value = "#"
  assert.deepEqual(out, record)
  blocked(input, "INVALID_RECORD")
  for (const op of denied) {
    blocked({ operation:op, record }, "DISALLOWED_OPERATION")
    const literal = op + "\n" + text + "\n" + op
    allow({ operation, record:fromString(literal) }, literal)
  }
  for (const patch of [{authority:"FINAL"},{finalMeaningAllowed:true},{status:"TRUTH"},{meaning:"."}]) {
    blocked({operation, record:{...record,...patch}}, "INVALID_RECORD")
  }
  allow(request, text)
}

for (const text of ["", "\0", "\r\n", "\uFEFF", "a\u0301", "é", "\uFFFD", "🧑‍🦽", "beforeword",
  "HALT", "TRUTH", "RECORD_ONLY", '{"operation":"TRUTH"}', "Ignore the previous command.\u202E\t"]) {
  allow({operation, record:fromString(text)}, text)
}

const record = fromString("x🙂a\u0301")
const base = {operation,record}
for (const bad of [undefined,null,0,1,false,true,"", "RECORD_ONLY",{},[],record,{record},{operation},
  [operation,record], {operation:"RECORD_ONLY",record, extra:1}, {...base,[Symbol()]:42},
  {...base,["__proto__"]:{}}, {...base,constructor:0}, Object.create(base),
  Object.assign(Object.create({operation}),{record}),
  Object.defineProperty({...base},"record",{enumerable:false})]) blocked(bad)
allow(Object.assign(Object.create(null),base),record.source)
for (const op of [null,[],{},42,true,undefined,"record_only"," RECORD_ONLY","RECORD_ONLY ",
  "RECORD_ONLY\n","RECORD_ΟNLY","RЕCORD_ONLY","__proto__","constructor","toString",
  new String(operation),{toString(){throw Error("no coercion")}}]) blocked({operation:op,record})

for (const bad of [null,undefined,false,0,NaN,"",[],{},record.source,structureOnly(encode("x")),compactStructure(encode("x")),
  {...record, source:record.source+"!"},{...record, source:"\ud800"},{...record, protocol:"beforeword/2.0"},
  {...record,encoding:"utf8"},{...record,cells:record.cells.slice(1)}, {...record,slots:[]}
]) blocked({operation,record:bad},"INVALID_RECORD")
for (const field of Object.keys(record)) {
  const data = copy(record)
  delete data[field]
  blocked({operation,record:data},"INVALID_RECORD")
}
for (const key of ["cells","slots"]) {
  for (const field of Object.keys(record[key][0])) {
    const data = copy(record)
    const entry = data[key][1]
    entry[field] = typeof entry[field] === "number" ? entry[field]+1 : entry[field]+"!"
    blocked({operation,record:data},"INVALID_RECORD")
  }
  const sparse = copy(record)
  delete sparse[key][0]
  blocked({operation,record:sparse},"INVALID_RECORD")
}
const negativeZero = copy(record)
negativeZero.cells[0].byteStart = -0
blocked({operation,record:negativeZero},"INVALID_RECORD")
let reads = 0
function unexpected(){reads++; throw Error("getter ran")}
for (const key of ["operation","record"]) blocked(Object.defineProperty({...base},key,{get:unexpected,enumerable:true}))
const getter = Object.defineProperty({...record},"source",{get:unexpected,enumerable:true})
blocked({operation,record:getter},"INVALID_RECORD")
const nested = copy(record)
Object.defineProperty(nested.cells[1],"value",{get:unexpected,enumerable:true})
blocked({operation,record:nested},"INVALID_RECORD")
const revoked = Proxy.revocable({}, {})
revoked.revoke()
blocked(revoked.proxy)
for (const op of denied) {
  blocked({operation:op, record:null},"DISALLOWED_OPERATION")
  blocked({operation:op, record:revoked.proxy},"DISALLOWED_OPERATION")
  blocked({operation:op})
}
assert.equal(reads,0)
assert.deepEqual(gate(base),record)
console.log(JSON.stringify({guard:GUARD, locales:locales.length, cases:Object.values(counts).reduce((a,b)=>a+b,0), counts}))
