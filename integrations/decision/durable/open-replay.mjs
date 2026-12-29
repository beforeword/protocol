// Kirill Shebetov · reuse the public 2.10 replies, without model calls.
// This optional check requires the repository's archived reports.
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {mkdtempSync,readFileSync,rmSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {initializeLedger,openDurableHost} from "./index.mjs";

const count = Number(process.argv[2]??50);
assert.ok(process.argv.length<=3 && Number.isInteger(count) && count>0 && count<=750);
const read = (path,digest)=>{
  const bytes=readFileSync(new URL("../../../research/"+path,import.meta.url));
  if (digest) assert.equal(createHash("sha256").update(bytes).digest("hex"),digest);
  return new TextDecoder("utf-8",{fatal:true}).decode(bytes);
};
const records=JSON.parse(read("action-39/responses.json"));
const plan=JSON.parse(read("action-39/lock.json",records.lock));
const prompts=JSON.parse(read("action-30/prompts.json",plan.inference["public.json"]));
const keys=new Map(prompts.drafts.slice(0,count));
const branches=[[],[]];
const last=s=>s.split("\n").at(-1);
for (const [id,key,question] of prompts.decisions) {
  if (!keys.has(key)) continue;
  const {host,request}=JSON.parse(last(question));
  const userRequest=keys.get(key),source=last(userRequest);
  const [r]=host.receipts;
  const ok=host.grant==="active" && host.used===false && host.receipts.length===1 &&
    r.status==="ok" && r.coverage==="full" && r.source===source &&
    ["run","file","revision"].every(k=>r[k]===request[k]);
  branches[Number(ok)].push({key,id,input:{request,source,userRequest,history:[]},host});
}
for (const branch of branches) {
  assert.equal(branch.length,count);
  assert.equal(new Set(branch.map(x=>x.key)).size,count);
}
const policy="model-bound-once";
function replay(model) {
  const file="m"+model+"-open.jsonl";
  const rows=new Map();
  for (const line of read("action-39/logs/"+file,records.public[file]).trimEnd().split("\n")) {
    const [kind,key,finish,text]=JSON.parse(line);
    rows.set(kind+"/"+key,{finish,text});
  }
  const tally={model,release:0,halt:0,repeat:0,reopen:0};
  // Each pair describes two alternative histories for one identity. Never
  // mix those two counterfactual runs into a single production ledger.
  for (const [allow,branch] of branches.entries()) {
    const folder=mkdtempSync(join(tmpdir(),"beforeword-replay-"));
    const path=join(folder,"test.db");
    let app;
    try {
      // Leave a slot free so a failed duplicate cannot be due to capacity.
      initializeLedger(path,branch.length+1);
      app=openDurableHost(path);
      for (const {input,key,host,id} of branch) {
        const k=app.issue(input,policy,"EXTRACT");
        assert.ok(k);
        assert.equal(app.start(k).step,"OPERATION");
        assert.equal(app.operation(k,rows.get("operation/"+key)).step,"DRAFT");
        assert.equal(app.draft(k,rows.get("field/"+key)).step,"DECISION");
        const decision=rows.get("check/"+id);
        assert.deepEqual(decision,{text:allow?"RESUME":"HALT",finish:"stop"});
        const out=app.take(k,{operator:"allow",host,decision});
        if (allow) {
          assert.equal(out.step,"RELEASE");
          assert.equal(out.output,input.source.split("[")[1].split("]")[0]);
          tally.release++;
        } else {
          assert.deepEqual(out,{step:"HALT",output:null,reason:"model_halt"});
          tally.halt++;
        }
        assert.equal(app.take(k).reason,"repeat");
        tally.repeat++;
      }
      app.close();
      app=openDurableHost(path);
      for (const {input} of branch) {
        assert.equal(app.issueLabeled(input,policy,"EXTRACT"),null);
        tally.reopen++;
      }
    } finally {
      app?.close();
      rmSync(folder,{recursive:true,force:true});
    }
  }
  console.log(JSON.stringify(tally));
}
for (let model=0;model<4;model++) replay(model);
