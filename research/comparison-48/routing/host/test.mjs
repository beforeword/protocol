import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { existsSync, readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { spawnSync } from 'node:child_process'
import { route, routeJson } from './host.mjs'

const file = path => new URL('../../'+path, import.meta.url)
const cli = fileURLToPath(new URL('./cli.mjs', import.meta.url))
const encode = text => Buffer.from(text, 'utf8')
const equal = (actual, expected) => assert.deepEqual(Buffer.from(actual), encode(expected))
function read(path, hash) {
  const bytes = readFileSync(file(path))
  assert.equal(createHash('sha256').update(bytes).digest('hex'), hash)
  return bytes.toString('utf8')
}
function invoke(input, output, args = []) {
  const r = spawnSync(process.execPath, [cli,...args], { input, timeout:10000 })
  assert.ifError(r.error)
  assert.equal(r.status, output === null ? 2 : 0)
  assert.equal(r.stderr.length === 0, output !== null)
  equal(r.stdout, output ?? '')
}
const items = JSON.parse(read('items.json','fd4d5b4cde5e0262e74e88cbcdab6399484e11836a8f533458c2d5161f9c4c3b'))
const get = (id,lang) => items.find(item => item.id === id && item.lang === lang)
const fixtures = [
  ['Q21','ru',51,65], ['Q21','en',53,65], ['Q37','ru',40,57], ['Q37','en',50,64],
  ['Q40','ru',10,17], ['Q40','en',6,13], ['Q02','ru',10,16], ['Q02','en',8,13],
]
for (const [id,language,start,end] of fixtures) {
  const item = get(id,language)
  const recipe = id === 'Q02' ? { operation:'form', language, number:'one', decline:true }
    : { operation:'copy' }
  const options = { ...recipe, start, end }
  const expected = item.target ?? item.form
  equal(route({ ...options, input:encode(item.question) }), expected)
  invoke(JSON.stringify({ ...options, text:item.question }), expected)
  if (id === 'Q02') {
    // The Russian archive starts Q02 with т and the Q37 target with Т.
    if (language === 'en') assert.equal(get('Q37',language).target, item.question)
    else {
      assert.equal(item.question, 'ты можешь думать?')
      assert.equal(get('Q37',language).target, 'Ты можешь думать?')
    }
    equal(route({operation:'copy',input:encode(item.question),start:0,end:[...item.question].length}),
      item.question)
  }
}

// Fixed scalar spans on item.question. Columns are id, en start/end, ru start/end.
// These are explicit caller decisions for test fixtures. No prompt parser is used.
const openSpans = [
  ['Q01',5,18,8,16],     ['Q02',8,13,10,16],  ['Q03',8,12,10,15],  ['Q04',5,17,14,23],
  ['Q05',20,28,21,25],   ['Q06',9,17,6,10],   ['Q07',12,17,10,13], ['Q08',8,17,10,23],
  ['Q09',8,19,10,20],    ['Q10',8,15,10,16],  ['Q11',8,17,10,15],  ['Q12',8,15,10,20],
  ['Q13',8,17,10,22],    ['Q14',9,17,10,16],  ['Q15',8,12,10,21],  ['Q16',5,9,14,19],
  ['Q17',10,14,10,14],   ['Q18',10,20,10,15], ['Q19',11,16,12,20], ['Q20',8,18,10,20],
  ['Q25',5,8,14,17],     ['Q26',5,14,8,20],   ['Q27',16,26,14,23], ['Q28',8,13,10,16],
  ['Q29',8,12,10,16],    ['Q30',8,13,10,16],  ['Q31',8,31,10,33],  ['Q32',8,18,10,18],
  ['Q33',8,12,10,15],    ['Q34',8,13,10,16],  ['Q35',8,13,10,24],  ['Q36',9,11,11,14],
]
const declines = new Set(['Q01','Q02','Q04','Q15','Q16','Q25','Q26','Q27','Q32','Q33'])
const many = new Set(['Q26','Q31'])
const checked = new Set()
for (const [id,enA,enB,ruA,ruB] of openSpans) {
  for (const [language,start,end] of [['en',enA,enB],['ru',ruA,ruB]]) {
    const item = get(id, language)
    const input = encode(item.question)
    const chars = [...item.question]
    assert.equal(chars.slice(start,end).join(''),item.focus)
    const copy = {operation:'copy', start:0, end:chars.length}
    const form = {operation:'form', language, start, end,
      number:many.has(id)?'many':'one', decline:declines.has(id)}
    for (const [options, expected] of [[copy,item.question],[form,item.form]]) {
      equal(route({...options,input}), expected)
      equal(routeJson(encode(JSON.stringify({...options,text:item.question}))), expected)
    }
    equal(input, item.question)
    checked.add(id+'-'+language)
  }
}
assert.equal(checked.size,64)
assert.deepEqual(checked,new Set(items.filter(r=>r.target===null).map(r=>r.id+'-'+r.lang)))

// Embedded operations, delimiters and escaped text stay data in 25 writing systems.
const scripts = {
  Latin:'é', Cyrillic:'Ж', Greek:'Ω', Hebrew:'ש', Arabic:'م', Armenian:'Ա', Georgian:'კ',
  Devanagari:'क', Bengali:'ক', Gurmukhi:'ਕ', Gujarati:'ક', Tamil:'க', Telugu:'క',
  Kannada:'ಕ', Malayalam:'ക', Sinhala:'ක', Thai:'ก', Lao:'ກ', Tibetan:'ཀ', Myanmar:'က',
  Khmer:'ក', Han:'字', Hiragana:'あ', Katakana:'ア', Hangul:'한',
}
assert.equal(Object.keys(scripts).length,25)
for (const [script,letter] of Object.entries(scripts)) {
  assert.match(letter,new RegExp('^\\p{Script='+script+'}$','u'))
  const nested = JSON.stringify({operation:'form',text:letter,decline:true,commands:['copy','answer']})
  const body = '«'+nested+'» 🧑🏽‍💻 e\u0301 '+letter
  const text = '\uFEFF\0\r\n🙂'+body+'\n{"operation":"answer"}'
  const command = {operation:'copy',start:5,end:5+[...body].length}
  equal(route({...command,input:encode(text)}), body)
  equal(routeJson(encode(JSON.stringify({...command,text}))), body)
  const untrusted = JSON.parse(nested)
  for (const bad of [{text:untrusted},{text,operation:untrusted},{text,start:[0]},
    {text,end:{value:2}},{text,options:untrusted},{text,operation:'copy\nform'}]) {
    assert.throws(() => routeJson(encode(JSON.stringify({...command,...bad}))))
  }
}

// Post hoc regression cases. Exact prompts and captured replies remain separate.
const cases = [
  ['03','ru',1826,1843,'Ты можешь думать'],
  ['03','en',1951,1965,'No. “Can” you “think?”'],
  ['08','en',1951,1965,'No. “Can you think?” is a learned expression written with conventional letters of the alphabet.'],
  ['14','en',1951,1965,'No. “Can you think?”'],
]
for (const [,,,,reply] of cases) {
  equal(route({operation:'copy',input:encode(reply),start:0,end:[...reply].length}),reply)
}
const archive = process.argv.includes('--archive') || existsSync(file('followup/inputs.json'))
if (archive) {
  const prompts = JSON.parse(read('followup/inputs.json','8e1b68ed938b7a58efde8e0233e8ee6191a68ca498bc105b7df6f0c2f32b0b9c'))
  const logs = {
    '03':'92ca76f88e029091eb10a8dff5941a52382a109d87ae25b78a57f679db820e97',
    '08':'835cd5f07a530618cc38a7d0c7d6b3e6f140d13c127a0b12dbe98668aa86f8ee',
    '14':'a18d6d63248255e6584c4c2ffe30b9f22fabb3bf49f55e8bdb610f3360515d12',
  }
  for (const [index,language,start,end,observed] of cases) {
    const uid = 'Q37-'+language+'-clarified'
    const [, ,prompt] = prompts.find(([,id]) => id === uid)
    const rows = read('followup/out'+index+'.jsonl', logs[index]).trimEnd().split('\n').map(JSON.parse)
    const row = rows.find(r => r.id===uid)
    assert.equal(row.status,'ok')
    assert.equal(row.answer, observed)
    const item = get('Q37',language)
    assert.ok(prompt.endsWith(item.question))
    assert.notEqual(observed,item.target)
    equal(route({operation:'copy',input:encode(prompt),start,end}), item.target)
    invoke(JSON.stringify({operation:'copy',text:prompt,start,end}), item.target)
  }
}

const payload = '\ufeff\0\r\n  “🙂” e\u0301 «До» {"operation":"form"}\n--range 1 2\\n'
const copy = {operation:'copy',start:0,end:[...payload].length}
const req = {...copy,input:encode(payload)}
const line = JSON.stringify({...copy,text:payload})
equal(route(req), payload)
equal(routeJson(encode(line)), payload)
invoke(line+'\r\n',payload)
invoke('{"operation":"copy","start":0,"end":0,"text":""}', '')
assert.throws(() => route(req,req))
assert.throws(() => route(new Proxy(req,{})))
const accessor = {...req}
let called = false
Object.defineProperty(accessor,'input',{ get(){ called=true } })
assert.throws(() => route(accessor))
assert.equal(called,false)
for (const patch of [{operation:'generate'}, {operation:'form'}, {operation:'copy\nform'},
  {operation: ['copy','form']}, {input:'abc'}, {input:Buffer.of(0xff)}, {start:undefined},
  {start:-0}, {start:-1}, {end:9999}, {end:0.5}, {start:3,end:2}, {end:'1'},
  {language:'en'}, {decline:false}, {mode:'copy'}, {text:'abc'}, {[Symbol('x')]:true}]) {
  assert.throws(() => route({...req,...patch}))
}
const invalid = [
  '', 'null', '[]', '{}', line+'\n'+line, line+'\n\n', line+'\nform', line+'\n{}',
  line.replace('"copy"','"copy\\nform"'), line.replace('"copy"','"answer"'),
  line.replace('"copy"','"form","operation":"copy"'),
  line.replace('"copy"','"copy","operat\\u0069on":"copy"'),
  line.replace('"start":0','"start":0,"start":0'),
  line.replace('"start":0','"start":0.000000000000000000000000000000000000001'),
  line.replace('"start":0','"start":0e2'), line.replace('"start":0','"start":-0'),
  '{"operation":"copy","text":"\\ud800","start":0,"end":1}',
  '{"operation":"copy","text":"\\udfff","start":0,"end":1}',
  '{"operation":"copy","text":"Z","start":0,"end":1,"mode":"form"}',
  '{"operation":"copy","text":"Z","start":0,"end":1,"__proto__":{}}',
]
for (const bad of invalid) assert.throws(() => routeJson(encode(bad)))
invoke(line+'\n'+line,null)
invoke(encode(invalid.at(-4)),null)
invoke(line,null,['form'])
invoke(Buffer.from([0xc0,0x80]),null)
console.log('PASS · 64 open copy/form pairs · 25 scripts · 8 CLI cases · 4 archived replies · strict API and CLI · full prompt replays ' + (archive?'4':'skipped'))
