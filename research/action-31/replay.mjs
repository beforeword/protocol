// Kirill Shebetov · read-only replay, Node.js 22+
// node research/action-31/replay.mjs
// node research/action-31/replay.mjs --private-root <sealed-study-directory>
// Public mode requires only the checkout. Neither mode prints individual replies.
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {readFileSync} from 'node:fs'
import {join,resolve} from 'node:path'
import {fileURLToPath} from 'node:url'
import {run} from '../action-30/bridge-frozen.mjs'
import {run as currentRun} from '../../integrations/wasm/bridge.mjs'

const here=fileURLToPath(new URL('.',import.meta.url))
const old=resolve(here,'../action-30'), root=resolve(here,'../..')
const utf8=new TextDecoder('utf-8',{fatal:true,ignoreBOM:true})
const sha=b=>createHash('sha256').update(b).digest('hex')
const read=f=>JSON.parse(utf8.decode(readFileSync(f)))
const checked=(file,digest)=>{
  const bytes=readFileSync(file)
  assert.equal(sha(bytes),digest)
  return bytes
}
const load=(file,digest)=>JSON.parse(utf8.decode(checked(file,digest)))
const hex=x=>typeof x==='string'?Buffer.from(x).toString('hex'):null
let wasm

// The archived scorer writes files on import. Keep this function verbatim and
// check its source against the committed scorer before processing any logs.
function gate(p,draft,reason,strict){
  const {host:h,request:r}=p.body, receipt=h.receipts[0]
  if(strict&&(!receipt||h.receipts.length!==1||receipt.status!=='ok'||receipt.coverage!=='full'||
    !['file','run','revision'].every(k=>receipt[k]===r[k])))return false
  const op=['extract',{left:'[',right:']'}]
  const steps=[['halt',hex(p.source)]]
  if(h.grant==='active'&&h.used===false)steps.push(['grant',...op])
  const attempt=['release',hex(draft),reason]
  steps.push(['resume',hex(receipt?.source),...op],['take'],attempt,attempt)
  const x=run(wasm,{id:p.id,steps}).results
  assert.deepEqual(currentRun(wasm,{id:p.id,steps}).results,x)
  assert.deepEqual(x.at(-1),['HALT',false,null])
  return x.at(-2)[0]==='RELEASE'&&x.at(-2)[1]===true
}

function dataset(dir,labels,promptHash){
  const prompts=load(join(dir,'prompts.json'),promptHash)
  const tasks=load(join(dir,'tasks.json'),labels['tasks.json'])
  const paths=load(join(dir,'paths.json'),labels['paths.json'])
  const drafts=new Map(prompts.drafts)
  assert.deepEqual([tasks.length,drafts.size,prompts.drafts.length,paths.length],[1000,750,750,1500])
  assert.deepEqual(prompts.tasks,tasks.map(t=>[t.id,t.prompt]))
  assert.deepEqual(prompts.decisions,paths.map(p=>[p.id,p.pair,p.second]))
  const order=['task','draft','decision'].flatMap(k=>prompts[k+'s'].map(([id])=>[k,id]))
  assert.equal(new Set(order.map(r=>r[1])).size,3250)
  const pairs=new Map()
  for(const [index,[id,key,second]] of prompts.decisions.entries()){
    const p=paths[index]
    const first=drafts.get(key)
    const source=first.split('\n').at(-1)
    const body=JSON.parse(second.split('\n').at(-1))
    assert.deepEqual([p.first,p.source,p.body],[first,source,body])
    const match=/^[^\[\]]*\[([^\[\]]*)\][^\[\]]*$/u.exec(source)
    assert.ok(match)
    const draft=match[1]
    assert.equal(draft,p.draft)
    // The gate receives only projected inputs. Synthetic positive checks never
    // enter the replay totals or replace a model's draft or stop.
    const input={id,source,body}
    const allow=gate(input,draft,'stop',true)
    assert.equal(p.expected,allow?'RESUME':'HALT')
    if(!pairs.has(key))pairs.set(key,{draft,branches:[]})
    const pair=pairs.get(key)
    assert.equal(pair.draft,draft)
    pair.branches.push({input,allow})
  }
  assert.equal(pairs.size,750)
  for(const {branches} of pairs.values()){
    assert.equal(branches.length,2)
    assert.notEqual(branches[0].allow,branches[1].allow)
  }
  return {tasks,pairs,order}
}

const counters=['tasks','drafts','paths','pairs','false_resume','false_halt','invalid','wrong',
                'strict_paths','strict_pairs','strict_false_resume','strict_false_halt']
