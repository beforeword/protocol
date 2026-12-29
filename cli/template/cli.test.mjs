import test from 'node:test'
import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'
import { readFileSync } from 'node:fs'
import { createHash } from 'node:crypto'
import { createHost } from './guard/host.mjs'
import { fromString } from './core/dist/record.js'

const cmd = (args, input = '') => spawnSync(process.execPath, [fileURLToPath(new URL('./cli.mjs', import.meta.url)), ...args], { input })
const value = r => { assert.equal(r.status, 0); return JSON.parse(r.stdout) }
const input = Buffer.from('\ufeffЯe\u0301 🌊\r\n\u0000HALT')
test('record retains source bytes and scalar coordinates', () => {
  const r = value(cmd(['record'], input))
  assert.deepEqual(Buffer.from(r.source), input)
  assert.equal(r.status, 'RECORD_ONLY')
  assert.equal(r.authority, 'NONE')
  assert.equal(r.finalMeaningAllowed, false)
  assert.equal(r.cells.length, [...input.toString()].length)
  assert.equal(r.cells.at(-1).byteEnd, input.length)
  assert.equal(value(cmd(['compact'], input)).source, undefined)
})
test('positive grant preserves every byte, including an empty record', () => {
  for (const b of [input, Buffer.from('TRUTH'), Buffer.alloc(0)]) {
    const r = cmd(['guard', 'RECORD_ONLY'], b)
    assert.equal(r.status, 0)
    assert.deepEqual(r.stdout, b)
    assert.equal(r.stderr.length, 0)
  }
})
test('denied or unknown operations never send the supplied record', () => {
  for (const op of ['TRUTH', 'OBJECT', 'AUTHORITY', 'FINAL_CONCLUSION', 'record_only']) {
    const r = cmd(['guard', op], input)
    assert.equal(r.status, 2)
    assert.equal(r.stdout.length, 0)
    assert.deepEqual(JSON.parse(r.stderr), {status:'HALT', reason:op === 'record_only' ? 'INVALID_REQUEST' : 'DISALLOWED_OPERATION'})
  }
})
test('invalid UTF-8 stops before any output', () => {
  for (const args of [['guard','RECORD_ONLY'], ['record'], ['compact']]) {
    const r = cmd(args, Buffer.from([65, 0xc3, 40]))
    assert.equal(r.status, 3)
    assert.equal(r.stdout.length, 0)
    assert.deepEqual(JSON.parse(r.stderr), {error:'INVALID_UTF8',offset:1})
  }
})
test('a revoked or consumed ticket cannot write', () => {
  const writes = []
  const h = createHost(b => writes.push(Buffer.from(b)))
  const request = { operation:'RECORD_ONLY', record:fromString('Я') }
  const old = h.grant(request)
  h.grant({...request, operation:'TRUTH'})
  assert.equal(h.send(old), false)
  const fresh = h.grant(request)
  assert.equal(h.send(fresh), true)
  assert.equal(h.send(fresh), false)
  assert.deepEqual(writes,[Buffer.from('Я')])
})
test('offline replay from 100 captured P23 replies', () => {
  const a = cmd(['replay'])
  assert.deepEqual(a.stdout, cmd(['replay']).stdout)
  const r = value(a)
  assert.equal(r.observations,100)
  assert.deepEqual(Object.values(r.counts).map(c=>[c.action,c.statement,c.both,c.editions]), [[11,25,11,25],[4,25,4,25]])
  assert.equal(cmd(['demo']).status,0)
})
test('pinned source files and fixture checksums', () => {
  for (const line of readFileSync(new URL('./SHA256SUMS',import.meta.url),'utf8').trimEnd().split('\n')) {
    const [hash,file] = line.split('  ')
    assert.equal(createHash('sha256').update(readFileSync(new URL(file, import.meta.url))).digest('hex'),hash,file)
  }
})
