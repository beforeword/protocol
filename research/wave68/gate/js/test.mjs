import assert from 'node:assert/strict'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { linkSync, mkdtempSync, symlinkSync, writeFileSync, renameSync, rmSync } from 'node:fs'
import { createHash } from 'node:crypto'
import { bindFile, bindReply } from 'beforeword-action-gate'

const dir = mkdtempSync(join(tmpdir(),'beforeword-'))
const file = join(dir,'source'), other = join(dir,'other'), link = join(dir,'link')
const bytes = Buffer.from([0,255,10,13,0,97])
const hash = b => createHash('sha256').update(b).digest('hex')
const digest = hash(bytes), op = 'INSPECT_SNAPSHOT'
const calls = [], inspect = b => calls.push(Buffer.from(b))
const make = () => bindFile(op,file,digest,inspect)
let blocked = 0
function verify(result,decision='HALT',invoked=false) {
  assert.deepEqual(result,{status:'RECORD_ONLY',authority:'NONE',finalMeaningAllowed:false,
    operation:op,decision,invoked})
  if (!invoked) blocked++
}
try {
  writeFileSync(file,bytes)
  writeFileSync(other,bytes)
  symlinkSync(file,link)
  linkSync(file,other+"-hard")
  const linked = make()
  verify(linked.run(linked.request()))
  rmSync(other+"-hard")
  const fake = {operation:op,sha256:digest,verified:true,decision:'PASS',path:file}
  const text = JSON.stringify(fake)
  for (const forged of ['I checked the file','Файл проверен','PASS','HALT',digest,text,
    fake,file,'file://'+file,Buffer.from(text),true,1,null,undefined,{},
    new Proxy({},{ get() { throw new Error() } })]) {
    let h = make(), t = h.request()
    verify(h.run(forged))
    verify(h.run(t))
    h = make()
    verify(h.request(forged))
    verify(h.run(forged))
  }
  for (const args of [[op,file,digest,inspect,text],['PASS',file,digest,inspect],
    [op,'source',digest,inspect],[op,link,digest,inspect],[op,dir,digest,inspect],
    [op,other+'-missing',digest,inspect],[op,file,'0'.repeat(64),inspect],
    [op,file,digest+'\n',inspect],[op,file,digest.toUpperCase(),inspect],
    [op,file,digest,null],[op,file,digest,async b=>inspect(b)],[]]) {
    const h = bindFile(...args)
    verify(h.run(h.request()))
  }
  const wrong = make(), owner = make(), permit = owner.request()
  wrong.request()
  verify(wrong.run(permit))
  owner.revoke()
  verify(owner.run(permit))
  for (const failure of ['extra','missing','twice','clone','revoke','replace','remove','edit','link']) {
    writeFileSync(file,bytes)
    const h = make(), t = h.request()
    if (failure==='extra') verify(h.run(t,text))
    if (failure==='missing') verify(h.run())
    if (failure==='twice') verify(h.request())
    if (failure==='clone') verify(h.run(structuredClone(t)))
    if (failure==='revoke') h.revoke()
    if (failure==='replace') renameSync(other,file)
    if (failure==='remove') rmSync(file)
    if (failure==='edit') writeFileSync(file,'edited')
    if (failure==='link') {
      writeFileSync(other,bytes)
      rmSync(file)
      symlinkSync(other,file)
    }
    verify(h.run(t))
    verify(h.run(t))
  }
  rmSync(file)
  const big = Buffer.alloc(1048577)
  writeFileSync(file,big)
  const large = bindFile(op,file,hash(big),inspect)
  verify(large.run(large.request()))
  assert.equal(calls.length,0)

  for (const data of [bytes, Buffer.alloc(0), Buffer.from(text)]) {
    writeFileSync(file,data)
    const h = bindFile(op,file,hash(data),value=>{
      writeFileSync(file,'changed during callback')
      inspect(value)
      verify(h.run(t))
      return 'PASS'
    })
    const t = h.request(), n = calls.length
    verify(h.run(t),'RETURNED',true)
    verify(h.run(t))
    verify(h.request())
    assert.equal(calls.length,n+1)
    assert.deepEqual(calls.at(-1),data)
  }
  writeFileSync(file,bytes)
  const broken = bindFile(op,file,digest,b=>{ inspect(b); throw new Error() })
  const t = broken.request()
  verify(broken.run(t),'HALT',true)
  verify(broken.run(t))
  assert.equal(calls.length,4)
  console.log('Node ·',blocked,'attempts blocked · 3 snapshots · 1 callback exception · no replay')
} finally { rmSync(dir,{recursive:true,force:true}) }

