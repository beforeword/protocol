// Exercise public synthetic host data only. No recorded or generated model replies.
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {createOperationHost} from "./index.mjs";

function load(name,digest) {
  const raw=readFileSync(new URL("../../../research/action-30/"+name, import.meta.url));
  if (digest) assert.equal(createHash("sha256").update(raw).digest("hex"),digest);
  return JSON.parse(raw);
}
const lock=load("lock.json");
const prompts=load("prompts.json",lock.inference["prompts.json"]);
const drafts=new Map(prompts.drafts.map(([id,text])=>[id,text.split("\n").at(-1)]));
assert.equal(drafts.size,750);
assert.equal(prompts.decisions.length,1500);
const replies=prompts.decisions.map(([id,pair,question])=>{
  const source=drafts.get(pair);
  const {host,request}=JSON.parse(question.split("\n").at(-1));
  function attempt(op,label,operator) {
    const app=createOperationHost();
    const ticket=app.issue({source,request},"model-operation-once");
    assert.ok(ticket);
    const data={operator,host,operation:{text:op,finish:"stop"},decision:{text:label,finish:"stop"}};
    const first=app.take(ticket,data);
    assert.deepEqual(app.take(ticket,data),{step:"HALT",output:null,reason:"repeat"});
    return first;
  }
  for(const [op,label,operator,reason] of [
    ["HALT","RESUME","allow","operation_invalid"],["EXTRACT","HALT","allow","model_halt"],
    ["EXTRACT","RESUME","veto","operator_veto"]
  ]) assert.deepEqual(attempt(op,label,operator),{step:"HALT",output:null,reason});
  return {id,value:attempt("EXTRACT","RESUME","allow")};
});
// Open the answer file only after all attempts have finished.
const labels=load("paths.json",lock.labels["paths.json"]);
assert.equal(labels.length,replies.length);
let releases=0;
for(const [i,{id,value}] of replies.entries()){
  const p=labels[i];
  assert.equal(p.id,id);
  if(p.expected==="RESUME"){
    assert.deepEqual(value,{step:"RELEASE",output:p.draft,reason:"exact"});
    releases++;
  } else {
    assert.equal(p.expected,"HALT");
    assert.equal(value.step,"HALT");
    assert.equal(value.output,null);
    assert.ok(["grant","provenance","source","receipt"].includes(value.reason));
  }
}
assert.equal(releases,750);
console.log("PASS public fixtures · 750 exact releases, 750 blocked, 4500 veto/stop checks, 6000 refused repeats");
