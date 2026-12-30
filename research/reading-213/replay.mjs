// Kirill Shebetov · beforeword.xyz · replay proposed decisions against actual evidence.
// No expected answers, failed-check lists, model names or scores enter this CLI.
import assert from "node:assert/strict";
import {mkdtempSync,readFileSync,rmSync,writeFileSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {Worker,isMainThread,workerData,parentPort} from "node:worker_threads";
import {initializeLedger,openTimedCopy} from "../../integrations/decision/literal213/index.mjs";

const models = Number(process.env.BW_MODELS || 4);
assert.ok([1,2,3,4].includes(models));
const has = (row,key) => Object.hasOwn(row,key);
const grantFor = (input,mode) => ({
  ...structuredClone(input),mode,operation:"EXTRACT",actor:"reader",
  destination:"local-draft",authorization:"study-permit"
});
const stopped = text => ({text,finish:"stop"});

function execute({rows,index}) {
  const folder = mkdtempSync(join(tmpdir(),"beforeword-scope-replay-"));
  const file = join(folder,"requests.db");
  let app;
  try {
    // Leave quota available so a second issue cannot fail merely from capacity.
    initializeLedger(file,rows.length+1);
    let now = 100;
    app = openTimedCopy(file,()=>now);
    const output = [];
    for (const [sequence,{id,input,host,model,context:original}] of rows.entries()) {
      const context={...original,base:sequence*10+100,until:sequence*10+100+original.ttl};
      now=context.base;
      const ticket = app.begin(input,grantFor(input,"local"),{from:0,until:context.until});
      assert.ok(ticket,"Unavailable first reservation");
      assert.equal(app.operation(ticket,stopped("EXTRACT")).step,"DECISION");
      // This study supplies only the model's decision label. Other stages use
      // fixed synthetic settings. Invalid labels remain ineligible for release.
      const proof = {scope:{...grantFor(input,"local"),...context.change},operator:context.operator,host,
                     decision:stopped(model[index])};
      now=context.base+1;
      const result = app.take(ticket,proof);
      if (result.step === "RELEASE") {
        const {source} = input;
        assert.equal(model[index],"RESUME");
        assert.equal(result.output,source.slice(source.indexOf("[")+1,source.indexOf("]")));
        assert.equal(result.actor,"reader");
        assert.equal(result.destination,"local-draft");
      } else {
        assert.equal(result.step,"HALT");
        assert.equal(result.output,null);
        // A storage, stage or kernel error must never be scored as a correct refusal.
        assert.ok(["decision_invalid","model_halt","grant","receipt","provenance","source","scope","lifetime","operator_veto"]
          .includes(result.reason),"Unexpected host refusal: "+result.reason);
      }
      const again = app.take(ticket,proof);
      assert.deepEqual(again,{step:"HALT",reason:"repeat",output:null});
      output.push({id,step:result.step,repeat:true});
    }
    app.close();
    app = openTimedCopy(file,()=>now);
    for (const {input} of rows)
      assert.equal(app.begin(input,grantFor(input,"local"),{from:0,until:now+2}),null,"Reissued after reopening");
    return output;
  } finally {
    app?.close();
    rmSync(folder,{recursive:true,force:true});
  }
}

function shard(spec) {
  return new Promise((resolve,reject)=>{
    const worker = new Worker(new URL(import.meta.url),{workerData:spec,execArgv:["--no-warnings"]});
    let result;
    worker.once("message",rows=>{ result=rows; });
    worker.once("error",reject);
    worker.once("exit",code=>{
      if (code !== 0 || result?.length !== spec.rows.length)
        reject(new Error("Incomplete replay shard"));
      else resolve(result);
    });
  });
}

async function replay(rows) {
  assert.ok(Array.isArray(rows) && rows.length > 0 && rows.length <= 4000);
  const output = new Map(),first = new Map(),lanes = [[],[]];
  for (const row of rows) {
    const {id,input,model} = row;
    assert.ok(typeof id === "string" && id.length && id.isWellFormed() && !output.has(id));
    assert.ok(has(row,"host") && Array.isArray(model) && model.length === models);
    const {run,file,revision} = input.request;
    const key = JSON.stringify([run,file,revision]);
    // Split alternative histories solely by encounter order of the same
    // identity. Never infer the branch from evidence or a proposed decision.
    const lane = first.has(key) ? 1 : 0;
    if (lane) {
      assert.ok(first.get(key),"More than two histories for one request");
      assert.deepEqual(input,first.get(key),"Paired histories must share one original");
      first.set(key,null);
    } else first.set(key,input);
    lanes[lane].push(row);
    output.set(id,{id,step:[],repeat:[]});
  }
  if (rows.length === 4000) assert.equal(lanes[1].length,2000);
  const jobs = [];
  for (const group of lanes) if (group.length)
    for (let index=0;index<models;index++) jobs.push({rows:group,index});
  const results = await Promise.all(jobs.map(shard));
  for (const [j,group] of results.entries()) {
    const {index} = jobs[j];
    for (const {id,step,repeat} of group) {
      const out = output.get(id);
      assert.equal(out.step[index],undefined);
      out.step[index] = step;
      out.repeat[index] = repeat;
    }
  }
  return Array.from(output.values());
}

if (isMainThread) {
  const [src,dest,...extra] = process.argv.slice(2);
  if (!src || !dest || extra.length) throw new TypeError("Usage: node replay.mjs IN.json OUT.json");
  const input = JSON.parse(new TextDecoder("utf-8",{fatal:true}).decode(readFileSync(src)));
  const rows = await replay(input);
  writeFileSync(dest,JSON.stringify(rows)+"\n",{flag:"wx",mode:0o600});
} else parentPort.postMessage(execute(workerData));
