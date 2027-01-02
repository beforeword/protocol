/** Independent, read-only UTF-8 / zlib / JSONL audit. From the hf directory: node audit.mjs */
import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { readFileSync, readdirSync, existsSync } from 'node:fs'
import { inflateSync } from 'node:zlib'

const utf8 = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true })
const sha = bytes => createHash('sha256').update(bytes).digest('hex')
const json = path => JSON.parse(utf8.decode(readFileSync(path)))
const lock = json('runner/lock.json')
const panel = json('runner/panel.json')
const lockSha = sha(readFileSync('runner/lock.json'))
assert.equal(lock.version, '2.18')
for (const [file, digest] of Object.entries(lock.files)) {
  assert.match(file, /^[a-z0-9_]+\.(?:py|json)$/)
  assert.equal(sha(readFileSync('runner/' + file)), digest)
}
const known = new Set(), jobs = new Set(), found = new Map()
const partial = process.argv.includes('--partial')
for (const filename of readdirSync('receipts').filter(f => f.endsWith('.json'))) {
  const job = json('receipts/' + filename)
  assert.equal(filename, job.index + '-' + job.part + '.json')
  assert(!jobs.has(job.id))
  jobs.add(job.id)
  assert(lock.models.includes(job.index))
  assert.equal(job.lock, lockSha)
  assert.equal(job.input, lock.inputs)
  assert.equal(job.weights, panel[job.index].sha256)
  assert.equal(job.container, lock.container.digest)
  assert(job.scheduledBlocks.every(n => Number.isInteger(n) && n >= 0 && n < 30))
  assert.equal(new Set(job.scheduledBlocks).size, job.scheduledBlocks.length)
  assert.equal(job.receipts.length, job.batchStats.length)
  for (const [ix, [block, digest, n]] of job.receipts.entries()) {
    assert.match(block, /^[024]_p[012]_[0-9]$/)
    const [model, p, offset] = block.split('_')
    assert.equal(+model, job.index)
    const mode = +p[1], start = +offset * 1000
    assert(job.scheduledBlocks.includes(10 * (2-mode) + +offset))
    assert.equal(n, 1000)
    assert.equal(job.batchStats[ix].key, block)
    assert(!known.has(block), 'repeated evidence block')
    if (partial && !existsSync('evidence/' + block)) continue
    known.add(block)
    const bytes = readFileSync('evidence/' + block)
    assert.equal(sha(bytes), digest)
    const {buffer, engine} = inflateSync(bytes, { info: true, maxOutputLength: 2000000 })
    assert.equal(engine.bytesWritten, bytes.length)
    const lines = utf8.decode(buffer).split('\n')
    assert.equal(lines.pop(), '')
    assert.equal(lines.length, n)
    const order = found.get(job.index) ?? new Map()
    for (const line of lines) {
      const r = JSON.parse(line)
      assert.deepEqual(Object.keys(r).sort(), ['id','mode','status','text'])
      assert(Number.isInteger(r.id) && r.id >= start && r.id < start + n)
      assert.equal(r.mode, mode)
      assert(['ok','error','length','withheld','empty'].includes(r.status))
      if (r.status === 'ok') assert(typeof r.text === 'string' && r.text.length && [...r.text].length <= 192)
      else assert.equal(r.text, null)
      const pos = mode * 10000 + r.id
      assert(!order.has(pos))
      order.set(pos, line)
    }
    found.set(job.index, order)
  }
}
if (!partial) {
  assert.equal(known.size, 90)
  assert.deepEqual(new Set(readdirSync('evidence').filter(f=>!f.startsWith('.'))), known)
}
for (const index of lock.models) {
  const order = found.get(index) ?? new Map()
  if (!partial) assert.equal(order.size, 30000)
  const body = [...order].sort(([a],[b])=>a-b).map(([,line])=>line+'\n').join('')
  if (order.size === 30000 && existsSync(index+'.jsonl')) assert.equal(sha(body),sha(readFileSync(index+'.jsonl')))
  console.log(panel[index].id, order.size, sha(body))
}
