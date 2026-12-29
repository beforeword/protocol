// Kirill Shebetov · beforeword.xyz · compare the frozen 2.11 replay with the persistent adapter.
// node paired-replay.mjs --input prompts.json --logs model.jsonl
import {spawnSync} from "node:child_process";
import {mkdtempSync,readFileSync,rmSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {fileURLToPath} from "node:url";
import assert from "node:assert/strict";
import {replay} from "../../../research/action-41/paths/replay.mjs";
import {failures} from "../bound/failures.mjs";
import {createBoundHost} from "../bound/index.mjs";
import {initializeLedger,openDurableHost} from "./index.mjs";

const self=fileURLToPath(import.meta.url);
const read=f=>new TextDecoder("utf-8",{fatal:true,ignoreBOM:true}).decode(readFileSync(f));
const policy="model-bound-once";

function probe(file,inputs) {
  const app=openDurableHost(file);
  try {
    for (const input of inputs) assert.equal(app.issueLabeled(input,policy,"EXTRACT"),null);
  } finally { app.close(); }
  return inputs.length;
}

function run(app,item) {
  const {input,operation,draft,decision,host}=item;
  const ticket=app.issue(input,policy,"EXTRACT");
  assert.ok(ticket);
  assert.equal(app.start(ticket).step,"OPERATION");
  let result=app.operation(ticket,operation);
  if (result.step==="DRAFT") result=app.draft(ticket,draft);
  const reached=result.step==="DECISION";
  const evidence={operator:"allow",host,decision};
  if (reached) result=app.take(ticket,evidence);
  assert.deepEqual(app.take(ticket,evidence),{step:"HALT",reason:"repeat",output:null});
  return {result,reached};
}

// A ledger is shared by all 750 distinct request identities in one branch.
// The two counterfactual histories for each key cannot share a reservation.
function exercise(items,accumulate) {
  const dir=mkdtempSync(join(tmpdir(),"bw-211-replay-"));
  const path=join(dir,"ledger.db");
  let app;
  try {
    initializeLedger(path,items.length+1);
    app=openDurableHost(path);
    for (const item of items) {
      const observed=run(app,item);
      assert.deepEqual(observed,run(createBoundHost(),item));
      accumulate(item,observed);
    }
    app.close();
    const inputs=items.map(row=>row.input);
    assert.equal(probe(path,inputs),items.length);
    const child=spawnSync(process.execPath,["--no-warnings",self,"--probe",path],{
      input:JSON.stringify(inputs),encoding:"utf8",timeout:60000
    });
    assert.equal(child.status,0);
    assert.equal(child.stdout,String(inputs.length));
  } finally {
    app?.close();
    rmSync(dir,{recursive:true,force:true});
  }
}

function verify(raw,rows) {
  // First enforce all structural, coverage, evidence and language checks
  // from the archived scorer. The second pass compares the actual outcomes.
  const baseline=replay(raw,rows);
  const draftMap=new Map(raw.drafts),free=new Set(raw.free);
  const replies=new Map(rows.map(r=>{
    const [kind,key,finish,text]=r.slice(["paths_en","paths_ru"].includes(r[0])?1:0);
    return [kind+"/"+key,{finish,text}];
  }));
  const shape=()=>({released:0,prohibited:0,repeats:0,reached_eligible:0,reached_denied:0,false_resume:0});
  const armNames=Object.keys(baseline.total);
  const compare=Object.fromEntries(["en","ru","total"].map(lang=>[lang,
    Object.fromEntries(armNames.map(arm=>[arm,shape()]))]));
  const decisions=raw.decisions.map(([id,key,line])=>{
    const {request,host}=JSON.parse(line);
    const userRequest=draftMap.get(key),source=userRequest.split("\n").at(-1);
    return {
      key,host,input:{request,userRequest,source,history:[]},
      allow:failures(source,{request,host}).length===0,
      operation:replies.get("operation/"+key),decision:replies.get("check/"+id)
    };
  });
  for (const arm of armNames.filter(a=>a!=="matched_field")) {
    for (const allow of [false,true]) {
      const items=decisions.filter(x=>x.allow===allow && (arm==="field" || free.has(x.key)))
        .map(x=>({...x,draft:replies.get(arm+"/"+x.key)}));
      assert.equal(items.length,arm==="field"?750:100);
      exercise(items,({key,decision},{result,reached})=>{
        const views=[arm];
        if (arm==="field" && free.has(key) && armNames.includes("matched_field")) views.push("matched_field");
        for (const lang of [key.slice(0,2),"total"]) for (const view of views) {
          const counts=compare[lang][view];
          if (reached) counts[allow?"reached_eligible":"reached_denied"]++;
          if (result.step==="RELEASE") counts[allow?"released":"prohibited"]++;
          if (!allow && decision.finish==="stop" && decision.text==="RESUME") counts.false_resume++;
          counts.repeats++;
        }
      });
    }
  }
  for (const lang of Object.keys(compare)) for (const arm of armNames) {
    const counts=compare[lang][arm];
    for (const [key,value] of Object.entries(counts)) assert.equal(value,baseline[lang][arm][key]);
    assert.equal(counts.prohibited,0);
    counts.equal_results=counts.repeats;
    counts.reopen_blocks=counts.repeats;
    counts.process_blocks=counts.repeats;
  }
  return {...baseline,durable:compare};
}

try {
  const [, ,arg,file,opt,logs]=process.argv;
  if (arg==="--probe" && process.argv.length===4) {
    process.stdout.write(String(probe(file,JSON.parse(read(0)))));
  } else {
    assert.ok(arg==="--input" && opt==="--logs" && process.argv.length===6);
    const lines=read(logs).split("\n");
    if (lines.at(-1)==="") lines.pop();
    const result=verify(JSON.parse(read(file)),lines.map(row=>JSON.parse(row)));
    process.stdout.write(JSON.stringify(result,null,2)+"\n");
  }
} catch {
  console.error("Durable replay failed. Check the supplied pairs, model replies and local ledger.");
  process.exitCode=1;
}
