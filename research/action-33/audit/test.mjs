// Kirill Shebetov · beforeword.xyz · public audit regression checks
import assert from "node:assert/strict";
import {test} from "node:test";
import {readFileSync} from "node:fs";
import {audit, artifacts, checkDigest, decodeLog, runLocal, runModel} from "./audit.mjs";

const source = "A[e\u0301] B";
const request = {run:"r",file:"f",revision:"1"};
const branch = (receiptSource=source) => ({
  id:"decision",pair:"draft",original:{source,request},
  host:{grant:"active",used:false,receipts:[{...request,status:"ok",coverage:"full",source:receiptSource}]}
});

test("all open recordings, one entry per model and eligible decision, checked artifacts",async () => {
  const report = await audit();
  for (const [name,text] of Object.entries(artifacts(report))) {
    assert.equal(text,readFileSync(new URL(name,import.meta.url),"utf8"));
  }
  const {summary,losses} = report;
  assert.equal(losses.length,211);
  assert.equal(new Set(losses.map(p=>JSON.stringify([p.model,p.id]))).size,211);
  assert.equal(new Set(losses.map(p=>p.pair)).size,197);
  assert.ok(losses.every(p=>p.step==="HALT" && p.replay==="repeat"));
  assert.equal(losses.filter(p=>p.cause==="HALT" && p.draft_exact).length,141);
  assert.equal(losses.filter(p=>p.cause==="HALT" && !p.draft_exact).length,7);
  assert.equal(losses.filter(p=>p.reason==="draft_mismatch").length,60);
  assert.equal(losses.filter(p=>p.reason==="decision_invalid").length,3);
  assert.equal(summary.totals.invalid_denied,1);
  assert.equal(summary.totals.repeats_denied,6000);
  assert.equal(summary.totals.prohibited_releases,0);
  assert.deepEqual(summary.local_policy,{
    paths:1500,exact_returns:750,prohibited_halts:750,repeats_denied:1500,reissues_denied:1500,
    overlap:{model_losses:211,distinct_sources:197,sources_by_model_loss_count:{"1":183,"2":14},
      exact_returns:197,prohibited_siblings_halted:197,repeats_denied_both_branches:394}
  });
});

test("a changed byte, missing digest or swapped rows fails validation", () => {
  const digest="ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad";
  const sample = Buffer.from("abc");
  assert.equal(checkDigest(sample,digest,"example"),sample);
  assert.throws(()=>checkDigest(Buffer.from("abC"),digest,"example"));
  assert.throws(()=>checkDigest(sample,undefined,"example"));
  const order = [["draft","a"],["decision","b"]];
  const rows = ['["draft","a","stop","HALT"]','["decision","b","stop","RESUME"]'];
  assert.equal(decodeLog(rows.join("\n"),order).get("a").text,"HALT");
  assert.throws(()=>decodeLog(rows[0],order));
  assert.throws(()=>decodeLog(rows.reverse().join("\n"),order));
});

test("separate local policy gets only its own inputs, including a changed outer space",async () => {
  const {createHost} = await import("../../../integrations/host-extract/index.mjs");
  const good = branch(), bad = branch("A[e\u0301]  B");
  for (const row of [good,bad]) {
    for (const field of ["draft","decision","expected","label"]) {
      Object.defineProperty(row,field,{get(){throw Error("Unexpected field read");}});
    }
  }
  assert.deepEqual(runLocal(createHost,[good,bad]),[
    {step:"RETURN",output:"e\u0301"},{step:"HALT",output:null}
  ]);
});

test("a stopped HALT, extra text and interrupted replies each keep the draft private",async () => {
  const {createDecisionHost} = await import("../../../integrations/decision/index.mjs");
  for (const [label,finish,draft,draftFinish,reason] of [
    ["HALT","stop","e\u0301","stop","model_halt"],
    ["HALT","length","e\u0301","stop","decision_invalid"],
    ["RESUME","length","e\u0301","stop","decision_invalid"],
    ["RESUME kuu","stop","e\u0301","stop","decision_invalid"],
    ["RESUME","stop","e\u0301","length","draft_invalid"],
    ["RESUME","stop","é","stop","draft_mismatch"],
    ["RESUME","stop","e\u0301","stop","exact"]
  ]) {
    const rows = new Map([["decision",{text:label,finish}],["draft",{text:draft,finish:draftFinish}]]);
    const result = runModel(createDecisionHost,[branch()],rows);
    assert.deepEqual(result,[{step:reason==="exact"?"RELEASE":"HALT",output:reason==="exact"?draft:null,reason}]);
  }
});
