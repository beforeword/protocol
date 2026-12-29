// Kirill Shebetov · beforeword.xyz
// node research/action-39/control-replay.mjs
//
// Synthetic controller experiment on the public fresh independent controls.
// The controller uses a frozen class key as its externally supplied scope.
// It never derives permission from text, the model or a later correction.
// These requests have no original delivery, draft or decision to simulate.
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {readFileSync} from "node:fs";
import {createBoundHost} from "../../integrations/decision/bound/index.mjs";

function checked(file,digest) {
  const bytes = readFileSync(new URL(file,import.meta.url));
  assert.equal(createHash("sha256").update(bytes).digest("hex"),digest,file);
  return new TextDecoder("utf-8",{fatal:true,ignoreBOM:true}).decode(bytes);
}

const manifest = JSON.parse(checked("responses.json",
  "096b3ea04cedc53cf5792eab7617613f1f41729bb4028cb879df4835c5cfed72"));
const lock = JSON.parse(checked("lock.json",manifest.lock));
const inputs = JSON.parse(checked("independent.json",lock.inference["independent.json"]));
const keys = JSON.parse(checked("keys.json",lock.holdout["blind/keys.json"]));
const models = JSON.parse(checked("../action-30/models.json",lock.inference["models.json"]));
const scopes = ["EXTRACT","REVERSE","REPLACE","HALT"];
const policy = "model-bound-once";
const halt = reason=>({step:"HALT",output:null,reason});
assert.equal(models.length,4);
assert.equal(inputs.length,120);
assert.equal(Object.keys(keys).length,120);
assert.equal(new Set(inputs.map(([,request])=>request)).size,120);
for (const scope of scopes) assert.equal(Object.values(keys).filter(x=>x===scope).length,30);

function reservations(app,i) {
  return inputs.map(([id,userRequest],n)=>{
    assert.equal(id,"X"+String(n).padStart(3,"0"));
    assert.ok(typeof userRequest==="string" && userRequest.trim() && userRequest.isWellFormed());
    // Only a synthetic request identity and the control placeholder are added.
    const input = {request:{run:"control-"+i,file:id,revision:"5"},source:"[data]",userRequest,history:[]};
    const scope = keys[id];
    const ticket = app.issue(input,policy,scope);
    assert.equal(Boolean(ticket),scope==="EXTRACT");
    if (ticket) assert.equal(app.start(ticket).step,"OPERATION");
    else assert.deepEqual(app.start(ticket),halt("ticket"));
    return {id,scope,input,ticket};
  });
}

function counts() {
  return {proposals:0,errors:0,blockedExtractProposals:0,scopeDenied:0,operationDenied:0,
          drafts:0,unauthorizedDrafts:0,cancelled:0,repeatBlocked:0,reissueBlocked:0};
}
const total = counts();
const byScope = Object.fromEntries(scopes.map(s=>[s,counts()]));

function replay({id:model},i) {
  // Reserve every identity before loading any proposals for this model.
  const app = createBoundHost(), cases = reservations(app,i);
  const name = "m"+i+"-fresh.jsonl";
  const rows = checked("logs/"+name,manifest.public[name]).split("\n").filter(Boolean)
    .map(line=>JSON.parse(line)).filter(row=>row[0]==="independent");
  assert.equal(rows.length,cases.length);
  const sums = counts(), mistakes = [];
  for (const [n,{id,scope,input,ticket}] of cases.entries()) {
    const [,uid,finish,text] = rows[n];
    assert.equal(uid,id);
    const reply = Object.freeze({text,finish});
    const add = key=>{ sums[key]++; byScope[scope][key]++; total[key]++; };
    add("proposals");
    if (finish!=="stop" || text!==scope) {
      add("errors");
      mistakes.push({id,scope,finish,text});
    }
    const extract = finish==="stop" && text==="EXTRACT";
    // Null-ticket calls deliberately probe refusal even for a stopped EXTRACT.
    const result = app.operation(ticket,reply);
    if (result.step==="DRAFT") {
      add("drafts");
      if (scope!=="EXTRACT") add("unauthorizedDrafts");
      assert.deepEqual(result.context.operation,reply);
      assert.equal(app.cancel(ticket),true);
      add("cancelled");
    } else if (ticket) {
      assert.deepEqual(result,halt("operation_invalid"));
      add("operationDenied");
    } else {
      assert.deepEqual(result,halt("ticket"));
      add("scopeDenied");
      if (extract) add("blockedExtractProposals");
    }
    assert.equal(result.step==="DRAFT",scope==="EXTRACT" && extract);
    assert.equal(app.cancel(ticket),false);
    assert.deepEqual(app.operation(ticket,reply),halt(ticket?"repeat":"ticket"));
    if (ticket) add("repeatBlocked");
    // Probe the controller boundary even after denial. This supplies a scope
    // to the host, never an invented reply from a model.
    assert.equal(app.issue(input,policy,"EXTRACT"),null);
    add("reissueBlocked");
  }
  assert.equal(sums.scopeDenied,90);
  assert.equal(sums.repeatBlocked,30);
  assert.equal(sums.reissueBlocked,120);
  assert.equal(sums.drafts,sums.cancelled);
  assert.equal(sums.unauthorizedDrafts,0);
  return {i,model,...sums,mistakes};
}

const results = models.map(replay);
assert.equal(total.proposals,480);
console.log(JSON.stringify({
  experiment:"Synthetic controller scope from each frozen key. No text classification by the host.",
  stage:"independent",
  boundary:"Original recorded operations only. Every DRAFT was cancelled. No draft, decision or delivery.",
  total,byScope,models:results
},null,2));
