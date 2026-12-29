import {readFileSync as read,writeFileSync as save,mkdirSync,createWriteStream} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import {fromString,beforeword,compactStructure,structureOnly,restore} from './record.mjs'
const hash = a=>createHash('sha256').update(a).digest('hex')
const tally=text=>{const t=new Map;for(const a of text)t.set(a,(t.get(a)||0)+1);return [...t].sort(([a],[b])=>a.codePointAt(0)-b.codePointAt(0))}
function verify(text) {
 const bytes=Buffer.from(text),f=beforeword(bytes),c=compactStructure(bytes),s=structureOnly(bytes),q=fromString(text)
 assert.equal(f.status,'RECORD_ONLY');assert.equal(f.authority,'NONE');assert.equal(f.finalMeaningAllowed,false)
 assert.equal(f.source,text);assert.equal(q.source,text);assert.equal(Buffer.compare(bytes,restore(f)),0)
 let i=0,b=0,u=0
 for (const a of text) {
  const code=a.codePointAt(0),w=Buffer.byteLength(a),v=f.cells[i]
  assert.equal(v.value,a);assert.equal(v.codePoint,'U+'+code.toString(16).toUpperCase().padStart(4,'0'));assert.equal(q.cells[i].value,a)
  for(const cell of [v,s.cells[i],q.cells[i]]){
   assert.equal(cell.id,i);assert.equal(cell.byteStart,b);assert.equal(cell.byteEnd,b+w);assert.equal(cell.utf16Start,u);assert.equal(cell.utf16End,u+a.length)
  }
  assert.equal(f.slots[i].from,i);assert.equal(f.slots[i].to,i+1);assert.equal(+c.widths[i],w)
  i++;b+=w;u+=a.length
 }
 assert.equal(i,f.cells.length);assert.equal(i,c.widths.length);assert.equal(b,bytes.length);assert.equal(u,text.length)
 const array=Array.from(text),rev=array.reverse().join(''),inventory=tally(text)
 assert.deepEqual(inventory,tally(rev));assert.equal(Array.from(rev).reverse().join(''),text)
 return {sha256:hash(bytes),scalars:i,bytes:b,utf16:u,distinct:inventory.length,widths:c.widths,sortedCounts:inventory.map(([a,n])=>[a.codePointAt(0),n]),reverseSHA256:hash(rev)}
}
mkdirSync('replay',{recursive:true})
let totals={count:0,scalars:0,bytes:0,utf16:0,different:0},batches=[],cur=new Set
for(let wave=53;wave<=67;wave++){
 let raw=read(process.argv[2]+'/wave'+wave+'.json')
 let batch=JSON.parse(raw),rows=[],locales={},counts=0
 assert.equal(batch.length,1000)
 for(const [index,value] of batch.entries()) {
  const text=value.text
  const r=verify(text)
  for(const k of ['scalars','bytes','utf16'])totals[k]+=r[k]
  totals.count++;totals.different+=r.sha256!==r.reverseSHA256?1:0
  counts+=r.scalars;cur.add(r.sha256)
  locales[value.locale]=(locales[value.locale]||0)+1
  rows.push(JSON.stringify({wave,index,locale:value.locale,...r}))
 }
 save('replay/'+wave+'.jsonl',rows.join('\n')+'\n')
 batches.push({wave,sourceSHA256:hash(raw),tested:rows.length,scalars:counts,locales})
 console.log(wave,counts,rows.length)
}
save('replay/checks.json',JSON.stringify({node:process.version,core:hash(read('record.mjs')),totals,unique:cur.size,batches},null,2))
console.log(totals,cur.size)

