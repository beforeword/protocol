const {JSDOM}=require('jsdom'),assert=require('node:assert/strict'),fs=require('node:fs')
async function test(prefix){
 const text=fs.readFileSync((process.argv[2]||__dirname+'/public')+'/'+prefix+'protocol/index.html','utf8')
 const dom=new JSDOM(text,{url:'https://beforeword.test/'+prefix+'protocol/#try',runScripts:'outside-only'})
 const w=dom.window,d=w.document,n=k=>d.getElementById('lab-'+k)
 const lab=d.getElementById('try')
 assert.equal(d.querySelectorAll('a[href="#try"]').length,2)
 assert.equal(lab.querySelectorAll('form,[name]').length,0)
 w.HTMLElement.prototype.scrollIntoView=()=>{}
 w.TextEncoder=TextEncoder
 let errors=[]
 w.addEventListener('error',e=>errors.push(e.message))
 const bundle=lab.nextElementSibling.textContent
 assert.ok(!/fetch\(|XMLHttpRequest|navigator\.|localStorage|innerHTML/.test(bundle))
 // Expose nothing in the site. In the isolated test realm the same bundle
 // runs 250 published sources across all six authorization branches.
 if(!prefix){
   const cases=fs.readFileSync(__dirname+'/../../research/reading-29/groups.json','utf8')
   const replay=`
     let count=0
     for(const g of ${cases})for(const path of ['same','changed','grant','quoted','renewed','spent']){
       const copy=encode(g.source),r=new ByteReading(),args=Object.freeze({...g.args})
       uiCommands.add(args)
       const held=r.halt(copy)
       if(!held.accepted||!same(held.output,copy))throw Error(g.id+' copy')
       if(path!=='quoted'&&!r.grant(g.op,args))throw Error(g.id+' grant')
       if(path==='renewed'||path==='spent'){
         if(!r.resume(copy,g.op,args).accepted||r.take().record.source!==g.expected)throw Error(g.id+' first edit')
         if(path==='renewed'&&!r.renew(g.op,args))throw Error(g.id+' renew')
       }
       const receipt=r.resume(path==='changed'?encode(g.changed):copy,g.op,args)
       const permitted=['same','grant','renewed'].includes(path)
       if(receipt.accepted!==permitted)throw Error(g.id+' '+path)
       if(permitted){
         const result=r.take()
         if(!result.accepted||!same(result.output,encode(g.expected)))throw Error(g.id+' result')
       }else if(receipt.output!==null||r.take().accepted)throw Error(g.id+' false release')
       count++
     }
     if(count!==1500)throw Error('missing branches')
   `
   w.eval(bundle.slice(0,bundle.lastIndexOf('})()'))+replay+'\n})()')
   console.log('Browser adapter · 1500/1500 local paths')
 }else w.eval(bundle)
 const next=async(k='next')=>{n(k).click();await new Promise(r=>setImmediate(r));assert.deepEqual(errors,[])}
 const value=k=>n(k).querySelector('code').textContent
 const run=async(input,operation,expected)=>{
  await next('clear')
  n('source').value=input
  await next()
  assert.equal(value('original'),input)
  assert.ok(n('meta').textContent.includes('RECORD_ONLY · authority: NONE · finalMeaningAllowed: false'))
  await next()
  assert.equal(n('operation').hidden,false)
  n('op').value=operation;n('op').dispatchEvent(new w.Event('change'))
  await next();await next();await next()
  assert.equal(n('result').hidden,false,n('status').textContent)
  if(expected!=='')assert.equal(value('result'),expected)
  else assert.equal(n('result').querySelector('pre').textContent,'∅')
  assert.equal(value('original'),input)
  assert.ok(n('next').hidden)
 }
 for(const vals of [
  ['Archive [beforeword]  copy.','extract','beforeword'],['[]','extract',''],['e\u0301  é 🪼','reverse','🪼 é  \u0301e'],
  ['  a   b ','count','6'],['  Привет 😀','replace','__Привет_😀'],['Привет aβz','upper','Привет AβZ'],
  ['<script>\n🐈\n','wrap','«<script>\n🐈\n»'],['а'.repeat(4096),'wrap','«'+'а'.repeat(4096)+'»']])await run(...vals)
 await run('[]','extract','')
 await next('release');assert.ok(!n('release').disabled)
 n('finish').value='stop';await next('release');assert.ok(!n('release').disabled)
 n('empty').checked=true;await next('release');assert.match(n('outcome').textContent,/RELEASE/)
 for(const [reply,reason,pattern]of [['abc','stop',/RELEASE/],['abc ','stop',/HALT/],['abc','length',/HALT/]]){
  await run('[abc]','extract','abc')
  n('candidate').value=reply;n('finish').value=reason
  await next('release')
  assert.match(n('outcome').textContent,pattern)
  assert.ok(n('release').disabled)
 }
 await next('restart');await next();await next();await next()
 n('change').checked=true;await next()
 assert.ok(n('result').hidden&&n('next').hidden)
 assert.match(n('status').textContent,/HALT/)
 await next('clear')
 n('source').value='x'.repeat(4097);await next()
 assert.ok(n('original').hidden);assert.match(n('status').textContent,/4096/)
 n('source').value='\uD800';await next();assert.ok(n('original').hidden)
 const raw='\uFEFFabc\r\n\u0000😀 '
 const bytes=new TextEncoder().encode(raw)
 const file=arr=>({size:arr.length,arrayBuffer:async()=>arr.buffer})
 Object.defineProperty(n('source-file'),'files',{configurable:true,value:[file(new Uint8Array([255]))]})
 await next();assert.ok(n('original').hidden);assert.match(n('status').textContent,/UTF-8/)
 Object.defineProperty(n('source-file'),'files',{configurable:true,value:[file(bytes)]})
 await next()
 assert.equal(value('original'),raw)
 assert.equal(n('original').querySelector('pre').textContent.split(' ').join(''),Buffer.from(bytes).toString('hex').toUpperCase())
 assert.equal(d.querySelectorAll('#try script').length,0)
 assert.equal(w.location.hash,'#try')
 console.log(prefix||'en/', 'OK')
 dom.window.close()
}
;(async()=>{await test('');await test('ru/')})().catch(e=>{console.error(e);process.exitCode=1})
