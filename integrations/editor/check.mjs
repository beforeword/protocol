import assert from 'node:assert/strict'
import { once } from 'node:events'
import { fileURLToPath } from 'node:url'
import { readFileSync } from 'node:fs'
import { spawn, spawnSync } from 'node:child_process'
import { setTimeout as pause } from 'node:timers/promises'
import api from './selection.cjs'
import extension from './extension.cjs'

const path = name => fileURLToPath(new URL(name,import.meta.url))
const file = name => readFileSync(path(name),'utf8')
const pos = (line,character) => ({line,character})
const span = (a,b,c,d) => ({start:pos(a,b),end:pos(c,d)})
const clip = (doc,range) => api.annotation(doc,range,'ru')
const {text,range} = JSON.parse(file('example.json'))
const expected = JSON.parse(file('example.jsonld'))
assert.deepEqual(clip(text,range),expected)
assert.equal(expected.target.selector[1].start,8)
assert.match(expected.target.source.id,/^ni:\/\/\/sha-256;[A-Za-z0-9_-]{43}$/)
assert.equal(clip(text,range).target.source.id,clip(text,span(0,0,0,2)).target.source.id)
assert.notEqual(clip(text+' ',range).target.source.id,expected.target.source.id)
assert.throws(()=>clip(text,span(0,1,0,2)))
assert.throws(()=>clip(text,span(0,2,0,2)))
assert.throws(()=>clip('a\uD800',span(0,0,0,1)))
for(const s of ['beforeword','BEFOREWORD','0', ' ', 'HALT', '«Я согласен»', '不存在', 'لا أعرف', 'e\u0301', '🐚', '<a>&amp;</a>', '# title', 'think()', api.words.ru.question]){
  const doc='\uFEFF😀 '+s+'\r\nend'
  const a=clip(doc,span(0,4,0,4+s.length))
  const [q,p]=a.target.selector
  assert.equal(q.exact,s)
  assert.equal(p.start,3)
  assert.equal([...doc].slice(p.start,p.end).join(''),s)
  assert.equal(a.body.value,api.words.ru.question)
}
assert.equal(clip('aa\r\nb\rc',span(0,1,2,1)).target.selector[0].exact,'a\r\nb\rc')
const cli=spawnSync(process.execPath,[path('export.mjs')],{input:file('example.json'),encoding:'utf8'})
assert.equal(cli.status,0)
assert.equal(cli.stdout,file('example.jsonld'))
assert.equal(spawnSync(process.execPath,[path('export.mjs')],{input:'{}'}).status,1)

const registered={},opened=[],messages=[]
const editor={document:{getText:()=>text},selection:range,selections:[range]}
const mock={
  commands:{registerCommand:(key,fn)=>{registered[key]=fn}},
  env:{language:'ru-RU'},
  workspace:{getConfiguration:()=>({get:()=> 'auto'}),openTextDocument:async x=>x},
  window:{activeTextEditor:editor,showTextDocument:x=>opened.push(x),showInformationMessage:x=>messages.push(x)}
}
extension.register(mock,{subscriptions:[]})
assert.equal(opened.length,0)
await registered['beforewordSelection.export']()
assert.deepEqual(JSON.parse(opened[0].content),expected)
await registered['beforewordSelection.ask']()
assert.equal(opened[1].content,'beforeword\n\n'+api.words.ru.question)
editor.selections=[]
await registered['beforewordSelection.export']()
assert.equal(opened.length,2)
assert.equal(messages.length,1)

