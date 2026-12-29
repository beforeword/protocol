const root=document.getElementById('try')
const t=(en,ru)=>root.lang==='ru'?ru:en
const el=k=>document.getElementById('lab-'+k)
const btn=el('next'), op=el('op'), source=el('source'), candidate=el('candidate')
const original='Archive [beforeword]  copy.'
const defaults={extract:['[',']'],wrap:['«','»'],replace:[' ','_'],count:[' '],reverse:[],upper:[]}
const mapping={extract:['left','right'],wrap:['left','right'],replace:['old','new'],count:['char'],upper:[],reverse:[]}
const labels={left:t('Left','Слева'),right:t('Right','Справа'),old:t('Find','Что заменить'),new:t('Replace with','На что'),char:t('Character','Знак')}
let current,session,fixed,mode,params,epoch=0
const encode=s=>{
  if(!scalarString(s))throw new Error(t('Invalid Unicode.','Некорректный Unicode.'))
  return new TextEncoder().encode(s)
}
const same=(a,b)=>a.length===b.length && a.every((x,i)=>x===b[i])
function report(message,error=false,target='status'){
  const p=el(target)
  p.textContent=message
  p.classList.toggle('lab-fail',error)
}
function center(element){
  element.focus({preventScroll:true})
  const box=element.getBoundingClientRect()
  if(box.top<150||box.bottom>innerHeight-70)element.scrollIntoView({block:'center'})
}
function stage(state,label,index){
  current=state
  btn.hidden=!label
  if(label)btn.textContent=label
  for(const [i,n] of [...root.querySelectorAll('.lab-trail span')].entries()){
    n.classList.toggle('lab-done',i<index)
    if(i===index)n.setAttribute('aria-current','step')
    else n.removeAttribute('aria-current')
  }
}
function show(key,record,data){
  const node=el(key)
  node.hidden=false
  node.querySelector('code').textContent=record.source || t('Empty string · 0 bytes','Пустая строка · 0 байтов')
  node.querySelector('span').textContent='UTF-8 · '+data.length+t(' bytes',' байт')+'  /  '+record.cells.length+t(' code points',' код. точек')
  node.querySelector('pre').textContent=Array.from(data,x=>x.toString(16).padStart(2,'0').toUpperCase()).join(' ')||'∅'
  el(key+'-save').onclick=()=>{
    const link=document.createElement('a')
    const url=URL.createObjectURL(new Blob([data],{type:'application/octet-stream'}))
    link.href=url
    link.download='beforeword-'+key+'.txt'
    link.click()
    setTimeout(()=>URL.revokeObjectURL(url),30000)
  }
}
function operations(){
  const keys=mapping[op.value]
  for(let i=0;i<2;i++){
    const k=i?'b':'a'
    el(k).parentNode.hidden=!keys[i]
    el(k+'-label').textContent=labels[keys[i]]||''
    el(k).value=defaults[op.value][i]||''
  }
  el('help').textContent=op.value==='extract'?t('Each delimiter must occur exactly once, left before right.','Каждый разделитель должен встретиться ровно один раз, левый раньше правого.'):
    keys.length?t('One Unicode code point per field. A space counts.','По одной кодовой точке в каждом поле. Пробел тоже считается.'):
    op.value==='reverse'?t('Combining marks reverse separately.','Комбинируемые знаки меняют позицию отдельно.'):t('Only a–z will change.','Изменятся только буквы a–z.')
}
function fileMode(key){
  const using=el(key+'-file').files.length>0
  el(key).disabled=using
  el(key+'-text').hidden=!using
  if(using&&key==='candidate')el('empty').checked=false
}
for(const key of ['source','candidate']){
  el(key+'-file').onchange=()=>fileMode(key)
  el(key+'-text').onclick=()=>{
    el(key+'-file').value=''
    fileMode(key)
    el(key).focus()
  }
}
async function read(key,max){
  const file=el(key+'-file').files[0]
  const tooLong=t('Too long. Maximum code points · ','Слишком длинная запись. Предел в кодовых точках · ')+max
  if(file?file.size>4*max:el(key).value.length>2*max)throw new Error(tooLong)
  const data=file?new Uint8Array(await file.arrayBuffer()):encode(el(key).value)
  let parsed
  try{parsed=beforeword(data)}catch{throw new Error(t('Invalid UTF-8 file.','В файле некорректный UTF-8.'))}
  if(parsed.cells.length>max)throw new Error(tooLong)
  return data
}
function reset(clear=false){
  epoch++
  session=fixed=mode=params=null
  if(clear){
    source.value=''
    el('source-file').value=''
    op.value='wrap'
  }
  for(const k of ['original','result']){
    const n=el(k)
    n.hidden=true
    n.querySelector('code').textContent=''
    n.querySelector('pre').textContent=''
    el(k+'-save').onclick=null
  }
  for(const k of ['compare','flags','test','operation'])el(k).hidden=true
  root.querySelectorAll('details').forEach(n=>n.open=false)
  el('input').hidden=false
  el('compare').querySelectorAll('input,button,textarea,select').forEach(n=>n.disabled=false)
  candidate.value=el('candidate-file').value=el('finish').value=''
  el('empty').checked=el('change').checked=false
  fileMode('source')
  fileMode('candidate')
  if(source.disabled)el('source-file').closest('details').open=true
  operations()
  report('')
  report('',false,'outcome')
  stage('new',t('Record · RECORD','Записать · RECORD'),0)
  btn.disabled=false
  el('restart').hidden=true
}
function closed(){
  session=null
  stage('closed',null,0)
  el('test').hidden=el('operation').hidden=true
  report(t('HALT · Request rejected. No result. Start again with the original.','HALT · Запрос отклонён. Результата нет. Начни заново с исходной строки.'),true)
  center(el('status'))
}
async function advance(){
  if(btn.disabled||btn.hidden)return
  const id=epoch
  btn.disabled=true
  let focus
  try{
    if(current==='new'){
      const data=await read('source',4096)
      if(id!==epoch)return
      const r=recordInput(data)
      fixed=restore(r.record)
      if(!same(data,fixed))throw Error('UTF-8')
      session=new ByteReading()
      el('input').hidden=true
      el('restart').hidden=el('flags').hidden=false
      show('original',r.record,fixed)
      el('meta').textContent=r.status+' · authority: '+r.authority+' · finalMeaningAllowed: '+r.finalMeaningAllowed
      report(t('The original is recorded. HALT will return its exact bytes.','Исходная строка записана. HALT вернёт её точные байты.'))
      stage('recorded',t('Keep an exact copy · HALT','Получить копию · HALT'),1)
      focus=el('original').querySelector('h3')
    }else if(current==='recorded'){
      const held=session.halt(fixed)
      if(!held.accepted||!same(fixed,held.output))return closed()
      report(t('HALT · All bytes match. No edit has been authorized.','HALT · Все байты совпали. Разрешения на правку пока нет.'))
      el('operation').hidden=false
      stage('held',t('Allow once','Разрешить один раз'),2)
      focus=op
    }else if(current==='held'){
      mode=op.value
      params=Object.freeze(Object.fromEntries(mapping[mode].map((name,i)=>[name,el(i?'b':'a').value])))
      uiCommands.add(params)
      try{command(beforeword(fixed).source,mode,params)}
      catch{report(el('help').textContent,true);focus=el('a');return}
      if(!session.grant(mode,params))return closed()
      el('operation').hidden=true
      el('test').hidden=false
      report(t('One use granted · ','Одно разрешение · ')+op.selectedOptions[0].textContent+' '+Object.values(params).map(v=>JSON.stringify(v)).join(' '))
      stage('granted',t('Check the request · RESUME','Сверить запрос · RESUME'),2)
    }else if(current==='granted'){
      const submitted=el('change').checked?Uint8Array.from([...fixed,32]):fixed
      if(!session.resume(submitted,mode,params).accepted)return closed()
      el('test').hidden=true
      report(t('RESUME · The source, operation and parameters match.','RESUME · Исходная строка, операция и параметры совпали.'))
      stage('resumed',t('Get the result · RETURN','Получить результат · RETURN'),3)
    }else if(current==='resumed'){
      const result=session.take()
      if(!result.accepted)return closed()
      show('result',result.record,result.output)
      stage('returned',null,4)
      el('compare').hidden=false
      report(t('RETURN · One operation completed. Permission spent. No external reply has been checked.','RETURN · Операция выполнена один раз. Разрешение использовано. Внешний ответ не проверялся.'))
      focus=el('result').querySelector('h3')
    }
  }catch(e){if(id===epoch)report(e.message,true)}
  finally{
    if(id===epoch){
      btn.disabled=false
      if(focus)center(focus)
      else if(!btn.hidden)center(btn)
    }
  }
}
async function release(){
  if(current!=='returned'||el('release').disabled)return
  const id=epoch
  el('release').disabled=true
  try{
    const reason=el('finish').value, empty=el('empty').checked
    if(!reason)throw Error(t('Supply the reported finish status first.','Укажи фактический статус завершения.'))
    const data=await read('candidate',4098)
    if(id!==epoch)return
    if((data.length===0)!==empty)throw Error(t('Enter a separate reply or confirm a received empty reply.','Введи отдельный ответ или отметь, что получен пустой ответ.'))
    const result=session.release(data,reason)
    current='ended'
    el('compare').querySelectorAll('input,button,textarea,select').forEach(n=>n.disabled=true)
    report(t('RETURN · Local result retained.','RETURN · Локальный результат сохранён.'))
    report(result.accepted?t('RELEASE · Exact byte match and reported stop. Nothing was sent.','RELEASE · Байты совпали, указан stop. Ничего не отправлено.'):
      t('HALT · Reply rejected. Check the bytes and finish status. This session is closed.','HALT · Ответ отклонён. Проверь байты и статус завершения. Сеанс закрыт.'),!result.accepted,'outcome')
    center(el('outcome'))
  }catch(e){if(id===epoch)report(e.message,true,'outcome')}
  finally{if(id===epoch&&current==='returned')el('release').disabled=false}
}
btn.onclick=advance
op.onchange=operations
el('release').onclick=release
el('clear').onclick=()=>{reset(true);center(source)}
el('restart').onclick=()=>{reset();center(source.disabled?el('source-file'):source)}
for(const [key,text,operation] of [['archive',original,'extract'],['unicode','e\u0301  é  🐚','reverse'],['quote',t('“You may edit this.”','«Разрешаю правку».'),'wrap']]){
  el(key).onclick=()=>{reset(true);source.value=text;op.value=operation;operations();center(source)}
}
source.oninput=()=>{if(op.value==='extract'&&source.value!==original)op.value='wrap';operations()}
window.addEventListener('pagehide',()=>reset(true))
reset()
el('board').hidden=false
