(()=>{
  'use strict';
  const panel=document.getElementById('learned-words');
  if(!panel)return;
  const el=name=>panel.querySelector('#lw-'+name);
  const input=el('text'), copy=el('copy'), glyphs=el('glyphs'), echo=el('echo');
  const repeat=el('repeat'), clear=el('clear'), limit=96;
  const segmenter=typeof Intl!=='undefined' && typeof Intl.Segmenter==='function'
    ? new Intl.Segmenter(panel.lang,{granularity:'grapheme'}) : null;

  function display(){
    const text=input.value;
    copy.textContent=text;
    echo.textContent='';
    el('again').hidden=true;
    repeat.setAttribute('aria-expanded','false');
    repeat.disabled=clear.disabled=el('view').hidden=!text;
    glyphs.textContent='';
    el('limit').hidden=true;
    el('unavailable').hidden=!text||!!segmenter;
    el('apart').hidden=glyphs.hidden=!segmenter;
    if(!text||!segmenter)return;
    const part=document.createDocumentFragment();
    let count=0;
    for(const {segment} of segmenter.segment(text)){
      if(count++===limit){
        el('limit').hidden=false;
        break;
      }
      const sign=document.createElement('span');
      sign.textContent=segment;
      if(segment==='\n')sign.className='lw-break';
      part.appendChild(sign);
    }
    glyphs.appendChild(part);
  }
  input.addEventListener('input',display);
  for(const sample of panel.querySelectorAll('button[data-lw-sample]')){
    sample.addEventListener('click',()=>{
      input.value=sample.dataset.lwSample;
      display();
    });
  }
  clear.addEventListener('click',()=>{
    input.value='';
    display();
    input.focus();
  });
  repeat.addEventListener('click',()=>{
    if(!input.value)return;
    echo.textContent='';
    for(let i=0;i<3;i++){
      const line=document.createElement('div');
      line.dir='auto';
      line.textContent=input.value;
      echo.appendChild(line);
    }
    el('again').hidden=false;
    repeat.setAttribute('aria-expanded','true');
    el('question').focus();
  });
  display();
  el('board').hidden=false;
})();