async function conversation(locale) {
  const child=spawn(process.execPath,[path('server.mjs')],{stdio:['pipe','pipe','pipe']})
  const exited=once(child,'exit')
  const timeout=setTimeout(()=>child.kill(),10000)
  let pending=Buffer.alloc(0), serial=0, stderr=''
  const waiting=new Map(), events=[]
  child.stderr.on('data',chunk=>{stderr+=chunk})
  child.stdout.on('data',chunk=>{
    pending=Buffer.concat([pending,chunk])
    for(;;){
      const n=pending.indexOf('\r\n\r\n')
      if(n<0)return
      const size=Number(/^Content-Length: (\d+)$/.exec(pending.subarray(0,n).toString())[1])
      if(pending.length<n+4+size)return
      const parsed=JSON.parse(pending.subarray(n+4,n+4+size).toString('utf8'))
      assert.ok(!JSON.stringify(parsed).includes('private-name'))
      pending=pending.subarray(n+4+size)
      if('id' in parsed){waiting.get(parsed.id)(parsed);waiting.delete(parsed.id)}
      else events.push(parsed)
    }
  })
  const packet=(method,params,id)=>{
    const raw=Buffer.from(JSON.stringify({jsonrpc:'2.0',method,params,id}))
    return Buffer.concat([Buffer.from('Content-Length: '+raw.length+'\r\n\r\n'),raw])
  }
  const notify=(method,params)=>child.stdin.write(packet(method,params))
  const request=(method,params)=>new Promise(resolve=>{
    waiting.set(++serial,resolve)
    child.stdin.write(packet(method,params,serial))
  })
  try{
    const lang=api.language(locale)
    assert.equal((await request('shutdown')).error.code,-32002)
    const init=(await request('initialize',{locale,capabilities:{}})).result
    assert.equal(init.capabilities.positionEncoding,'utf-16')
    notify('initialized',{})
    const doc={uri:'file:///private-name/document.html'}
    const open=packet('textDocument/didOpen',{textDocument:{...doc,languageId:'html',version:1,text}})
    const cut=open.indexOf(Buffer.from('🐚'))+2
    child.stdin.write(open.subarray(0,cut))
    await pause(5)
    child.stdin.write(open.subarray(cut))
    const actions=async(r,triggerKind=1)=>request('textDocument/codeAction',{textDocument:doc,range:r,context:{diagnostics:[],triggerKind}})
    const execute=action=>request('workspace/executeCommand',action)
    assert.deepEqual((await actions(span(0,0,0,0))).result,[])
    assert.deepEqual((await actions(range,2)).result,[])
    assert.equal((await actions(span(0,1,0,2))).error.code,-32602)
    const [ask,emit]=(await actions(range)).result
    assert.equal(ask.title,api.words[lang].ask)
    assert.deepEqual(events,[])
    assert.equal((await execute(ask)).result,null)
    assert.equal(events[0].params.message,'beforeword\n\n'+api.words[lang].question)
    assert.deepEqual((await execute(emit)).result,api.annotation(text,range,lang))
    assert.equal((await execute(emit)).error.code,-32801)
    const stale=(await actions(range)).result[1]
    const change=(version,contentChanges)=>notify('textDocument/didChange',{textDocument:{...doc,version},contentChanges})
    change(2,[{range:span(0,0,0,2),text:'é'}, {range,text:'漢字'}])
    assert.equal((await execute(stale)).error.code,-32801)
    const current=(await actions(span(1,5,1,7))).result[1]
    const fresh=(await execute(current)).result
    assert.equal(fresh.target.selector[0].exact,'漢字')
    assert.equal(fresh.target.selector[1].start,8)
    change(3,[{text:'x\r\ny'}])
    const result=(await execute((await actions(span(0,0,1,1))).result[1])).result
    assert.equal(result.target.selector[0].exact,'x\r\ny')
    notify('textDocument/didClose',{textDocument:doc})
    assert.deepEqual((await actions(range)).result,[])
    assert.equal((await request('unknown')).error.code,-32601)
    assert.equal((await request('shutdown')).result,null)
    assert.equal((await request('unknown')).error.code,-32600)
    notify('exit')
    child.stdin.end()
    assert.deepEqual(await exited,[0,null])
    assert.equal(stderr,'')
    assert.equal(events.length,1)
    assert.equal(waiting.size,0)
    assert.equal(pending.length,0)
  }finally{clearTimeout(timeout);child.kill()}
}
await conversation('en-GB')
await conversation('ru-RU')
console.log('Passed · EN/RU stdio, selector round trips, CLI, extension command mocks, stale and empty selections')
