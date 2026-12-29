// Kirill Shebetov · beforeword · beforeword.xyz
import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { copyUtf8 } from './copy.mjs'

const cli = fileURLToPath(new URL('./cli.mjs', import.meta.url))
const raw = readFileSync(process.argv[2] ?? new URL('../items.json', import.meta.url))
assert.equal(createHash('sha256').update(raw).digest('hex'),
  'fd4d5b4cde5e0262e74e88cbcdab6399484e11836a8f533458c2d5161f9c4c3b')
const items = JSON.parse(raw)
const encode = text => Buffer.from(text, 'utf8')
const equal = (actual, expected) => assert.deepEqual(Buffer.from(actual), expected)

function run(args, bytes, expected) {
  const result = spawnSync(process.execPath, [cli, ...args], { input: bytes, timeout: 10000 })
  assert.ifError(result.error)
  assert.equal(result.status, expected == null ? 2 : 0)
  assert.equal(result.stderr.length === 0, expected != null)
  equal(result.stdout, expected ?? Buffer.alloc(0))
}

// Explicit coordinates on item.question, outside the source payload.
const spans = [
  ['Q21','en',53,65], ['Q21','ru',51,65],
  ['Q37','en',50,64], ['Q37','ru',40,57],
  ['Q40','en',6,13],  ['Q40','ru',10,17],
]
for (const [id, lang, from, to] of spans) {
  const matches = items.filter(item => item.id === id && item.lang === lang)
  assert.equal(matches.length, 1)
  const question = encode(matches[0].question)
  const target = encode(matches[0].target)
  equal(copyUtf8('copy', question, from, to), target)
  run(['copy','--range',String(from),String(to)], question, target)
}

const stress = '\uFEFF\0\r\n\t  «“Can you think?”» 🧑🏽‍💻 e\u0301 --range 4 5\n'
const input = encode(stress)
run(['copy'], input, input)
run(['copy','--range','0','1'], input, encode('\uFEFF'))
run(['copy','--range','1','4'], input, encode('\0\r\n'))
run(['copy','--range','0','0'], Buffer.alloc(0), Buffer.alloc(0))
run(['copy'], Buffer.alloc(0), Buffer.alloc(0))
const padded = Buffer.concat([Buffer.of(0xff), input, Buffer.of(0xfe)])
const snapshot = copyUtf8('copy', padded.subarray(1,-1))
padded.fill(0)
equal(snapshot, input)
assert.throws(() => copyUtf8('copy', stress), /EXPECTED_BYTES/)
assert.throws(() => copyUtf8('copy', new Uint16Array(3)), /EXPECTED_BYTES/)
for (const mode of [undefined, null, 'answer', 'COPY', 'copy ', {}, 0]) {
  assert.throws(() => copyUtf8(mode, input), /INVALID_OPERATION/)
}
for (const bounds of [[0], [-1,2], [2,1], [0,1,1,2], [0,2,1,3], [0,1,1],
  [0,1.5], ['0',1], [0,undefined], [false,1], [0,NaN], [0,Infinity],
  [0,2**53], [0,input.length], [input.length,input.length]]) {
  assert.throws(() => copyUtf8('copy', input, ...bounds), RangeError)
}
for (const opt of [[], ['answer'], ['copy','copy'], ['copy','--range'],
  ['copy','--range','0','2','--range','1','3'], ['copy','--range','0','1','--range','2','3'],
  ['copy','--range','2','1'], ['copy','--range','-1','2'], ['copy','--range','1','2.0'],
  ['copy','--range','0','1e2'], ['copy','--range','0','9007199254740992'],
  ['copy','--range','0','999'], ['copy','--range','00','1'], ['copy','--range','0','1\n']]) {
  run(opt, input, null)
}

const invalid = ['80','ff','c080','c1bf','c2','e08080','e282','eda080','edbfbf',
  'f0808080','f48fbf','f4908080','f5808080','e228a1','f0288cbc','feff']
for (const hex of invalid) {
  const malformed = Buffer.concat([encode('x'),Buffer.from(hex,'hex')])
  for (const range of [[], [0,0], [0,1]]) {
    assert.throws(() => copyUtf8('copy', malformed, ...range), /INVALID_UTF8/)
  }
}
run(['copy'], Buffer.of(0xed,0xa0,0x80), null)
run(['copy','--range','0','1'], Buffer.of(97,0xff), null)

// Reference output is built from the original scalar array independently of byte offsets.
let seed = 0x42574350
function next(cap) {
  seed = (Math.imul(1664525, seed) + 1013904223) >>> 0
  return seed % cap
}
const edges = [0,9,10,13,32,0x7f,0x80,0x7ff,0x800,0x301,0x200d,0xd7ff,0xe000,
  0xfeff,0xffff,0x10000,0x1f600,0x10ffff]
const rounds = 10000
for (let i = 0; i < rounds; i++) {
  const chars = Array.from({length:next(97)}, () => {
    let v = next(0x110000 - 0x800)
    if (v >= 0xd800) v += 0x800
    return String.fromCodePoint(next(5) ? v : edges[next(edges.length)])
  })
  const bytes = encode(chars.join(''))
  const a = next(chars.length+1), b = next(chars.length+1)
  const from = Math.min(a,b), to = Math.max(a,b)
  equal(copyUtf8('copy',bytes), bytes)
  equal(copyUtf8('copy',bytes,from,to), encode(chars.slice(from,to).join('')))
  assert.throws(() => copyUtf8('copy',bytes,from,chars.length+1), RangeError)
}
console.log('PASS · 6 archived targets via API and CLI · 10,000 seeded cases · 16 malformed UTF-8 sequences · CLI and boundary checks')

// An optional second path points to the Beforeword Core fixture file.
if (process.argv[3]) {
  const vectors = JSON.parse(readFileSync(process.argv[3]))
  assert.equal(vectors.protocol, 'beforeword/1.0')
  let valid = 0, rejected = 0, intervals = 0
  for (const {hex, expected, error} of vectors.records) {
    const bytes = Buffer.from(hex, 'hex')
    if (error) {
      assert.throws(() => copyUtf8('copy', bytes), /INVALID_UTF8/)
      rejected++
      continue
    }
    valid++
    const offsets = [0, ...expected.record.cells.map(cell => cell.byteEnd)]
    for (let a=0; a<offsets.length; a++) {
      for (let b=a; b<offsets.length; b++) {
        equal(copyUtf8('copy',bytes,a,b),bytes.subarray(offsets[a],offsets[b]))
        intervals++
      }
    }
  }
  assert.equal(valid,31)
  assert.equal(rejected,34)
  console.log('PASS · Core fixtures ·',valid,'valid ·',rejected,'invalid ·',intervals,'intervals')
}
