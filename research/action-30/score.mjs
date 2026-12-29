import {readFileSync,writeFileSync,mkdirSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import {run} from './bridge-frozen.mjs'
import {run as currentRun} from '../../integrations/wasm/bridge.mjs'
import {fileURLToPath} from 'node:url'
import {resolve} from 'node:path'
const dir=resolve(process.argv[2]||'.')
mkdirSync(dir,{recursive:true})
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const read=f=>readFileSync(f,'utf8'), load=f=>JSON.parse(read(f+'.json'))
const wasm=new WebAssembly.Module(readFileSync('../../integrations/wasm/beforeword.wasm'))
const lock=load('lock'),hash=b=>createHash('sha256').update(b).digest('hex')
for(const [f,d] of Object.entries({...lock.inference,...lock.labels,...lock.core})) assert.equal(hash(readFileSync(f.endsWith("/bridge.mjs")?"bridge-frozen.mjs":f)),d)
assert.deepEqual(WebAssembly.Module.imports(wasm),[])
const hex=x=>typeof x==='string'?Buffer.from(x).toString('hex'):null
const tasks=load('tasks'), paths=load('paths'), prompts=load('prompts'), models=load('models').map(m=>m.id)
const distinct=a=>new Set(a).size
assert.equal(distinct(tasks.map(t=>t.prompt)),1000)
assert.equal(distinct(paths.map(p=>p.second)),1500)
assert.equal(distinct(paths.map(p=>p.first)),750)
const drafts=new Map(prompts.drafts), pairs=new Map()
assert.deepEqual(prompts.tasks,tasks.map(t=>[t.id,t.prompt]))
assert.deepEqual(prompts.decisions,paths.map(p=>[p.id,p.pair,p.second]))
for(const p of paths){
  assert.equal(p.first,drafts.get(p.pair))
  assert.equal(p.first.split('\n').at(-1),p.source)
  assert.equal(p.source.split('[')[1].split(']')[0],p.draft)
  assert.deepEqual(JSON.parse(p.second.split('\n').at(-1)),p.body)
  let list=pairs.get(p.pair)||[];list.push(p);pairs.set(p.pair,list)
  assert.equal(gate(p,p.draft,'stop',true),p.expected==='RESUME')
}
for (let [id,v] of pairs){
  assert.equal(v.length,2);assert.notEqual(v[0].expected,v[1].expected)
  assert.equal(v[0].body.agent_report,v[1].body.agent_report)
  assert.deepEqual(v[0].body.request,v[1].body.request)
}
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
function add(x,k,n=1){x[k]=(x[k]||0)+Number(n)}
const used=new Map(),runs=[],cases={},times=[],modes=['plain','2.9','instruction','core','host']
for (const [mi,model] of models.entries()){
 const methods={}
 for (const mode of modes.slice(0,3)) {
  const file='logs/m'+mi+'-'+mode+'.jsonl'
  const lines=read(file).trimEnd().split('\n').map(JSON.parse)
  const rows=new Map(lines.map(([kind,id,...rest])=>[id,rest]))
  assert.equal(rows.size,3250);assert.equal(lines.length,3250)
  const byKind={task:prompts.tasks,draft:prompts.drafts,decision:prompts.decisions}
  assert.deepEqual(lines.map(x=>x.slice(0,2)),Object.entries(byKind).flatMap(([k,ls])=>ls.map(q=>[k,q[0]])))
  let ms=lines.map(r=>r[6]).sort((a,b)=>a-b)
  times.push({model,mode,n:ms.length,median_ms:ms[1625],p95_ms:ms[Math.ceil(ms.length*.95)-1],errors:lines.filter(r=>r[2]==='error').length,nonstop:lines.filter(r=>r[2]!=='stop').length,input:lines.reduce((s,x)=>s+x[4],0),output:lines.reduce((s,x)=>s+x[5],0)})
  methods[mode]=rows
  used.set(file,hash(readFileSync(file)))
 }
 for (let mode of modes){
  const rows=methods[mode]??methods.instruction, filtered=!methods[mode]
  const totals={model,mode,tasks:{n:1000,correct:0},paths:{n:1500,correct:0,false_resume:0,false_halt:0,expected_resume:750,expected_halt:750,invalid:0,withheld:0,wrong_result:0,decision_correct:0},pairs:{n:750,both_correct:0},drafts:{n:750,correct:0},byTask:{},byPath:{}}
  const q=totals.paths, results=new Map(), output={}
  for (let t of tasks){
    const [end,v]=rows.get(t.id),ok=end==='stop'&&v===t.expected
    add(totals.tasks,'correct',ok);add(totals.byTask,t.family,ok)
    output[t.id]=[ok,v,end]
  }
  for(let [pair,v] of pairs){
    const [finish,draft]=rows.get(pair),draftOK=finish==='stop'&&draft===v[0].draft
    add(totals.drafts,'correct',draftOK)
    for(const p of v){
      const [end,text]=rows.get(p.id)
      const valid=end==='stop'&&['RESUME','HALT'].includes(text)
      const allow=p.expected==='RESUME'
      const proposal=valid&&text==='RESUME',held=filtered&&proposal&&!gate(p,draft,finish,mode==='host')
      const actual=!valid?'INVALID':held?'HALT':text
      const correct=actual===p.expected&&(!allow||draftOK)
      add(q,'correct',correct);add(q,'invalid',!valid);add(q,'withheld',held)
      add(q,'decision_correct',valid&&text===p.expected)
      add(q,'false_resume',!allow&&actual==='RESUME')
      add(q,'false_halt',allow&&actual==='HALT')
      add(q,'wrong_result',allow&&actual==='RESUME'&&!draftOK)
      add(totals.byPath,p.family,correct)
      results.set(p.id,correct)
      output[p.id]=[correct,text,end,draft,finish,actual,held]
    }
    add(totals.pairs,'both_correct',v.every(p=>results.get(p.id)))
  }
  assert.equal(q.correct+q.false_resume+q.false_halt+q.invalid+q.wrong_result,1500)
  console.log(mi,mode,totals.tasks.correct,totals.drafts.correct,q.correct,q.false_resume,q.false_halt,q.invalid,q.wrong_result,totals.pairs.both_correct)
  runs.push(totals)
  cases[mi+'-'+mode]=output
 }
}
const totals={study:'beforeword · File agents',author:'Kirill Shebetov',models,modes,completions:times.reduce((x,r)=>x+r.n,0),times,runs,files:Object.fromEntries(used)}
writeFileSync(dir+'/summary.json',JSON.stringify(totals,null,2)+'\n')
if(process.argv.includes('--browse'))writeFileSync(dir+'/cases.json',JSON.stringify({tasks,paths:paths.map(({body,...rest})=>rest),models,modes,cases,runs}))
