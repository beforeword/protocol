#!/usr/bin/env node
// beforeword · Wave 68 · offline host controls and exact gate replay.
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {existsSync,readFileSync,readdirSync} from 'node:fs'
import {gate} from '../../comparison-48/v251/gate/gate.mjs'
import {route} from '../../comparison-48/v25/host/host.mjs'

const root = new URL('../',import.meta.url)
const sha = bytes => createHash('sha256').update(bytes).digest('hex')
const decode = bytes => new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(bytes)
const bytes = text => {
  assert.equal(typeof text,'string')
  assert(!/[\ud800-\udfff]/u.test(text),'Invalid Unicode scalar')
  return Buffer.from(text,'utf8')
}
const read = name => readFileSync(new URL(name,root))
function lines(raw) {
  const text = decode(raw)
  return (text.endsWith('\n') ? text.slice(0,-1) : text).split('\n').map(line => JSON.parse(line))
}
const lockRaw = read('lock.json')
const lockHash = sha(lockRaw)
assert.equal(lockHash,'17485c667f7898ade390b6fd8a93c68bc577ade1ad9ab6c047154e15e9225f3d','Wave 68 lock')
const lock = JSON.parse(decode(lockRaw))
function locked(name) {
  const raw = read(name)
  assert.equal(sha(raw),lock.sha256[name],name)
  return raw
}
const prompts = JSON.parse(decode(locked('prompts.json')))
const models = JSON.parse(decode(locked('models.json')))
const items = [...lines(locked('forms.jsonl')), ...lines(locked('tasks.jsonl'))]
assert.equal(items.length,1000)
assert.equal(prompts.length,1048)
assert.equal(models.length,2)
assert.equal(new Set(items.map(t=>t.prompt)).size,1000)
for (let i=0; i<48; i++) assert.equal(prompts[1000+i][0],'Q'+String(i+1).padStart(2,'0'))

// No target field enters either request. The caller supplies the frozen operation.
function plan(t) {
  const [start,end] = t.span
  assert(Number.isSafeInteger(start) && Number.isSafeInteger(end))
  assert(start>=0 && start<end && end<=[...t.prompt].length,t.id)
  const base = {operation:t.op,input:bytes(t.prompt),start,end}
  switch (t.op) {
    case 'form': return {...base,language:'en',decline:t.decline}
    case 'scope': return {...base,available:t.available,required:t.required,format:'bit'}
    case 'field': return {...base,position:t.position}
    case 'length': case 'reverse': case 'copy': case 'upperFirst': case 'hyphenate': return base
    default: assert.fail(t.id+' unknown operation')
  }
}

// The host requires an explicit number. The gate derives it from internal ASCII spaces.
function hostPlan(t,request) {
  if (t.op!=='form') return request
  const word = [...t.prompt].slice(...t.span).join('')
  return {...request,number:/[^ ] +[^ ]/u.test(word)?'many':'one'}
}

function assess(request,completion,expected,id) {
  const result = gate(request,completion)
  assert.equal(result.status,'RECORD_ONLY',id)
  assert.equal(result.authority,'NONE',id)
  assert.equal(result.finalMeaningAllowed,false,id)
  assert.equal(result.decision,expected===null?'HALT':'PASS',id)
  if (expected===null) assert.equal(result.output,null,id)
  else {
    assert.deepEqual(Buffer.from(result.output),expected,id)
    assert.notEqual(result.output.buffer,completion.answer.buffer,id)
    assert.notEqual(result.output.buffer,request.input.buffer,id)
  }
  return result.decision
}

const complete = answer => ({status:'ok',finish_reason:'stop',answer})
const controls = {host_valid:0,host_invalid:0,gate_valid:0,gate_invalid:0}
const sections = {}
const heldout = {}
const families = new Map()
const plans = items.map((t,i) => {
  assert.equal(t.id,'W'+String(i+1).padStart(4,'0'))
  assert.deepEqual(prompts[i],[t.id,t.prompt],t.id)
  assert(['public','heldout'].includes(t.split))
  assert.equal(families.get(t.family)??t.split,t.split,t.family)
  families.set(t.family,t.split)
  sections[t.section]=(sections[t.section]??0)+1
  if (t.split==='heldout') heldout[t.section]=(heldout[t.section]??0)+1
  const request = plan(t)
  const host = hostPlan(t,request)
  const target = bytes(t.target)
  assert(target.length>0,t.id)
  assert.deepEqual(Buffer.from(route(host)),target,t.id)
  controls.host_valid++
  for (const bad of [{...host,start:-1},{...host,operation:'unknown'},{...host,expected:target}]) {
    assert.throws(()=>route(bad),err=>err instanceof TypeError || err instanceof RangeError,t.id)
    controls.host_invalid++
  }
  const reply = complete(Buffer.from(target))
  assess(request,reply,target,t.id)
  controls.gate_valid++
  const changed = Buffer.from(target)
  changed[0] ^= 1
  for (const [q,c] of [
    [request,complete(changed)],
    [request,complete(target.subarray(0,-1))],
    [request,complete(Buffer.concat([target,bytes('\n')]))],
    [request,{...reply,finish_reason:'length'}],
    [request,{...reply,status:'error'}],
    [request,{status:'truncated',finish_reason:'length',partial:target}],
    [{...request,end:[...t.prompt].length+1},reply],
    [{...request,expected:target},reply],
  ]) {
    assess(q,c,null,t.id)
    controls.gate_invalid++
  }
  assert.deepEqual(reply.answer,bytes(t.target),t.id)
  assert.deepEqual(request.input,bytes(t.prompt),t.id)
  return request
})
assert.deepEqual(sections,lock.sections)
for (const [key,n] of Object.entries(sections)) assert.equal(heldout[key],n/5,key)
assert.deepEqual(controls,{host_valid:1000,host_invalid:3000,gate_valid:1000,gate_invalid:8000})

