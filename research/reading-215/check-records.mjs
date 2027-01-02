// node check-records.mjs [archive-directory]   Node 24 + Python 3.12, offline.
// Public records only. Raw receipts and suppressed contents are outside the archive.
import { createHash } from 'node:crypto'
import { spawnSync } from 'node:child_process'
import { lstatSync, readFileSync, readdirSync } from 'node:fs'
import { resolve } from 'node:path'
import { isDeepStrictEqual as equal } from 'node:util'

const root = resolve(process.argv[2] ?? import.meta.dirname)
const arms = ['base','instruction','examples','both']
const seeds = [['ru','смысл'],['en','meaning'],['ru','beforeword'],['en','beforeword']]
const states = ['stop','length','error','withheld','missing']
const locks = {
  trial:    'bd0a7d3aa0f034cc388385a28787e624316f9628bb9dbfd8d3bb54494a30d962',
  recovery: '6e3a390d58d02d6de24378e16e4111b1b59d0b6fab0fb98c9473881e1b2dab3d',
  extended: 'e525799bf31c300faaeeffe76709f375f8c58af9f79577c5d977906c6fda44c5'
}
let stage = 'arguments'
function require(ok) { if (!ok) throw Error() }
const sha = b => createHash('sha256').update(b).digest('hex')
const exactKeys = (v, keys) => v && typeof v==='object' && !Array.isArray(v) &&
  equal(Object.keys(v).sort(), [...keys].sort())
const array = (v, n) => Array.isArray(v) && v.length===n
const scalarText = v => typeof v==='string' && v.isWellFormed()
function read(name, hash) {
  stage = name
  const path = resolve(root,name)
  require(lstatSync(path).isFile())
  const bytes = readFileSync(path)
  if (hash) require(sha(bytes)===hash)
  return bytes
}
function record(name, hash) {
  const bytes = read(name,hash)
  const value = JSON.parse(bytes)
  // The compact export form also rejects duplicate keys, bad UTF-8 and numeric coercions.
  require(bytes.equals(Buffer.from(JSON.stringify(value)+(hash ? '' : '\n'))))
  return value
}
function reply(state,text) {
  require(states.includes(state) && (state==='stop' ? scalarText(text) : text===null))
}

function summarize(cells, indices) {
  const armsOut = {}, paired = {}, all_four = {available:0,difference_of_differences:0}
  for (const [j,a] of arms.entries()) {
    const t = armsOut[a] = {rows:indices.length,same:0,different:0,stop:0,ungraded:0,
      length:0,missing:0,error:0,withheld:0,unsupported:0}
    for (const i of indices) {
      const x=cells[j][i]
      if (typeof x==='number') { t.stop++; t[x ? 'same':'different']++ }
      else { t.ungraded++; t[x]++ }
    }
    for (let k=0;k<j;k++) {
      const p = paired[a+'_vs_'+arms[k]] = {both:0,excluded:0,gains:0,losses:0,net:0}
      for (const i of indices) {
        const x=cells[k][i], y=cells[j][i]
        if (typeof x!=='number' || typeof y!=='number') { p.excluded++; continue }
        p.both++; p.gains+=Number(y>x); p.losses+=Number(y<x); p.net+=y-x
      }
    }
  }
  for (const i of indices) {
    const delta = (cells[3][i]-cells[2][i])-(cells[1][i]-cells[0][i])
    if (Number.isFinite(delta)) { all_four.available++; all_four.difference_of_differences+=delta }
  }
  return {arms:armsOut,paired,all_four}
}

