// Kirill Shebetov · beforeword.xyz · no network or model calls.
import assert from "node:assert/strict";
import {createHash,randomBytes} from "node:crypto";
import {realpathSync,mkdtempSync,readFileSync,writeFileSync,rmSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {Worker,isMainThread,parentPort,workerData} from "node:worker_threads";
import {initializeLedger,openProposalCopy} from "./index.mjs";
import {cases,pairs} from "./histories.mjs";

const read = name => readFileSync(new URL(name,import.meta.url));
const format = doc => JSON.stringify(doc,null,2)+"\n";
const hash = bytes => createHash("sha256").update(bytes).digest("hex");
const operation = Object.freeze({finish:"stop",text:"EXTRACT"});

function commit(seed) {
  const dependencies = ["index.mjs","comparison.mjs","histories.mjs","verify.mjs",
    "../literal214/histories.mjs","../literal214/index.mjs","../literal214/lock.json"];
  const list = createHash("sha256"), ids = new Set();
  for (const pair of cases(seed)) {
    const {valid,changed} = pair;
    assert.equal(valid.input.request.run,changed.input.request.run);
    ids.add(valid.input.request.run);
    assert.notDeepEqual(valid,changed);
    const {hex,start,end} = valid.witness;
    assert.ok(Buffer.from(hex,"hex").subarray(start,end).equals(Buffer.from(valid.pick)));
    list.update(JSON.stringify(pair)+"\n");
  }
  assert.equal(ids.size,pairs);
  // Check the pinned inherited implementation files, including WASM.
  const previous = JSON.parse(read("../literal214/lock.json"));
  const base = realpathSync(new URL("../literal214/",import.meta.url));
  for (const [name,digest] of Object.entries(previous.files_sha256))
    assert.equal(hash(readFileSync(join(base,name))),digest,name);
  return {suite:"beforeword-literal215-v1",seed,pairs,cases_sha256:list.digest("hex"),
    files_sha256:Object.fromEntries(dependencies.map(f=>[f,hash(read(f))]))};
}
function witness(item) {
  if (!item) return null;
  const {hex,...info} = item;
  return {...info,bytes:Buffer.from(hex,"hex")};
}
function issue(app,r) {
  return app.begin(r.input,{path:r.path,scope:r.grant},r.period,witness(r.witness));
}
function withdraw(app,ticket,r) {
  const args = [ticket,{path:r.confirmed,proof:r.proof},witness(r.live),witness(r.receipt)];
  if (Object.hasOwn(r,"proposal")) args.push(r.proposal);
  return app.take(...args);
}
function replay({file,branch,rows}) {
  initializeLedger(file,rows.length+1);
  let now = 0;
  const app = openProposalCopy(file,()=>now), peer = openProposalCopy(file,()=>now);
  const outcomes=[];
  try {
    for (const [family,r] of rows) {
      now = r.period.from;
      const ticket = issue(app,r);
      assert.ok(ticket,family);
      assert.deepEqual(app.operation(ticket,operation),{step:"DECISION"});
      if (r.revoke) assert.equal(peer.revoke(r.input.request),true);
      now = r.at;
      const result = withdraw(app,ticket,r);
      assert.ok(Object.isFrozen(result));
      if (branch === "valid") {
        assert.deepEqual(result,{step:"RELEASE",output:r.pick,reason:"exact",
          actor:"reader",destination:"local-draft",origin:"source",path:r.path},family);
        const {hex,start,end}=r.witness;
        assert.ok(Buffer.from(result.output).equals(Buffer.from(hex,"hex").subarray(start,end)));
      } else {
        assert.deepEqual(result,{step:"HALT",output:null,reason:result.reason},family);
        assert.ok(!["ticket","repeat","storage","stage","core"].includes(result.reason),family);
      }
      assert.deepEqual(withdraw(app,ticket,r),{step:"HALT",output:null,reason:"repeat"});
      outcomes.push([family,r.input.request.run,r.lang,r.path,result.step,result.reason]);
    }
  } finally {peer.close();app.close();}
  now = 50_000_000;
  const again = openProposalCopy(file,()=>now);
  try {
    for (const [,r] of rows) {
      // Use valid, fresh evidence and try to switch paths under the same ID.
      r.period = {from:now,until:now+100};
      r.path = r.path === "checked" ? "source" : "checked";
      assert.equal(issue(again,r),null);
    }
    const marker = rows[0][1];
    marker.input.request.run = marker.grant.request.run = "fresh-"+marker.id;
    const one = issue(again,marker);
    assert.ok(one); // Same ledger and fresh period, capacity available.
    assert.ok(again.cancel(one));
  } finally {again.close();}
  return outcomes;
}
function run(args) {
  return new Promise((resolve,reject)=>{
    let output;
    const w = new Worker(new URL(import.meta.url),{workerData:args});
    w.once("error",reject);
    w.once("message",rows=>{output=rows;});
    w.once("exit",code=>code||!output ? reject(Error("Incomplete replay")) : resolve(output));
  });
}
async function execute(mode) {
  if (mode === "--lock") {
    const data = commit(randomBytes(32).toString("hex"));
    writeFileSync(new URL("lock.json",import.meta.url),format(data),{flag:"wx"});
    console.log(hash(read("lock.json")));
    return;
  }
  const pilot = mode === "--pilot";
  assert.ok(!mode || pilot || mode === "--check");
  const lock = pilot ? commit("0".repeat(64)) : JSON.parse(read("lock.json"));
  if (!pilot) assert.deepEqual(commit(lock.seed),lock);
  const directory = mkdtempSync(join(tmpdir(),"bw215-"));
  const jobs = [];
  const branches=["valid","changed"], shards=4;
  try {
    const groups = Array.from({length:shards},()=>[]);
    const counts = new Map();
    for (const pair of cases(lock.seed)) {
      const n = counts.get(pair.family) ?? 0;
      counts.set(pair.family,n+1);
      if (pilot && n>=4) continue;
      groups[n%shards].push(pair);
    }
    const report = {suite:lock.suite,pilot,lock_sha256:pilot?null:hash(read("lock.json")),
      source:"synthetic local host",model_calls:0,branches:{},changes:{},halt_reasons:{}};
    for (const branch of branches) {
      for (let i=0;i<groups.length;i++) {
        const rows = groups[i].map(pair=>[pair.family,pair[branch]]);
        const file = join(directory,branch+i+".db");
        jobs.push(run({file,branch,rows}));
      }
    }
    const all = await Promise.all(jobs);
    for (const [index,branch] of branches.entries()) {
      const records = all.slice(index*shards,(index+1)*shards).flat();
      const stats = report.branches[branch] = {requests:records.length,RELEASE:0,HALT:0,
        languages:{en:0,ru:0},paths:{checked:0,source:0},
        repeated_ticket_blocked:records.length,reissue_after_reopen_blocked:records.length,
        outcomes_sha256:hash(JSON.stringify(records))};
      for (const [family,,lang,path,step,reason] of records) {
        stats[step]++;stats.languages[lang]++;stats.paths[path]++;
        if (branch === "changed") {
          report.changes[family]=(report.changes[family]??0)+1;
          report.halt_reasons[reason]=(report.halt_reasons[reason]??0)+1;
        }
      }
      assert.equal(stats.requests,pilot?168:pairs);
      assert.equal(stats.languages.en,stats.languages.ru);
      assert.equal(stats[branch==="valid"?"RELEASE":"HALT"],stats.requests);
    }
    assert.equal(Object.keys(report.changes).length,42);
    if (mode === "--check") assert.deepEqual(report,JSON.parse(read("summary.json")));
    process.stdout.write(format(report));
  } finally {
    await Promise.allSettled(jobs);
    rmSync(directory,{recursive:true,force:true});
  }
}
if (isMainThread) await execute(process.argv[2]);
else parentPort.postMessage(replay(workerData));