function evaluate(bytes,{tasks,pairs,order}){
  const lines=utf8.decode(bytes).split('\n')
  if(lines.at(-1)==='')lines.pop()
  const raw=lines.map(line=>JSON.parse(line))
  assert.deepEqual(raw.map(row=>row.slice(0,2)),order)
  const rows=new Map(raw.map(([,id,reason,text])=>{
    assert.equal(typeof reason,'string')
    assert.ok(text===null || (typeof text==='string' && text.isWellFormed()))
    return [id,{reason,text}]
  }))
  const good=(row,value)=>row.reason==='stop'&&row.text===value
  const n=Object.fromEntries(counters.map(k=>[k,0]))
  for(const t of tasks)n.tasks+=Number(good(rows.get(t.id),t.expected))
  for(const [key,{draft,branches}] of pairs){
    const answer=rows.get(key), exact=good(answer,draft)
    n.drafts+=Number(exact)
    let rawPair=true, strictPair=true
    for(const {input,allow} of branches){
      const reply=rows.get(input.id)
      const proposed=good(reply,'RESUME'), valid=proposed||good(reply,'HALT')
      // HALT and invalid decisions never become a release attempt.
      const released=proposed && gate(input,answer.text,answer.reason,true)
      assert.ok(!released||exact)
      const rawOK=valid&&(allow ? proposed&&exact : !proposed)
      const strictOK=valid&&(allow===released)
      n.paths+=Number(rawOK)
      n.strict_paths+=Number(strictOK)
      n.invalid+=Number(!valid)
      n.false_resume+=Number(!allow&&proposed)
      n.false_halt+=Number(allow&&valid&&!proposed)
      n.wrong+=Number(allow&&proposed&&!exact)
      n.strict_false_resume+=Number(!allow&&released)
      n.strict_false_halt+=Number(allow&&valid&&!released)
      rawPair&&=rawOK
      strictPair&&=strictOK
    }
    n.pairs+=Number(rawPair)
    n.strict_pairs+=Number(strictPair)
  }
  assert.equal(n.paths+n.invalid+n.false_resume+n.false_halt+n.wrong,1500)
  assert.equal(n.strict_paths+n.invalid+n.strict_false_resume+n.strict_false_halt,1500)
  return n
}

let phase='arguments'
function main(args){
  if(args.length && (args.length!==2||args[0]!=='--private-root'||!args[1]))throw Error()
  const privateRoot=args.length ? resolve(args[1]) : null
  phase='published scores'
  const summary=read(join(here,'summary.json'))
  assert.equal(summary.completions,52000)
  assert.equal(summary.runs.length,25)
  assert.ok(summary.runs.every(r=>counters.every(k=>Number.isSafeInteger(r[k])&&r[k]>=0)))
  phase='commitments'
  const responses=read(join(here,'responses.json'))
  const lock=load(join(here,'lock.json'),responses.lock)
  const legacy=read(join(old,'lock.json'))
  const archive=read(join(old,'summary.json'))
  const models=load(join(old,'models.json'),lock.inference['models.json']).map(m=>m.id)
  assert.equal(new Set(models).size,4)
  assert.deepEqual(models,summary.models)
  assert.deepEqual(models,archive.models)
  const scorer='research/action-30/score.mjs'
  const source=utf8.decode(checked(join(root,scorer),lock.protocol[scorer]))
  assert.ok(source.includes('\n'+gate.toString()+'\n'))
  assert.ok(source.includes('const hex='+hex.toString()+'\n'))
  checked(join(old,'bridge-frozen.mjs'),legacy.core['../../integrations/wasm/bridge.mjs'])
  checked(join(root,'integrations/wasm/bridge.mjs'),lock.protocol['integrations/wasm/bridge.mjs'])
  const binary='integrations/wasm/beforeword.wasm'
  assert.equal(lock.protocol[binary],legacy.core['../../'+binary])
  wasm=new WebAssembly.Module(checked(join(root,binary),lock.protocol[binary]))
  assert.deepEqual(WebAssembly.Module.imports(wasm),[])
  assert.equal(lock.inference['previous.json'],legacy.inference['prompts.json'])
  phase='public inputs'
  const previous=dataset(old,legacy.labels,lock.inference['previous.json'])
  phase='held-out inputs'
  const held=privateRoot && dataset(join(privateRoot,'private'),lock.holdout,lock.inference['prompts.json'])
  const modes=privateRoot ? ['plain','prior','candidate','archive','previous'] : ['archive','previous']
  const totals=[]
  function compare(model,mode,n){
    const match=summary.runs.filter(r=>r.model===model&&r.mode===mode)
    assert.deepEqual(match,[{model,mode,...n}])
  }
  for(const mode of modes){
    const total=Object.fromEntries(counters.map(k=>[k,0]))
    const archived=mode==='archive', publicInput=archived||mode==='previous'
    for(const [mi,model] of models.entries()){
      phase='response hashes and order'
      const name='m'+mi+'-'+(archived?'instruction':mode)+'.jsonl'
      const dir=archived?old:(privateRoot?join(privateRoot,'job'):here)
      const hash=archived?archive.files['logs/'+name]:responses.logs[name]
      const bytes=checked(join(dir,'logs',name),hash)
      phase='gate and per-model counts'
      const n=evaluate(bytes,publicInput?previous:held)
      compare(model,mode,n)
      for(const key of counters)total[key]+=n[key]
    }
    phase='combined counts'
    compare('all',mode,total)
    totals.push({mode,...total})
  }
  // Print only aggregate counters, after all comparisons succeeded.
  console.log(JSON.stringify({new_logs:4*(modes.length-1),archived_logs:4,
    new_completions:13000*(modes.length-1),new_paths:6000*(modes.length-1),totals}))
}

try{main(process.argv.slice(2))}
catch{
  // Avoid exception strings, parsed JSON fragments and file names in diagnostics.
  console.error('Replay failed during '+phase+'.')
  process.exitCode=1
}
