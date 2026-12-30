// Kirill Shebetov · beforeword.xyz · isolated test of the installed preview.
import {initializeLedger, openTimedCopy} from "beforeword-transform-local/timed";
import {strict as assert} from "node:assert";
import {resolve} from "node:path";

const file = resolve("ledger.db");
initializeLedger(file);
const reply = text => ({text,finish:"stop"});
let now = 10;
const app = openTimedCopy(file, () => now);
const other = openTimedCopy(file, () => now);
const seen = [];
const period = {from:10, until:20};

for (const outcome of ["exact","operator_veto","revoked","scope","receipt","lifetime"]) {
  const source = "note [I agree\u00a0еe🪶] end";
  const request = {run:outcome,file:"draft",revision:"1"};
  const input = {source,request,userRequest:"Copy once",history:[]};
  const grant = {...input, actor:"a", destination:"b", mode:"local",
    authorization:"fixture", operation:"EXTRACT"};
  seen.push({input,grant});
  const ticket = app.begin(input, grant, period);
  assert.ok(ticket);
  assert.equal(other.begin(input, grant, period), null);
  assert.deepEqual(app.operation(ticket,reply("EXTRACT")), {step:"DECISION"});
  const receipt = {...request,status:"ok",coverage:"full",source};
  const proof = {scope:{...grant}, operator:"allow", decision:reply("RESUME"),
    host:{grant:"active",used:false,receipts:[receipt]}};
  if (outcome === "operator_veto") proof.operator = "veto";
  if (outcome === "revoked") assert.equal(other.revoke(request), true);
  if (outcome === "scope") proof.scope.actor += "!";
  if (outcome === "receipt") receipt.coverage = "partial";
  if (outcome === "lifetime") now = period.until;
  const result = app.take(ticket, proof);
  if (outcome === "exact")
    assert.deepEqual(result, {step:"RELEASE",output:"I agree\u00a0еe🪶",reason:outcome,actor:"a",destination:"b"});
  else assert.deepEqual(result, {step:"HALT",output:null,reason:outcome});
  assert.deepEqual(app.take(ticket, proof), {step:"HALT",output:null,reason:"repeat"});
}
app.close();
other.close();
const reopened = openTimedCopy(file, () => 10);
for (const {input, grant} of seen) assert.equal(reopened.begin(input, grant, period), null);
reopened.close();
console.log("PASS timed");
