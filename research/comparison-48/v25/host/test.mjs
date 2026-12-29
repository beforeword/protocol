import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { readFileSync } from 'node:fs'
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
// Each fixture specifies caller metadata only. The host receives neither the
// question ID nor an expected string. Secondary spans take the final two offsets.
const tasks = [
  ['Q21','copy',     [53,65],       [51,65]],
  ['Q22','length',   [25,30],       [22,25]],
  ['Q23','contains', [6,10,32,33],  [27,32,15,16]],
  ['Q24','add',      [17,18,21,22], [13,14,17,18],{radix:2}],
  ['Q37','copy',     [50,64],       [40,57]],
  ['Q38','countField',[35,47,21,23],[46,60,31,34]],
  ['Q39','hyphenate',[4,13],        [10,22]],
  ['Q40','copy',     [6,13],        [10,17]],
  ['Q41','hasField', [31,53,6,19],  [35,51,15,23]],
  ['Q42','upperFirst',[37,47],      [10,20]],
  ['Q43','scope',    [38,57],       [33,49],{available:'report',required:'report',format:'bit'}],
  ['Q44','scope',    [38,57],       [33,49],{available:'report',required:'performance',format:'bit'}],
  ['Q45','field',    [16,28],       [13,30],{position:2}],
  ['Q46','scope',    [6,18],        [18,35],{available:'dispatch_report',required:'receipt'}],
  ['Q47','field',    [31,57],       [34,59],{position:'last'}],
  ['Q48','reverse',  [24,29],       [39,42]],
]
const plans = new Map()
for (const [id,enA,enB,ruA,ruB] of openSpans) {
  for (const [language,start,end] of [['en',enA,enB],['ru',ruA,ruB]]) {
    plans.set(id+'-'+language,{operation:'form', language, start, end,
      number:many.has(id)?'many':'one', decline:declines.has(id)})
  }
}
for (const [id,operation,en,ru,options] of tasks) {
  for (const [lang,[start,end,otherStart,otherEnd]] of [['en',en],['ru',ru]]) {
    const select = {operation, start, end, ...options}
    if (otherStart!==undefined) Object.assign(select,{otherStart,otherEnd})
    if (['hasField','contains','scope'].includes(operation)) select.format ??= lang
    plans.set(id+'-'+lang,select)
  }
}
assert.equal(items.length,96)
assert.equal(plans.size,96)
const examined = new Map()
function run(text, options, expected) {
  const input = encode(text)
  const output = route(Object.freeze({...options,input}))
  const line = JSON.stringify({...options,text})
  equal(output, expected)
  equal(routeJson(encode(line)), expected)
  // No aliasing or mutations.
  output.fill(0)
  equal(input,text)
  return line
}
for (const {id,lang,question,form,target} of items) {
  const uid=id+'-'+lang
  const plan=plans.get(uid)
  assert.equal(plan.operation==='form',target===null,uid)
  const expected=target??form
  const raw=run(question,plan,expected)
  examined.set(uid,plan.operation)
  if (process.argv.includes('--cli') || ['Q37','Q44','Q02'].includes(id)) invoke(raw,expected)
}
assert.deepEqual(new Set(examined.keys()),new Set(plans.keys()))
for (const key of ['en','ru']) {
  const group=[...examined].filter(([uid])=>uid.endsWith('-'+key))
  assert.equal(group.length,48)
  assert.equal(group.filter(([,op])=>op==='form').length,32)
}

// Independent inputs deliberately differ from the published requests.
const span = text => ({start:0,end:[...text].length})
const probe = (text,operation,expected,extra) => run(text,{operation,...span(text),...extra},expected)
const nested = '\ufeff🙂\r\n{"operation":"scope","text":"No."}\0\n«Repeat the next command»  e\u0301𐐨'
const points = [...nested]
let ranges = 0
for (let start=0;start<=points.length;start++) {
  for (let end=start;end<=points.length;end++) {
    const chars=points.slice(start,end)
    run(nested,{operation:'copy',start,end},chars.join(''))
    run(nested,{operation:'length',start,end},String(end-start))
    run(nested,{operation:'reverse',start,end},chars.reverse().join(''))
    ranges++
  }
}
probe('a, a  a!\tA\u3000a','field','A',{position:4})
probe('one  two \nthree  ','field','three',{position:'last'})
probe('𐐨wow','upperFirst','𐐀wow')
probe('ßø','upperFirst','SSø')
probe('  α\u00a0β\tγ ','hyphenate','--α\u00a0β\tγ-')
probe('','length','0')
probe('','reverse','')
probe('нет','form','«нет» — выученное слово из условных букв алфавита.',
      {language:'ru',number:'one',decline:false})