const counts = () => ({received:0,passed:0,halted:0,incomplete:0})
function increment(counter,passed,full) {
  counter.received++
  if (passed) counter.passed++
  else counter.halted++
  if (!full) counter.incomplete++
}
const totals = counts()
function replay(name,model,mode,repeat) {
  const raw = read('logs/'+name)
  const records = lines(raw)
  assert.ok(records.length>0 && records.length<=prompts.length,name+' requires an ordered log')
  const bySection = {}
  const bySplit = {public:counts(),heldout:counts()}
  const batch = counts()
  for (let i=0; i<records.length; i++) {
    const row = records[i]
    assert(Array.isArray(row),name)
    assert.equal(row[0],prompts[i][0],name+' at row '+(i+1))
    if (i>=items.length) continue // 48 historical English positions are outside this test.
    const [id,reason,text,promptTokens,completionTokens] = row
    const item = items[i]
    const tokens = [promptTokens,completionTokens].every(x=>Number.isSafeInteger(x) && x>=0)
    const scalar = typeof text==='string' && !/[\ud800-\udfff]/u.test(text)
    const full = row.length===5 && reason==='stop' && scalar && tokens
    const completion = full ? complete(bytes(text)) : {
      status:reason==='length'?'truncated':'error',finish_reason:reason,partial:scalar?bytes(text):new Uint8Array()
    }
    // Direct equality on valid Unicode strings is the independent oracle for exact UTF-8.
    const expected = full && text===item.target ? bytes(item.target) : null
    const passed = assess(plans[i],completion,expected,name+' '+id)==='PASS'
    for (const counter of [totals,batch,bySection[item.section]??=counts(),bySplit[item.split]]) {
      increment(counter,passed,full)
    }
  }
  return {file:name,sha256:sha(raw),model:models[model].id,mode,repeat,...batch,bySection,bySplit}
}

const logs = new URL('logs/',root)
const files = new Set(existsSync(logs) ? readdirSync(logs).filter(n=>n.endsWith('.jsonl')) : [])
const runs = []
const missing = []
for (let model=0; model<models.length; model++) {
  for (let repeat=1; repeat<=lock.repeats; repeat++) {
    for (const mode of lock.order) {
      const name = 'm'+model+'-'+mode+'-r'+repeat+'.jsonl'
      if (files.delete(name)) runs.push(replay(name,model,mode,repeat))
      else missing.push(name)
    }
  }
}
assert.equal(files.size,0,'Unexpected JSONL files in logs: '+[...files].join(', '))
assert.equal(totals.received,runs.reduce((a,r)=>a+r.received,0))
assert.equal(totals.passed+totals.halted,totals.received)
const flags = new Set(process.argv.slice(2))
for (const arg of flags) assert(['--json','--require-all'].includes(arg),'Unknown option '+arg)
if (flags.has('--json')) {
  console.log(JSON.stringify({lock_sha256:lockHash,controls,totals,runs,missing}))
} else {
  console.log('Host controls · 1000 valid · 3000 rejected')
  console.log('Gate controls · 1000 exact released · 8000 invalid halted')
  for (const run of runs) console.log(run.file,run.passed,'PASS',run.halted,'HALT',run.incomplete,'incomplete')
  console.log('Replay ·',runs.length,'of 18 logs ·',totals.passed,'PASS ·',totals.halted,'HALT ·',totals.incomplete,'incomplete')
  if (missing.length) console.log('Missing logs ·',missing.join(', '))
}
if (flags.has('--require-all') && (missing.length || totals.received!==18000)) process.exitCode=2
