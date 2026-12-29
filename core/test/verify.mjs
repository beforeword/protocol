import {openBytes,openText,apply,project,originalBytes,undo,redo,reset,revert,serialize,
  deserialize,mapBoundary,TransformError,TRANSFORM} from "../dist/index.js";
const enc=new TextEncoder();
export async function hash(input){
  const b=typeof input==="string"?enc.encode(input):input;
  const bytes=await crypto.subtle.digest("SHA-256",b);
  return Array.from(new Uint8Array(bytes),v=>v.toString(16).padStart(2,"0")).join("");
}
export function steps(s){
  const n=s.record.cells.length,m=Math.floor(n/2);
  const out=[s];
  function push(next){out.push(next);s=next;}
  push(apply(s,{kind:"hide",from:0,to:1}));
  push(apply(s,{kind:"slot",from:m,to:m+1}));
  push(apply(s,{kind:"replace",from:n-1,to:n,value:"Я🌊e\u0301"}));
  push(apply(s,{kind:"insert",from:0,to:0,value:"A\r\n"}));
  push(apply(s,{kind:"insert",from:n,to:n,value:"🌘"}));
  push(revert(s,0,1));
  push(undo(s));push(redo(s));
  push(reset(s));push(undo(s));push(redo(s));
  return out;
}
export async function verify(rows,ref,update=()=>{}){
  if(rows.length!==ref.length || !rows.length)throw Error("reference count");
  const dom=typeof document!=="undefined";
  const totals={cases:0,bytes:0,cells:0,utf16:0,steps:0,segments:0,sessionChecks:0,
    restorations:0,bulkHidden:0,conflicts:0,domRanges:0,boundaryChecks:0};
  const results=[],locales=Object.create(null);
  for(const [i,row] of rows.entries()){
    const check=(ok,msg)=>{if(!ok)throw Error(msg+" / row "+i);};
    const b=enc.encode(row.text);
    const start=openBytes(b);
    const n=start.record.cells.length;
    check(n>=4 && start.record.source===row.text,"source");
    const states=steps(start),trace=[];
    const alt=steps(openText(row.text));
    const original=dom&&document.createTextNode(row.text);
    const range=dom&&document.createRange();
    for(const [step,s] of states.entries()){
      check(s.protocol===TRANSFORM && s.status==="RECORD_ONLY" && s.authority==="NONE" &&
            s.finalMeaningAllowed===false && s.record===start.record,"header");
      const p=project(s);
      const {text,spans}=p;
      check(p.authority==="NONE" && p.finalMeaningAllowed===false && p.status==="RECORD_ONLY","projection");
      trace.push({text,spans});
      check(JSON.stringify(p)===JSON.stringify(project(alt[step])),"repeat and adapter");
      const wire=serialize(s);
      const back=deserialize(wire);
      check(wire===serialize(back) && JSON.stringify(project(back))===JSON.stringify(p),"wire");
      totals.sessionChecks++;
      if (step===7)check(serialize(redo(back))===serialize(states[8]),"future");
      if (step===9 || step===11 || step===5){
        const bytes=originalBytes(back);
        check(bytes.length===b.length && bytes.every((x,k)=>b[k]===x),"restore");
        if(step!==5)check(text===row.text,"reset");
        totals.restorations++;
      }
      const shown=dom&&document.createTextNode(text);
      let a=0,v=0;
      for(const seg of spans){
        const x=seg.source,y=seg.view;
        check(a===x.from && v===y.from,"partition");
        a=x.to;v=y.to;
        for(const [axis,source,target] of [["source",x,y],["view",y,x]]){
          for(const k of ["from","to"]){
            const loc=mapBoundary(p,axis,source[k]);
            check(loc.min<=target[k] && loc.max>=target[k],"endpoint");
            totals.boundaryChecks++;
          }
        }
        if(dom){
          for(const [node,span,base] of [[original,x,row.text],[shown,y,text]]){
            range.setStart(node,span.utf16Start);
            range.setEnd(node,span.utf16End);
            check(range.toString()===base.slice(span.utf16Start,span.utf16End),"DOM range");
            totals.domRanges++;
          }
        }
        totals.segments++;
      }
      check(a===n && v===[...text].length,"complete");
      totals.steps++;
    }
    const saved=serialize(states[5]);let rejected;
    try{apply(states[5],{kind:"hide",from:0,to:n});}catch(e){rejected=e;}
    check(rejected instanceof TransformError && rejected.code==="OVERLAP" &&
          serialize(states[5])===saved && JSON.stringify(project(states[5]))===JSON.stringify(project(states[7])),"conflict");
    totals.conflicts++;
    const bulk=apply(start,...start.record.slots.map(slot=>({kind:"hide",...slot})));
    const empty=project(bulk);
    const at=mapBoundary(empty,"view",0);
    check(empty.text==="" && empty.spans.length===n && at.min===0 && at.max===n && !at.exact,"bulk");
    check(project(undo(bulk)).text===row.text && project(redo(undo(bulk))).text==="","bulk reverse");
    totals.bulkHidden+=n;
    const [inputSHA256,timelineSHA256]=await Promise.all([hash(b),hash(JSON.stringify(trace))]);
    const value={i,inputSHA256,timelineSHA256,bytes:b.length,utf16:row.text.length,cells:n};
    for(const [k,v] of Object.entries(value))check(ref[i][k]===v,k);
    results.push(value);
    const l=locales[row.locale??"und"]??={cases:0,bytes:0,utf16:0,cells:0,steps:0};
    for(const r of [l,totals]){
      r.cases++;r.cells+=n;r.utf16+=row.text.length;r.bytes+=b.length;
    }
    l.steps+=trace.length;
    if(i%20===19)update(i+1);
  }
  return {protocol:TRANSFORM,totals,locales,runSHA256:await hash(JSON.stringify(results)),passed:true};
}