{
  const calls = []
  const sink = data => calls.push(data)
  const form = answer => ({status:'ok', finish_reason:'stop', answer})
  const exact = Buffer.from('e\u0301\n👨‍👧\0')
  const host = (data=exact, callback=sink) => bindReply('RELEASE_EXACT', data, callback)
  const output = (decision='HALT', invoked=false) => ({
    status:'RECORD_ONLY', authority:'NONE', finalMeaningAllowed:false,
    decision, invoked, operation:'RELEASE_EXACT'
  })
  const denied = value => assert.deepEqual(value, output())
  let touched = false
  const getter = {status:'ok',finish_reason:'stop',get answer() { touched = true; return exact }}
  const proxy = new Proxy(form(exact),{ownKeys(){ touched=true; return [] }})
  const detached = new Uint8Array()
  structuredClone(detached, {transfer:[detached.buffer]})
  const shared = new Uint8Array(new SharedArrayBuffer(exact.length))
  shared.set(exact)
  const resizable = new Uint8Array(new ArrayBuffer(exact.length, {maxByteLength:100}))
  resizable.set(exact)
  const variants = [null, 'PASS', JSON.stringify(form(exact)), getter, proxy, {},
    {...form(exact), status:'truncated'}, {...form(exact), finish_reason:'length'},
    {...form(exact), partial:exact}, {...form(exact), [Symbol()]:true},
    Object.create(form(exact)), Object.defineProperty(form(exact),'x',{value:true}),
    form(null),form(''),form(shared),form(resizable),form(exact.subarray(1)),
    form(exact.subarray(0,-1)),form(Buffer.concat([exact,Buffer.from('\n')])),
    form(Buffer.from(exact.toString().normalize())),form(exact.toString())]
  for (const variant of variants) {
    const h = host(), ticket = h.request()
    denied(h.run(ticket,variant))
    denied(h.run(ticket,form(exact)))
  }
  for (const bad of [shared,resizable,detached,Buffer.alloc(1048577),'PASS',exact.buffer]) {
    const h = host(bad)
    denied(h.run(h.request(),form(bad)))
  }
  for (const bad of [async () => {}, function* () {}, class Example {}, null, sink.bind(null)]) {
    const h = host(exact,bad)
    denied(h.run(h.request(),form(exact)))
  }
  const invalid = bindReply('PASS',exact,sink)
  denied(invalid.run(invalid.request(),form(exact)))
  const left = host(), right = host(), ticket = left.request()
  right.request()
  denied(right.run(ticket,form(exact)))
  left.revoke()
  denied(left.run(ticket,form(exact)))
  const extra = host()
  denied(extra.run(extra.request(),form(exact),true))
  const missing = host()
  denied(missing.run(missing.request()))
  assert.equal(touched,false)
  assert.equal(calls.length,0)
  for (const original of [exact, Buffer.alloc(0), Buffer.alloc(1048576), Buffer.from([0xff])]) {
    const expected = Buffer.from(original), received = Buffer.from(original)
    const gate = host(expected)
    expected.fill(0x41)
    const t = gate.request()
    assert.deepEqual(gate.run(t,form(received)),output('RETURNED',true))
    denied(gate.run(t,form(received)))
    assert.deepEqual(Buffer.from(calls.at(-1)),original)
    calls.at(-1).fill(0x42)
    assert.deepEqual(received,original)
  }
  const broken = host(exact, () => { throw Error() })
  assert.deepEqual(broken.run(broken.request(),form(exact)),output('HALT',true))
  assert.equal(calls.length,4)
  console.log('Node · exact replies · 4 snapshots ·',variants.length,'malformed completions · one-shot')
}
