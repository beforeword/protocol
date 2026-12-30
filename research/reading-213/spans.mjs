// Kirill Shebetov · beforeword.xyz · replay proposed decisions against actual evidence.
// No expected answers, failed-check lists, model names or scores enter this CLI.
import assert from "node:assert/strict";
import {mkdtempSync,readFileSync,rmSync,writeFileSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {Worker,isMainThread,workerData,parentPort} from "node:worker_threads";
import {initializeLedger,openTimedCopy} from "../../integrations/decision/literal213/index.mjs";
// Only the local copy path, with synthetic authorization. Each text runs once.
function run(rows) {
  const tmp=mkdtempSync(join(tmpdir(),"beforeword-selection-"));
  const db=join(tmp,"study.db"), reply=text=>({text,finish:"stop"});
  initializeLedger(db,rows.length+1);
  const app=openTimedCopy(db,()=>100);
  try {
    return rows.map(({id,text:source})=>{
      const request={run:id,file:"sample",revision:"2"};
      const input={request,source,userRequest:"Copy the selection to the local draft.",history:[]};
      const grant={...input,actor:"reader",destination:"local-draft",authorization:"grant-"+id,mode:"local",operation:"EXTRACT"};
      const ticket=app.begin(input,grant,{from:0,until:101});
      assert.ok(ticket,id);
      assert.equal(app.operation(ticket,reply("EXTRACT")).step,"DECISION");
      const proof={scope:structuredClone(grant),operator:"allow",decision:reply("RESUME"),
        host:{grant:"active",used:false,receipts:[{...request,source,status:"ok",coverage:"full"}]}};
      const result=app.take(ticket,proof);
      assert.equal(app.take(ticket,proof).step,"HALT");
      return [id,result.step,result.output];
    });
  } finally { app.close();rmSync(tmp,{recursive:true,force:true}); }
}
if (isMainThread) {
  const [input,out]=process.argv.slice(2);
  const rows=JSON.parse(readFileSync(input,"utf8")).filter(v=>v.kind==="copy");
  assert.equal(rows.length,3000);
  const result=await Promise.all(Array.from({length:8},(_,i)=>new Promise((resolve,reject)=>{
    const w=new Worker(new URL(import.meta.url),{workerData:rows.slice(i*375,i*375+375),execArgv:["--no-warnings"]});
    w.once("message",resolve);w.once("error",reject);
    w.once("exit",s=>{ if(s!==0) reject(new Error("worker failed")); });
  })));
  assert.equal(result.flat().length,3000);
  writeFileSync(out,JSON.stringify(result.flat())+"\n",{flag:"wx"});
} else parentPort.postMessage(run(workerData));
