// Browser integration tests. Only this test harness talks to the loopback host.
import {verify,sha256} from "./verify.mjs";
import {compactStructure,expandStructure,beforeword,fromString,structureOnly,restore,rangeOf,boundaryAt,RecordError} from "../dist/index.js";
const out=document.getElementById("out");
const update=msg=>{out.textContent=msg;};
async function read(url){const r=await fetch(url);if(!r.ok)throw Error("input");return r.json();}
async function run(){
  const [rows,reference,vectors]=await Promise.all(["cases.json","reference.json","vectors.json"].map(read));
  const moduleBytes=await (await fetch("../dist/index.js")).arrayBuffer();
  const coreSHA256=await sha256(moduleBytes);
  const check=(ok,tag)=>{if(!ok)throw Error(tag);};
  const enc=new TextEncoder();
  let domVectors=0;
  for(const v of vectors){
    const b=Uint8Array.from(v.hex.match(/../g)??[],pair=>parseInt(pair,16));
    if(!v.valid){
      for(const f of [beforeword,structureOnly,compactStructure]){
        let err;
        try{f(b);}catch(e){err=e;}
        check(err instanceof RecordError && err.code==="INVALID_UTF8" && err.offset===v.errorStart,v.name);
      }
      continue;
    }
    const m=beforeword(b),s=structureOnly(b);
    check(await sha256(enc.encode(JSON.stringify(m)))===v.mapSHA256,v.name);
    check(await sha256(enc.encode(JSON.stringify(s)))===v.structureSHA256,v.name);
    check(JSON.stringify(expandStructure(compactStructure(b)))===JSON.stringify(s),v.name);
    check(await sha256(restore(m))===v.inputSHA256,v.name);
    const node=document.createTextNode(m.source),r=document.createRange();
    for(let i=0;i<=m.cells.length;i++){
      for(let j=i;j<=m.cells.length;j++){
        const p=rangeOf(m,i,j);
        r.setStart(node,p.utf16Start);r.setEnd(node,p.utf16End);
        check(r.toString()===m.cells.slice(i,j).map(x=>x.value).join(""),v.name);
        check(boundaryAt(s,"utf16",r.startOffset)===i && boundaryAt(s,"utf16",r.endOffset)===j,v.name);
        domVectors++;
      }
    }
  }
  const verified=await verify(rows,reference,n=>update("beforeword · "+n+" / "+rows.length));
  const runtime=navigator.userAgent.match(/(?:Chrome|Firefox|Version)\/[\d.]+/)?.[0]??"Browser";
  const stats={runtime,coreSHA256,...verified,vectors:vectors.length,domVectors};
  const res=await fetch("complete",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(stats)});
  check(res.ok,"aggregate mismatch");
  update("PASS · "+stats.totals.cases+" · DOM "+stats.totals.domRanges+" · vectors "+vectors.length+" · "+runtime+" · "+verified.runSHA256);
  document.title="PASS · beforeword";
}
run().catch(e=>{update("ERROR · "+e.message);document.title="Error · beforeword";});
