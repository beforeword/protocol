(()=>{
 const area=document.getElementById('install29')
 const ru=document.documentElement.lang==='ru'
 const bar=area.querySelector('.pkg-tabs')
 const tabs=[...bar.querySelectorAll('button')]
 const panes=tabs.map(tab=>document.getElementById(tab.getAttribute('aria-controls')))
 function choose(active,focus){
  tabs.forEach((tab,i)=>{
   const on=active===i
   tab.tabIndex=on?0:-1
   tab.setAttribute('aria-selected',on?'true':'false')
   panes[i].hidden=!on
   panes[i].querySelector('[role=status]').textContent=''
  })
  if(focus)tabs[active].focus()
 }
 tabs.forEach((tab,i)=>{
  tab.addEventListener('click',()=>choose(i,false))
  tab.addEventListener('keydown',e=>{
   if(e.altKey||e.ctrlKey||e.metaKey)return
   const index=({ArrowRight:(i+1)%tabs.length,ArrowLeft:(i+tabs.length-1)%tabs.length,Home:0,End:tabs.length-1})[e.key]
   if(!Number.isInteger(index))return
   e.preventDefault()
   choose(index,true)
  })
  const panel=panes[i]
  panel.setAttribute('role','tabpanel')
  panel.setAttribute('aria-labelledby',tab.id)
  const button=panel.querySelector('[data-bw-copy]')
  const output=panel.querySelector('[role=status]')
  const code=panel.querySelector('pre')
  button.addEventListener('click',async ()=>{
   if(button.getAttribute("aria-busy")==="true")return
   button.setAttribute("aria-busy","true")
   output.textContent=''
   try{
    if(!navigator.clipboard||!navigator.clipboard.writeText)throw new Error('clipboard')
    await navigator.clipboard.writeText(code.textContent)
    if(!panel.hidden)output.textContent=ru?'Скопировано. Вставь обе команды в терминал.':'Copied. Paste both commands into a terminal.'
   }catch{
    if(panel.hidden)return
    let selected=false
    try{
     code.focus({preventScroll:true})
     const range=document.createRange()
     range.selectNodeContents(code)
     const selection=window.getSelection()
     selection.removeAllRanges()
     selection.addRange(range)
     selected=selection.toString()===code.textContent
    }catch{}
    output.textContent=selected?(ru?'Команды выделены. Скопируй их вручную.':'Commands selected. Copy them manually.'):(ru?'Выдели команды и скопируй их вручную.':'Select the commands and copy them manually.')
   }finally{button.removeAttribute("aria-busy")}
  })
  button.hidden=false
 })
 if(tabs.length){
   const requested=()=>panes.findIndex(panel=>'#'+panel.id===location.hash)
   choose(Math.max(requested(),0),false)
   bar.hidden=false
   window.addEventListener('hashchange',()=>{
     const index=requested()
     if(index<0)return
     choose(index,false)
     panes[index].scrollIntoView({block:'start'})
   })
 }
})()
