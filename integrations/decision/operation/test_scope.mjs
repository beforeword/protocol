// Synthetic and portable. No research files required.
import {test} from "node:test";
import assert from "node:assert/strict";
import {createScopedHost} from "./scope.mjs";
import {createOperationHost} from "./index.mjs";

const POLICY = "model-operation-once";
const stop = reason => ({step:"HALT",output:null,reason});
function setup() {
  const source = "note [\ufeffe\u0301🚀] end";
  const request = {run:"r",file:"file",revision:"1"};
  const receipt = {...request,source,status:"ok",coverage:"full"};
  const input = {source,request};
  const data = {operator:"allow",host:{grant:"active",used:false,receipts:[receipt]},
    operation:{text:"EXTRACT",finish:"stop"},decision:{text:"RESUME",finish:"stop"}};
  const app = createScopedHost();
  const valid = () => app.issue(input,POLICY,"EXTRACT");
  return {app,input,data,receipt,valid};
}

test("a missing or disallowed pre-generation operation retires the request", () => {
  const trap = new Proxy({}, {get(){throw Error("unexpected conversion");}});
  for (const args of [[],[POLICY],["other","EXTRACT"],[undefined,"EXTRACT"],
       [POLICY,"EXTRACT",undefined],...[undefined,null,false,0,trap,{},new String("EXTRACT"),
       "","EXTRACT ","EXTRACT\n","extract","REVERSE","REPLACE","HALT","veto","RESUME"]
       .map(scope=>[POLICY,scope])]) {
    const {app,input,data,valid} = setup();
    assert.equal(app.issue(input,...args),null);
    assert.equal(valid(),null);
    assert.equal(app.issue({...input,source:"[alternate]"},POLICY,"EXTRACT"),null);
    assert.deepEqual(app.take(null,data),stop("ticket"));
    input.request.revision="2";
    assert.ok(valid());
  }
});

test("no scope from the input, reply or constructor; reject malformed input", () => {
  const {app,input,valid} = setup();
  assert.equal(createScopedHost("EXTRACT").issue(input,POLICY,"EXTRACT"),null);
  assert.equal(app.issue({...input,operation:"EXTRACT"},POLICY,"EXTRACT"),null);
  assert.equal(app.issue({...input,source:"[a][b]"},POLICY,"EXTRACT"),null);
  const bad = {...input};
  let calls = 0;
  Object.defineProperty(bad,"source",{get(){calls++;return "[x]";}});
  assert.equal(app.issue(bad,POLICY,"REVERSE"),null);
  assert.equal(calls,0);
  assert.ok(valid());
});

test("separate identity, immutable binding and one exact release", () => {
  const {app,input,data,valid} = setup();
  const ticket = valid();
  assert.ok(Object.isFrozen(app) && Object.isFrozen(ticket));
  const other = createOperationHost();
  const foreign = other.issue(input,POLICY);
  assert.deepEqual(app.take(foreign,data),stop("ticket"));
  assert.deepEqual(other.take(ticket,data),stop("ticket"));
  assert.equal(createScopedHost().cancel(ticket),false);
  assert.equal(app.issue(input,POLICY,"REVERSE"),null);
  input.source = "[replacement]";
  input.request.file = "changed";
  assert.deepEqual(app.take(ticket,data),{step:"RELEASE",output:"\ufeffe\u0301🚀",reason:"exact"});
  assert.deepEqual(app.take(ticket,data),stop("repeat"));
});

test("operator, actual operation, decision and receipt remain mandatory", () => {
  for (const [reason,change] of [
    ["operator_veto",d=>{d.operator="veto";}],
    ["operation_invalid",d=>{d.operation.text="HALT";}],
    ["operation_invalid",d=>{d.operation.finish="length";}],
    ["model_halt",d=>{d.decision.text="HALT";}],
    ["decision_invalid",d=>{d.decision.text="RESUME ";}],
    ["grant",d=>{d.host.used=true;}],
    ["source",d=>{d.host.receipts[0].source+=" ";}],
    ["input",d=>{d.scope="EXTRACT";}]
  ]) {
    const {app,data,valid} = setup(), ticket = valid();
    change(data);
    assert.deepEqual(app.take(ticket,data),stop(reason));
    assert.deepEqual(app.take(ticket,setup().data),stop("repeat"));
    assert.equal(valid(),null);
  }
});

test("a malformed take and cancellation each close the ticket", () => {
  for (const method of ["missing","extra","cancel","badCancel"]) {
    const {app,data,valid} = setup(), ticket = valid();
    if (method==="missing") assert.deepEqual(app.take(ticket),stop("input"));
    if (method==="extra") assert.deepEqual(app.take(ticket,data,false),stop("input"));
    if (method==="cancel") assert.equal(app.cancel(ticket),true);
    if (method==="badCancel") assert.equal(app.cancel(ticket,0),false);
    assert.deepEqual(app.take(ticket,data),stop("repeat"));
    assert.equal(app.cancel(ticket),false);
    assert.equal(valid(),null);
  }
});