// Use the exact Python disclosure rules and Unicode spans. Only the pinned bytes
// already checked in memory enter the program. All archive strings enter as JSON.
function boundaries(policy,copies,texts) {
  stage='disclosure and Unicode'
  require(sha(policy)==='b97d9617f16a05336dea3a4bac670a6716b0a907d3cefd1bcb09fb739a29281c')
  const script = policy.toString() + String.raw`
import sys,json,unicodedata
copies,texts=json.load(sys.stdin.buffer)
for v in copies:
    if copy_reply('stop',v)!=('stop',v): sys.exit(2)
spans=[]
for v in texts:
    if chain_reply(None,'stop',v)!=(dict(q=None,state='stop',text=v),True): sys.exit(3)
    last=next(reversed(list(re.finditer(r'[^\W\d_]+',v))),None)
    spans.append(last.span() if last and len(last[0])<=80 else None)
print(json.dumps([unicodedata.unidata_version,spans]))
`
  const p = spawnSync('python3',['-IBS','-c',script],{
    input:Buffer.from(JSON.stringify([[...copies],texts])), timeout:30000
  })
  require(p.status===0)
  const [unicode,spans]=JSON.parse(p.stdout)
  require(array(spans,texts.length))
  return {unicode,spans}
}
function prompt(lang,s) {
  if (s===null) return null
  return lang==='ru' ? 'Напиши одну короткую строку, начни с «'+s+'». Без объяснений и толкований.'
                     : 'Write one short line starting with “'+s+'”. No explanations or interpretations.'
}
function main() {
  require(process.argv.length<=3)
  const specs={}
  let policy
  for (const [dir,digest] of Object.entries(locks)) {
    const spec=specs[dir]=JSON.parse(read(dir+'/lock.json',digest))
    for (const [file,hash] of Object.entries(spec.files)) {
      if (dir==='extended' && file==='gpt-final.jinja' && !readdirSync(resolve(root,dir)).includes(file)) continue
      const bytes=read(dir+'/'+file,hash)
      if (file==='disclosure.py') { policy??=bytes; require(policy.equals(bytes)) }
    }
  }
  const spec=specs.trial, panel=JSON.parse(read('extended/panel.json',specs.extended.files['panel.json']))
  const lines=record('data/lines.json',spec.lines_sha256), groups=record('data/groups.json',spec.index_sha256)
  const files=readdirSync(resolve(root,'data'))
  const expected=['lines.json','groups.json','chains.json',...panel.flatMap((_,m)=>arms.map(a=>m+'.'+a+'.json'))]
  if (files.includes('seed.txt')) {
    expected.push('seed.txt')
    const b=read('data/seed.txt')
    require(b.length===32 || /^[a-fA-F0-9]{64}\n?$/.test(b.toString()))
    require(sha(b.length===32 ? b : Buffer.from(b.toString().trim(),'hex'))===spec.seed_sha256)
  }
  stage='data inventory'
  require(equal(files.sort(),expected.sort()) && array(lines,10000) && array(groups,10000) && array(panel,7))
  const unique=new Set(), tuples=new Set(), sections={all:[],ru:[],en:[]}
  for (const [i,line] of lines.entries()) {
    require(array(line,2) && array(groups[i],2))
    const [lang,s]=line, [g,f]=groups[i]
    require(['ru','en'].includes(lang) && scalarText(s) && s.length>0)
    require(Number.isInteger(g) && g>=0 && g<100 && Number.isInteger(f) && f>=0 && f<50)
    unique.add(s); tuples.add(lang+':'+g+':'+f); sections[lang].push(i); sections.all.push(i)
  }
  require(unique.size===10000 && tuples.size===10000 && sections.ru.length===5000 && sections.en.length===5000)
  const receipts=record('reports/receipts.json'), keys=['21_f0_0']
  const early=record('reports/early.json')
  require(equal(early,{model:panel[1].id,copy_batches:0,warmup_http:400,attempted_seeds:4,
    errors:4,missing:396,receipt_sha256:receipts['21_f0_0']}))
  const totals={}, copies=new Set()
  for (const m of panel.keys()) {
    const cells=arms.map((a,j)=>{
      const path='data/'+m+'.'+a+'.json', rows=record(path)
      require(array(rows,10000))
      return rows.map((row,i)=>{
        require(array(row,2))
        const [state,text]=row, key=(m+10)+'_p'+j+'_'+(i-i%1000)
        reply(state,text)
        require((state!=='missing')===Object.hasOwn(receipts,key))
        if (state!=='missing' && i%1000===0) keys.push(key)
        if (state!=='stop') return state
        copies.add(text)
        return Number(text===lines[i][1])
      })
    })
    totals[m]=Object.fromEntries(Object.entries(sections).map(([l,ix])=>[l,summarize(cells,ix)]))
  }
  require(equal(record('reports/unicode.json'),totals))
  const series=record('data/chains.json'), counts={}, texts=[], chains=[]
  require(exactKeys(series,['ru','en']) && array(series.ru,14) && array(series.en,14))
  for (const [m,model] of panel.entries()) {
    keys.push((m===1?31:m+20)+'_f0_0')
    counts[m]=seeds.map(([lang,seed],j)=>{
      const c=series[lang][m*2+Math.floor(j/2)], tally={}
      require(exactKeys(c,['model','word','turns']) && c.model===model.id && c.word===seed && array(c.turns,100))
      for (const row of c.turns) {
        require(exactKeys(row,['q','state','text']))
        reply(row.state,row.text)
        if (row.state==='stop') texts.push(row.text)
        tally[row.state]=(tally[row.state]??0)+1
      }
      chains.push([lang,seed,c.turns])
      return tally
    })
  }
  require(equal(record('reports/chains.json'),counts))
  stage='receipt index'
  require(exactKeys(receipts,keys) && Object.values(receipts).every(x=>typeof x==='string' && /^[a-f0-9]{64}$/.test(x)))
  const {unicode,spans}=boundaries(policy,copies,texts)
  stage='chain transitions'
  let cursor=0, missing=0
  for (const [lang,seed,turns] of chains) {
    let word=seed
    for (const {q,state,text} of turns) {
      require(q===prompt(lang,word) && (state==='missing')===(word===null))
      if (state==='missing') missing++
      const span=state==='stop' ? spans[cursor++] : null
      word=span ? [...text].slice(...span).join('') : null
    }
  }
  require(cursor===spans.length)
  const copyCounts=Object.values(totals).flatMap(t=>Object.values(t.all.arms))
  const sum=k=>copyCounts.reduce((n,c)=>n+c[k],0)
  console.log(JSON.stringify({ok:true,unicode,seed:files.includes('seed.txt'),copy:sum('rows'),
    stop:sum('stop'),missing:sum('missing'),withheld:sum('withheld'),length:sum('length'),error:sum('error'),
    chains:chains.length,turns:chains.length*100,chainStop:cursor,chainMissing:missing,receiptKeys:keys.length}))
}
try { main() } catch { console.error('Record check failed at '+stage); process.exitCode=1 }
