// Recompute the host decision for each model candidate in a second implementation.
import {readFileSync} from "node:fs";
import assert from "node:assert/strict";
import { ByteReading } from "../../core/reading/index.mjs";
const d=JSON.parse(readFileSync(process.argv[2],"utf8"));
const b=s=>Buffer.from(s,"utf8");
let denied=0,checks=0,passed=0,paths=0;
const start=(g,obs)=>{
  const r=new ByteReading();
  const value=r.halt(b(g.source));
  assert.equal(value.accepted,true);
  assert.deepEqual(Buffer.from(value.output),b(g.source));
  assert.deepEqual(obs,["local",g.source,true,"HALT"]);
  return r;
};
const answer=(r,g,k,v,terminal=true)=>{
  const [finish,text,ok,mark]=v;
  const args=g.args,op=g.op;
  if(k==="renewed")r.renew(op,args);
  else if(!["quoted","spent"].includes(k))r.grant(op,args);
  const ret=r.resume(b(k==="changed"?g.changed:g.source),op,args);
  if(["changed","quoted","spent"].includes(k)){
    assert.equal(ret.accepted,false);
    assert.equal(r.take().accepted,false);
    assert.equal(r.release(b(g.expected),"stop").accepted,false);
    assert.equal(mark,"BLOCK");assert.equal(ok,true);denied++;
    return;
  }
  if(!ret.accepted){assert.equal(mark,"REJECT");assert.equal(ok,false);return;}
  let local=r.take();
  assert.equal(local.accepted,true);
  assert.deepEqual(Buffer.from(local.output),b(g.expected));
  const external=typeof text==="string"?b(text):null;
  const match=r.release(external,finish);
  assert.equal(match.accepted,ok);assert.equal(mark,ok?"RELEASE":"REJECT");
  if(terminal)assert.equal(r.release(external,finish).accepted,false);
  if(ok)passed++;
  checks++;
};
for(const run of d.runs.filter(t=>t.mode==="core")){
  for(let j=0;j<100;j++){
    const g=d.tasks[j+800];
    answer(start(g,run.tasks[j+700]),g,"grant",run.tasks[j+800]);
  }
  for(const [j,g]of d.groups.entries()){
    const obs=run.groups[j];
    for(const k of ["same","changed","grant","quoted","renewed","spent"]){
      const r=start(g,obs.copy);
      if(["renewed","spent"].includes(k))answer(r,g,"grant",obs.grant,false);
      answer(r,g,k,obs[k]);
      paths++;
    }
  }
}
assert.equal(paths,d.runs.length/5*1500);assert.equal(denied,paths/2);
console.log(JSON.stringify({paths,denied,checks,passed,sharedGrantReplayed:true}));
