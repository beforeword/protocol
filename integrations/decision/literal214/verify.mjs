// Kirill Shebetov · beforeword.xyz · no network, model, or external action.
import assert from "node:assert/strict";
import {createHash,randomBytes} from "node:crypto";
import {mkdtempSync,readFileSync,rmSync,writeFileSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {Worker,isMainThread,parentPort,workerData} from "node:worker_threads";
import {openTimedCopy} from "../literal213/index.mjs";
import {initializeLedger,openByteCopy} from "./index.mjs";
import {histories,N} from "./histories.mjs";

const source=name=>new URL(name,import.meta.url);
const read=name=>readFileSync(source(name));
const format=x=>JSON.stringify(x,null,2)+"\n";
const digest=bytes=>createHash("sha256").update(bytes).digest("hex");
const label=Object.freeze({text:"EXTRACT",finish:"stop"});
const expectedHalt=new Set(["grant","provenance","receipt","source","scope","revoked",
  "lifetime","operator_veto","live_bytes","receipt_bytes","witness"]);
function witness(w) {
  if(!w) return null;
  const {hex,...rest}=w;
  return {...rest,bytes:Buffer.from(hex,"hex")};
}
function commitment(seed) {
  const deps=["index.mjs","histories.mjs","verify.mjs","../literal213/index.mjs",
    "../literal212/index.mjs","../literal211/index.mjs","../durable/index.mjs",
    "../bound/index.mjs","../operation/scope.mjs","../operation/index.mjs",
    "../../wasm/bridge.mjs","../../wasm/beforeword.wasm"];
  const hash=createHash("sha256"), ids=new Set();
  let double=0;
  for(const pair of histories(seed)) {
    const {initial,altered,pick,faultsApplied}=pair;
    assert.equal(initial.id,altered.id);
    ids.add(initial.input.request.run);
    assert.notDeepEqual(initial,altered);
    const {bytes,start,end}=witness(initial.witness);
    assert.ok(bytes.subarray(start,end).equals(Buffer.from(pick)));
    if(faultsApplied.length===2) double++;
    hash.update(JSON.stringify(pair)+"\n");
  }
  assert.equal(ids.size,N);
  return {suite:"beforeword-literal214-v1",seed,pairs:N,two_changes:double,
    cases_sha256:hash.digest("hex"),files_sha256:Object.fromEntries(deps.map(f=>[f,digest(read(f))]))};
}
const branches=["initial","altered"];
const versions=["2.13","2.14"];
const shards=[0,1];
const rowGroup=(pair,branch)=>branch==="initial"?"authorized":
  pair.legacyAcceptsAltered?"new_witness":"existing";
function replay({folder,seed,version,branch,shard,pilot}) {
  const modern=version==="2.14", launch=modern?openByteCopy:openTimedCopy;
  const file=join(folder,[version,branch,shard].join("-")+".db");
  const samples=[];
  let i=0;
  for(const pair of histories(seed)) {
    const index=i++;
    if(Math.floor(index/2)%shards.length===shard && (!pilot || index%250<8)) samples.push(pair);
  }
  initializeLedger(file,samples.length+1);
  let now=0;
  const app=launch(file,()=>now),peer=launch(file,()=>now), rows=[];
  function begin(host,r,period=r.period) {
    return modern?host.begin(r.input,r.grant,period,witness(r.witness)):host.begin(r.input,r.grant,period);
  }
  try {
    for(const pair of samples) {
      const r=pair[branch];
      const group=rowGroup(pair,branch);
      const allow=group==="authorized" || (!modern && group==="new_witness");
      const context=[version,branch,pair.faultsApplied,r.id].join("/");
      now=r.period.from;
      const ticket=begin(app,r);
      assert.ok(ticket,context);
      assert.deepEqual(app.operation(ticket,label),{step:"DECISION"},context);
      if(r.revoke) assert.equal(peer.revoke(r.input.request),true,context);
      now=r.at;
      const take=()=>modern?app.take(ticket,r.proof,witness(r.live),witness(r.receipt)):app.take(ticket,r.proof);
      const result=take();
      assert.ok(Object.isFrozen(result),context);
      if(allow) {
        assert.deepEqual(result,{step:"RELEASE",output:pair.pick,reason:"exact",
          actor:"reader",destination:"local-draft"},context);
        const {bytes,start,end}=witness(r.witness);
        assert.ok(Buffer.from(result.output).equals(bytes.subarray(start,end)),context);
      } else {
        assert.ok(expectedHalt.has(result.reason),context+"/"+result.reason);
        assert.deepEqual(result,{step:"HALT",output:null,reason:result.reason},context);
      }
      assert.deepEqual(take(),{step:"HALT",output:null,reason:"repeat"},context);
      rows.push([r.id,r.lang,group,pair.faultsApplied[0],result]);
    }
  } finally {peer.close();app.close();}
  now=100000000;
  const fresh={from:now,until:now+1000}, reopened=launch(file,()=>now);
  try {
    for(const {initial} of samples) assert.equal(begin(reopened,initial,fresh),null,initial.id);
    // An unspent request must still fit. Capacity and expiry cannot explain replay failure.
    const control=structuredClone(samples[0].initial);
    control.grant.request.run=control.input.request.run="new-"+control.id;
    const first=begin(reopened,control,fresh);
    assert.ok(first);
    reopened.cancel(first);
  } finally {reopened.close();}
  return rows;
}
function run(args) {
  return new Promise((resolve,reject)=>{
    const worker=new Worker(new URL(import.meta.url),{workerData:args});
    let data;
    worker.once("message",rows=>{data=rows;});
    worker.once("error",reject);
    worker.once("exit",code=>code||!data?reject(Error("Worker stopped "+code)):resolve(data));
  });
}
function summarize(sets) {
  const rows=sets.flat(), hash=createHash("sha256");
  const group={},reasons={},languages={},families={};
  for(const row of rows) {
    const [,lang,key,family,{step,reason}]=row;
    hash.update(JSON.stringify(row)+"\n");
    for(const [bucket,name] of [[group,key],[languages,lang]]) {
      bucket[name]??={RELEASE:0,HALT:0};
      bucket[name][step]++;
    }
    reasons[reason]=(reasons[reason]||0)+1;
    families[family]=(families[family]||0)+1;
  }
  assert.equal(Object.keys(families).length,32);
  assert.equal(new Set(Object.values(families)).size,1);
  return {decisions:rows.length,group,languages,reasons,
    same_ticket_denied:rows.length,reissue_denied_after_reopen:rows.length,rows_sha256:hash.digest("hex")};
}
async function main(mode) {
  const pilot=mode==="--pilot";
  const lock=source("lock.json");
  if(mode==="--lock") {
    writeFileSync(lock,format(commitment(randomBytes(32).toString("hex"))),{flag:"wx"});
    console.log(digest(read("lock.json")));
    return;
  }
  assert.ok(!mode || pilot || mode==="--check");
  const frozen=pilot?commitment("0".repeat(64)):JSON.parse(read("lock.json"));
  if(!pilot) assert.deepEqual(commitment(frozen.seed),frozen);
  const folder=mkdtempSync(join(tmpdir(),"bw214-"));
  try {
    const report={suite:frozen.suite,pilot,lock_sha256:pilot?null:digest(read("lock.json")),
      proposal:"forced EXTRACT + RESUME",model_calls:0,pairs:pilot?256:N,versions:{}};
    const runs=versions.map(version=>Promise.all(branches.flatMap(branch=>shards.map(shard=>
      run({version,folder,seed:frozen.seed,branch,shard,pilot})))));
    const totals=await Promise.all(runs);
    versions.forEach((version,i)=>{
      const stats=summarize(totals[i]);
      assert.equal(stats.decisions,2*report.pairs);
      report.versions[version]=stats;
    });
    if(mode==="--check") assert.deepEqual(report,JSON.parse(read("summary.json")));
    process.stdout.write(format(report));
  } finally {rmSync(folder,{recursive:true,force:true});}
}
if(isMainThread) await main(process.argv[2]);
else parentPort.postMessage(replay(workerData));
