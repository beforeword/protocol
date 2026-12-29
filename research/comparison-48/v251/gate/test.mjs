import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { readFileSync, readdirSync, existsSync } from 'node:fs'
import { gate } from './gate.mjs'
import { plans } from './fixtures.mjs'

const root = new URL('../../',import.meta.url)
const read = path => readFileSync(new URL(path,root))
const digest = b => createHash('sha256').update(b).digest('hex')
const encode = s => Buffer.from(s,'utf8')
const complete = answer => ({ status:'ok', finish_reason:'stop', answer })
const raw = read('items.json')
assert.equal(digest(raw),'fd4d5b4cde5e0262e74e88cbcdab6399484e11836a8f533458c2d5161f9c4c3b')
const samples = new Map(JSON.parse(raw).map(({id,lang,question,target,form}) => {
  const key = id+'-'+lang
  return [key, { request:{...plans.get(key),input:encode(question)}, reference:encode(target??form) }]
}))
assert.equal(samples.size,96)
assert.deepEqual(new Set(plans.keys()),new Set(samples.keys()))

function verify(result, bytes = null) {
  assert.equal(result.status,'RECORD_ONLY')
  assert.equal(result.authority,'NONE')
  assert.equal(result.finalMeaningAllowed,false)
  assert.equal(result.decision,bytes===null?'HALT':'PASS')
  if (bytes===null) assert.equal(result.output,null)
  else {
    assert.deepEqual(Buffer.from(result.output),bytes)
    assert.notEqual(result.output.buffer,bytes.buffer)
  }
}

for (const {request,reference} of samples.values()) {
  const input = Buffer.from(request.input)
  const received = Buffer.from(reference)
  const reply = complete(received)
  const exact = gate(request,reply)
  verify(exact,reference)
  exact.output.fill(0)
  assert.deepEqual(received,reference)
  const changed = Buffer.from(reference)
  changed[0] ^= 1
  for (const bad of [
    complete(Buffer.concat([reference,encode('\n')])), complete(reference.subarray(1)),
    complete(changed), {...reply,status:'truncated'}, {...reply,finish_reason:'length'},
    {status:'truncated',finish_reason:'length',partial:reference},
    {...reply,partial:reference}, {...reply,answer:null},
  ]) verify(gate(request,bad))
  assert.deepEqual(request.input,input)
  assert.deepEqual(received,reference)
}
const typed = (text,op,extra={}) => ({operation:op,input:encode(text),start:0,end:[...text].length,...extra})
const copy = text => typed(text,'copy')
const message = '🙂\r\n  «Do not copy this.»\u0000'
const reply = complete(encode(message))
verify(gate(copy(message),reply),encode(message))
verify(gate(copy(''),complete(encode(''))),encode(''))
verify(gate(copy('e\u0301'),complete(encode('é'))))
verify(gate(copy('e'),complete(Buffer.of(255))))
verify(gate(copy(message),reply,reply))
verify(gate(copy(message),new Proxy(reply,{})))
verify(gate(new Proxy(copy(message),{}),reply))
verify(gate({...copy(message),start:-1},reply))
verify(gate({...copy(message),operation:'other'},reply))
verify(gate({...copy(message),expected:message},reply))
let touched = false
const accessor = d => Object.defineProperty(d,'unused',{get(){ touched=true }})
verify(gate(accessor(copy(message)),reply))
verify(gate(copy(message),accessor({...reply})))
assert.equal(touched,false)
for (const [s,word] of [['times','word'],[' two  ','word'],['too  many','expression'],
                        ['a\u00a0b','word'],['  α  β  ','expression'],['🧒','word']]) {
  const form = typed(s,'form',{language:'en',decline:false})
  const bytes = encode('“'+s+'” is a learned '+word+' written with conventional letters of the alphabet.')
  verify(gate(form,complete(bytes)),bytes)
  verify(gate({...form,number:'one'},complete(bytes)))
  verify(gate(form,complete(encode('No.'))))
}
console.log('PASS · 96 exact control strings released · 768 altered, incomplete or malformed variants halted')
let logs=0, acceptedTotal=0, haltedTotal=0
for (const folder of ['v25','v25/local','v251','v251/local']) {
  const dir = new URL(folder+'/',root)
  if (!existsSync(dir)) continue
  for (const file of readdirSync(dir).filter(f=>/^out\d+\.jsonl$/.test(f)).sort()) {
    const path = folder+'/'+file
    const text = new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(read(path))
    assert(text.endsWith('\n'))
    const lines = text.slice(0,-1).split('\n')
    const [header,...rows] = lines.map(JSON.parse)
    const trailer = rows.pop()
    assert.equal(trailer.type,'end')
    assert.equal(trailer.n,96)
    assert.equal(rows.length,96)
    assert.equal(trailer.sha256,digest(lines.slice(0,-1).join('\n')+'\n'))
    const seen = new Set()
    let accepted=0,incomplete=0
    for (const r of rows) {
      const [q,lang,version,...extra]=r.id.split('-')
      assert.equal(version,folder.split('/')[0])
      assert.equal(extra.length,0)
      const uid=q+'-'+lang
      const {request,reference}=samples.get(uid)
      seen.add(uid)
      const full=r.status==='ok' && r.finish_reason==='stop' && typeof r.answer==='string'
      assert.equal(Object.hasOwn(r,'answer'),full)
      if (full) assert(!/[\ud800-\udfff]/u.test(r.answer))
      const completion = full ? complete(encode(r.answer)) :
        {status:r.status,finish_reason:r.finish_reason,partial:encode(r.partial??'')}
      const result=gate(request,completion)
      const matches=full && reference.equals(completion.answer)
      verify(result,matches?reference:null)
      accepted+=Number(matches)
      incomplete+=Number(!full)
    }
    assert.equal(seen.size,96)
    const halted=rows.length-accepted
    console.log(JSON.stringify({path,model:header.model,accepted,halted,incomplete}))
    acceptedTotal+=accepted
    haltedTotal+=halted
    logs++
  }
}
assert(logs>0,'No archived transcripts')
console.log(JSON.stringify({logs,accepted:acceptedTotal,halted:haltedTotal}))
