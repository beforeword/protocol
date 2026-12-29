// Shared verification harness. No part of this file runs in the core module.
import {compactStructure,expandStructure,isCompactMap,beforeword,fromString,structureOnly,rangeOf,boundaryAt,restore,
        isRecordMap,isStructureMap,RecordError,PROTOCOL} from "../dist/index.js";
const encoder=new TextEncoder();
export async function sha256(bytes){
  const digest=await crypto.subtle.digest("SHA-256",bytes);
  return Array.from(new Uint8Array(digest),x=>x.toString(16).padStart(2,"0")).join("");
}
export async function verify(rows,expected,onProgress=()=>{}){
  if(!rows.length || rows.length!==expected.length)throw Error("input / reference size");
  const dom=typeof document!=="undefined";
  const totals={cases:0,bytes:0,utf16:0,cells:0,slots:0,edges:0,rejectedInteriors:0,domRanges:0};
  const locales=Object.create(null),checksums=[];
  for(const [i,row] of rows.entries()){
    const check=(ok,tag)=>{ if(!ok) throw Error(tag+" at index "+i); };
    const exp=expected[i], input=encoder.encode(row.text);
    const m=beforeword(input),s=structureOnly(input);
    const fm=JSON.stringify(m),fs=JSON.stringify(s);
    check(fm===JSON.stringify(beforeword(input)) && fs===JSON.stringify(structureOnly(input)),"repeat");
    check(fm===JSON.stringify(fromString(row.text)) && m.source===row.text,"adapter");
    check(isRecordMap(m) && !isRecordMap(s) && isStructureMap(s) && !isStructureMap(m),"maps");
    const compact=compactStructure(input),fc=JSON.stringify(compact);
    check(isCompactMap(compact) && fc===JSON.stringify(compactStructure(input)),"compact repeat");
    check(fs===JSON.stringify(expandStructure(JSON.parse(fc))),"compact expansion");
    const raw=restore(JSON.parse(fm));
    check(raw.length===input.length && input.every((b,j)=>raw[j]===b),"restore");
    const [inputSHA256,mapSHA256,structureSHA256,compactSHA256]=await Promise.all(
      [input,encoder.encode(fm),encoder.encode(fs),encoder.encode(fc)].map(sha256));
    const n=m.cells.length;
    const record={i,inputSHA256,mapSHA256,structureSHA256,bytes:raw.length,utf16:m.source.length,cells:n,compactSHA256};
    for(const [k,v] of Object.entries(record))check(v===exp[k],k);
    checksums.push(record);
    const textNode=dom && document.createTextNode(m.source);
    const range=dom && document.createRange();
    let bs=0,us=0;
    for(let k=0;k<=n;k++){
      const p=rangeOf(m,k,k);
      check(p.byteStart===bs && p.byteEnd===bs && p.utf16Start===us && p.utf16End===us,"edge");
      for(const map of [m,s]){
        check(boundaryAt(map,"byte",bs)===k && boundaryAt(map,"utf16",us)===k,"inverse");
      }
      totals.edges++;
      if(k===n)break;
      const c=m.cells[k], slot=m.slots[k], span=rangeOf(s,slot.from,slot.to);
      check(c.id===k && slot.from===k && slot.to===k+1 && c.byteStart===bs && c.utf16Start===us,"cell");
      check(span.byteStart===bs && span.utf16Start===us && span.byteEnd===c.byteEnd &&
            span.utf16End===c.utf16End && m.source.slice(us,c.utf16End)===c.value,"span");
      if(dom){
        range.setStart(textNode,us);range.setEnd(textNode,c.utf16End);
        check(range.toString()===c.value,"DOM Range");
        totals.domRanges++;
      }
      for(const [axis,a,b] of [["byte",bs,c.byteEnd],["utf16",us,c.utf16End]]){
        for(let z=a+1;z<b;z++){
          let err;
          try{boundaryAt(m,axis,z);}catch(e){err=e;}
          check(err instanceof RecordError && err.code==="NOT_BOUNDARY" && err.offset===z,"interior");
          totals.rejectedInteriors++;
        }
      }
      bs=c.byteEnd; us=c.utf16End;
    }
    check(bs===input.length && us===m.source.length,"end");
    const lang=row.locale??"und";
    const v=locales[lang]??={cases:0,bytes:0,utf16:0,cells:0};
    for(const o of [totals,v]){o.cases++;o.bytes+=bs;o.utf16+=us;o.cells+=n;}
    totals.slots+=m.slots.length;
    if(i%25===24)onProgress(i+1);
  }
  return {protocol:PROTOCOL,totals,locales,
    runSHA256:await sha256(encoder.encode(JSON.stringify(checksums))),passed:true};
}
