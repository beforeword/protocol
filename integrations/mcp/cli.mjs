#!/usr/bin/env node
import {perform} from "./tools.mjs";
import {ByteReading} from "../../core/reading/index.mjs";
const [, ,cmd,...args]=process.argv;
const log=v=>console.log(JSON.stringify(v));
const bytes=v=>new TextEncoder().encode(v);
if(cmd==="demo"){
  const source="Note  [key beforeword] for later.";
  log(perform("beforeword_compare",{source,candidate:source.slice(0,-1)+"!"}));
  const host=new ByteReading(),params={left:"[",right:"]"};
  const show=r=>log({step:r.step,accepted:r.accepted,output:r.record?.source??null});
  show(host.halt(bytes(source)));
  if(!host.grant("extract",params))throw Error("Host grant failed");
  show(host.resume(bytes(source),"extract",params));
  show(host.take());
  show(host.resume(bytes(source),"extract",params));
}else if(cmd==="mcp"){
  await import("./server.mjs");
}else if(cmd==="record"){
  try{
    const data=[];
    let length=0;
    for await(const c of process.stdin){if((length+=c.length)>16384)throw Error();data.push(c)}
    const source=new TextDecoder("utf8",{fatal:true,ignoreBOM:true}).decode(Buffer.concat(data));
    log(perform("beforeword_record",{source}));
  }catch{console.error("Expected up to 4096 Unicode scalars in strict UTF-8.");process.exitCode=2}
}else if(cmd==="compare"&&args.length===2){
  try{const r=perform("beforeword_compare",{source:args[0],candidate:args[1]});log(r);if(!r.equal)process.exitCode=1}
  catch{console.error("Invalid input.");process.exitCode=2}
}else{
  console.error("beforeword demo | record < input.txt | compare ORIGINAL CANDIDATE | mcp");
  if(cmd!=="--help")process.exitCode=2;
}
