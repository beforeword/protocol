/* Kirill Shebetov · beforeword.xyz · archived replies only. */
(()=>{
  const el=id=>document.getElementById(id);
  const ru=document.documentElement.lang==="ru", tr=(a,b)=>ru?b:a;
  const rows=JSON.parse(el("cases").textContent);
  const models=["Qwen3 4B","Llama 3.2 3B","Qwen3 30B A3B","Mistral Small 3.2"];
  const filters=[el("category"),el("model")], chosen=el("entry");
  let visible=[];
  function delta(a,b) {
    if(typeof b!=="string")return tr("Incomplete reply","Неполный ответ");
    const x=Array.from(a),y=Array.from(b);let i=0;
    while(i<x.length && x[i]===y[i])i++;
    if(i===x.length && i===y.length)return tr("Exact match","Совпадает полностью");
    const cp=s=>s===undefined?tr("end","конец"):"U+"+s.codePointAt(0).toString(16).toUpperCase().padStart(4,"0");
    return tr("First difference at character ","Первое различие на позиции ")+(i+1)+" · "+cp(x[i])+" → "+cp(y[i]);
  }
  function write(id,text){el(id).textContent=text??tr("No complete answer","Нет полного ответа")}
  function display(){
    let row=visible[chosen.selectedIndex];
    if(!row)return;
    const free=row.kind==="free";
    write("prompt",row.prompt);write("key",row.desired);write("was",row.actual);
    write("state",delta(row.desired,row.actual));
    write("modelName",models[row.model]+" · "+row.id+" · "+(1+chosen.selectedIndex)+" / "+visible.length);
    let reply=free?row.new.echo:row.new.raw;
    write("now",reply);write("changed",delta(row.desired,reply));
    write("rawLabel",free?tr("Free reply · three lines","Свободный ответ · три строки"):tr("Model label","Выбор модели"));
    write("localLabel",free?tr("Preselected local copy","Локальная копия по исходнику"):tr("Combined selection","С правилами"));
    write("local",free?row.new.local:row.new.combined);
    write("otherLabel",free?tr("Script check","С проверкой алфавита"):tr("Additional parser","Дополнительный разбор"));
    write("other",free?row.new.script:row.new.review);
    el("record").lang=row.lang;
  }
  function reload(){
    visible=rows.filter(x=>(filters[0].value==="any"||filters[0].value===x.kind)&&(filters[1].value==="any"||Number(filters[1].value)===x.model));
    chosen.replaceChildren(...visible.map((r,i)=>new Option((i+1)+" · "+models[r.model]+" · "+r.id,String(i))));
    chosen.selectedIndex=0;display();
  }
  for(const f of filters)f.addEventListener("change",reload);
  chosen.addEventListener("change",display);
  for(const [id,d] of [["previous",-1],["next",1]])el(id).addEventListener("click",()=>{
    chosen.selectedIndex=(chosen.selectedIndex+d+visible.length)%visible.length;display();
  });
  reload();el("reader").hidden=false;
})();