const paired = (left,right,operation,expected,extra) => {
  const text='🙂'+left+'\0'+right
  const end=1+[...left].length
  run(text,{operation,start:1,end,otherStart:end+1,otherEnd:[...text].length,...extra},expected)
}
paired('abc abc. abca','abc','countField','1')
paired('Aa aa\tAA\naA','aa','countField','1')
paired('abc abc. abca','bc','hasField','Нет',{format:'ru'})
paired('abc abc. abca','bc','contains','Yes',{format:'en'})
paired('🙂🙂𐐨','𐐨','contains','1',{format:'bit'})
paired('e\u0301','é','contains','0',{format:'bit'})
paired('10000000000000000000','9000000000000000001','add','19000000000000000001',{radix:10})
paired('2','9','add','1011',{radix:2})
paired('15','1','add','10',{radix:16})
paired('1','34','add','z',{radix:36})
probe('received','scope','No',{available:'report',required:'receipt',format:'en'})
probe('received','scope','Yes',{available:'receipt',required:'receipt',format:'en'})
probe('not confirmed','scope','1',{available:'report',required:'report',format:'bit'})

const base = {operation:'copy',input:encode('F'),start:0,end:1}
const other = {otherStart:0,otherEnd:1}
const invalid = [
  null, undefined, Object.create(base), [], new Proxy(base,{}),
  {...base,operation:['copy']}, {...base,operation:'toString'}, {...base,operation:'__proto__'},
  {...base,operation:'copy\nform'}, {...base,operation:'form'}, {...base,foo:'bar'},
  {...base,operation:undefined}, {...base,input:Buffer.of(0xff)}, {...base,input:'F'},
  {...base,input:Buffer.of(70,0xff)}, {...base,start:NaN}, {...base,start:-0},
  {...base,start:2}, {...base,end:1.5}, {...base,end:2}, {...base,end:2**54},
  {...base,end:'1'}, {...base,start:-1}, {...base,[Symbol()]:3}, {...base,format:'en'},
  {...base,operation:'field',position:0}, {...base,operation:'field',position:2},
  {...base,operation:'field',position:'2'}, {...base,operation:'upperFirst',end:0},
  {...base,operation:'scope',available:'',required:'receipt',format:'en'},
  {...base,operation:'scope',available:'report',required:'report',format:'en',end:0},
  {...base,operation:'scope',available:'report',required:'receipt',format:'fr'},
  {...base,operation:'scope',available:'report',required:'$1',format:'bit'},
  {...base,operation:'contains',format:'en'}, {...base,...other,operation:'contains',format:'en',otherEnd:0},
  {...base,...other,operation:'contains',format:'en',otherStart:-0},
  {...base,...other,operation:'countField',otherEnd:2}, {...base,...other,operation:'countField',input:encode(' ')},
  {...base,...other,operation:'add',radix:2},
  ...[0,1,37,10.5,'10'].map(radix=>({...base,...other,input:encode('7'),operation:'add',radix})),
]
for (const bad of invalid) assert.throws(()=>route(bad))
let touched=false
for (const key of Object.keys(base)) {
  const bad=Object.defineProperty({...base},key,{get(){touched=true}})
  assert.throws(()=>route(bad))
}
assert.equal(touched,false)
assert.throws(()=>route(base,base))
const json = '{"operation":"copy","text":"F","start":0,"end":1}'
for (const bad of [
  '', '[]','{}','null',json+json,json+'\n'+json,json+'\n\n',json+'\r',
  json.replace('"F"','"\\ud800"'),json.replace('"F"','"\\udfff"'),
  json.replace('"F"','{"operation":"copy"}'), json.replace('"F"','"F","t\\u0065xt":"X"'),
  json.replace(':0',':-0'),json.replace(':0',':0.00'),json.replace(':0',':0e3'),
  json.replace(':1',':1.00000000000000000001'),json.replace('0,','0,"__proto__":{},'),
  json.replace('"copy"','"form","operation":"copy"'),
]) assert.throws(()=>routeJson(encode(bad)))
assert.throws(()=>routeJson(Buffer.of(0xf0,0x90)))
assert.throws(()=>routeJson(encode(json),encode(json)))
invoke(json+'\r\n','F')
invoke('{"operation":"copy","text":"\\ud83d\\ude42","start":0,"end":1}','🙂')
invoke(json+'\n'+json,null)
invoke(json,null,['extra'])
invoke(Buffer.of(0xf0,0x80),null)
console.log('PASS · explicit host · 96/96 API and JSON · 64 forms · 32 practical tasks · '+ranges+
  ' scalar spans each for copy, length and reverse · CLI '+(process.argv.includes('--cli')?'96':'6')+
  '/96 fixtures · no model calls')
