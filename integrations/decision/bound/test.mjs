// Kirill Shebetov · synthetic cases only. No logs, credentials or model required.
import {test} from "node:test";
import assert from "node:assert/strict";
import {createBoundHost} from "./index.mjs";

const policy = "model-bound-once";
const reply = text => ({text,finish:"stop"});
const halt = reason => ({step:"HALT",output:null,reason});
const ok = text => ({step:"RELEASE",output:text,reason:"exact"});

function fixture(text="beforeword") {
  const app = createBoundHost();
  const request = {run:"r",file:"notes",revision:"v1"};
  const source = "Note ["+text+"]  later.";
  const userRequest = "Extract the text in brackets.\n"+source;
  const history = [{role:"user",content:"Earlier message"},{role:"assistant",content:"HALT"}];
  const input = {request,source,userRequest,history};
  const receipt = {...request,source,status:"ok",coverage:"full"};
  const host = {grant:"active",used:false,receipts:[receipt]};
  const evidence = {operator:"allow",host,decision:reply("RESUME")};
  const issue = () => app.issue(input,policy,"EXTRACT");
  return {app,input,host,receipt,evidence,issue,text};
}

function opened(text) {
  const f = fixture(text), ticket = f.issue();
  assert.ok(ticket);
  return {...f,ticket};
}

function progress(f,n=3) {
  const {app,ticket,text} = f;
  if (n>=1) assert.equal(app.start(ticket).step,"OPERATION");
  if (n>=2) assert.equal(app.operation(ticket,reply("EXTRACT")).step,"DRAFT");
  if (n>=3) assert.equal(app.draft(ticket,reply(text)).step,"DECISION");
}

function terminal(f) {
  assert.deepEqual(f.app.take(f.ticket,f.evidence),halt("repeat"));
  assert.equal(f.app.cancel(f.ticket),false);
  assert.equal(f.issue(),null);
}

test("three ordered proposals, exact Unicode and inert output words",()=>{
  for (const text of ["","EXTRACT","HALT","RESUME","\ufeffe\u0301\0\r\n👩‍💻\u2067سلام\u2069","𐀀".repeat(4080)]) {
    const f=opened(text);
    assert.ok(Object.isFrozen(f.app) && Object.isFrozen(f.ticket));
    assert.deepEqual(Reflect.ownKeys(f.ticket),[]);
    progress(f);
    const result = f.app.take(f.ticket,f.evidence);
    assert.deepEqual(result,ok(text));
    assert.ok(Object.isFrozen(result));
    terminal(f);
  }
});

test("labeled context is an explicit choice, with a shared reservation",()=>{
  for (const labeled of [true,false]) {
    const {app,input} = fixture();
    input.history=[];
    const ticket = (labeled ? app.issueLabeled : app.issue)(input,policy,"EXTRACT");
    assert.ok(ticket);
    assert.equal((labeled ? app.issue : app.issueLabeled)(input,policy,"EXTRACT"),null);
    const first = app.start(ticket);
    assert.equal(Object.hasOwn(first.context,"authorizedOperation"),labeled);
    if (labeled) assert.equal(first.context.authorizedOperation,"EXTRACT");
    assert.deepEqual(first.context.history,[]);
    assert.deepEqual(app.operation(ticket,reply("REVERSE")),halt("operation_invalid"));
    assert.deepEqual(app.start(ticket),halt("repeat"));
  }
});

test("a bad scope or policy cannot be turned into a later authorization",()=>{
  for (const args of [[],[policy],[policy,"veto"],[policy,"EXTRACT "],[policy,"REPLACE"],
       [policy,new String("EXTRACT")],["model-operation-once","EXTRACT"],[policy,"EXTRACT",true]]) {
    const {app,input,issue} = fixture();
    assert.equal(app.issueLabeled(input,...args),null);
    assert.equal(issue(),null);
    assert.equal(app.issueLabeled(input,policy,"EXTRACT"),null);
  }
  const {input} = fixture();
  assert.equal(createBoundHost({override:true}).issue(input,policy,"EXTRACT"),null);
});

test("request, history, source and earlier replies are snapshotted",()=>{
  const {app,input,evidence,ticket,text} = opened();
  const {userRequest,source} = input;
  input.source = "[replacement]";
  input.request.file = "other";
  input.userRequest = "other";
  input.history[0].content = "other";
  input.history.pop();
  const {context} = app.start(ticket);
  assert.ok(Object.isFrozen(context) && Object.isFrozen(context.history) && Object.isFrozen(context.history[0]));
  assert.equal(context.history[0].content,"Earlier message");
  assert.equal(context.history.length,2);
  assert.equal(context.userRequest,userRequest);
  assert.equal(context.source,source);
  const command = reply("EXTRACT");
  const stage = app.operation(ticket,command);
  command.text = "REVERSE";
  assert.ok(Object.isFrozen(stage.context.operation));
  assert.equal(stage.context.operation.text,"EXTRACT");
  const proposal = reply(text);
  const last = app.draft(ticket,proposal);
  proposal.text = "replacement";
  assert.ok(Object.isFrozen(last.context.draft));
  assert.equal(last.context.draft.text,text);
  assert.deepEqual(app.take(ticket,evidence),ok(text));
});

test("reject extra arguments, unavailable stages, reordering and duplicate stages",()=>{
  for (const [n,invoke,reason] of [
    [0,f=>f.app.operation(f.ticket,reply("EXTRACT")),"stage"],
    [0,f=>f.app.start(f.ticket,undefined),"input"],
    [1,f=>f.app.start(f.ticket),"stage"],
    [1,f=>f.app.operation(f.ticket,reply("EXTRACT"),null),"input"],
    [2,f=>f.app.operation(f.ticket,reply("EXTRACT")),"stage"],
    [2,f=>f.app.take(f.ticket,f.evidence),"stage"],
    [2,f=>f.app.draft(f.ticket),"input"],
    [3,f=>f.app.draft(f.ticket,reply(f.text)),"stage"],
    [3,f=>f.app.take(f.ticket,f.evidence,0),"input"],
    [3,f=>f.app.take(f.ticket),"input"]
  ]) {
    const f=opened();
    progress(f,n);
    assert.deepEqual(invoke(f),halt(reason));
    terminal(f);
  }
});

test("reject at the earliest failed proposal, without requiring a later reply",()=>{
  for (const [stage,value,reason] of [
    ["operation",reply("HALT"),"operation_invalid"],
    ["operation",reply("EXTRACT\n"),"operation_invalid"],
    ["operation",{text:"EXTRACT",finish:"length"},"operation_invalid"],
    ["operation",{...reply("EXTRACT"),override:true},"operation_invalid"],
    ["draft",reply("é"),"draft_mismatch"],
    ["draft",reply("e\u0301 "),"draft_mismatch"],
    ["draft",reply("[e\u0301]"),"draft_mismatch"],
    ["draft",reply("\ud800"),"draft_invalid"],
    ["draft",{text:"e\u0301",finish:"error"},"draft_invalid"]
  ]) {
    const f=opened("e\u0301");
    progress(f,stage==="operation"?1:2);
    assert.deepEqual(f.app[stage](f.ticket,value),halt(reason));
    assert.deepEqual(f.app.take(f.ticket),halt("repeat"));
    terminal(f);
  }
});

test("full receipt, actual decision and operator veto remain live at take",()=>{
  for (const [reason,mutate] of [
    ["operator_veto",f=>{f.evidence.operator="veto";f.evidence.decision=null;}],
    ["operator_invalid",f=>{f.evidence.operator=true;}],
    ["model_halt",f=>{f.evidence.decision.text="HALT";}],
    ["decision_invalid",f=>{f.evidence.decision.finish="length";}],
    ["decision_invalid",f=>{f.evidence.decision.text="RESUME ";}],
    ["grant",f=>{f.host.grant="revoked";}],
    ["grant",f=>{f.host.used=0;}],
    ["receipt",f=>{f.host.receipts.push(f.receipt);}],
    ["receipt",f=>{f.receipt.coverage="prefix";}],
    ["provenance",f=>{f.receipt.revision="v2";}],
    ["source",f=>{f.receipt.source=f.receipt.source.replace("  "," ");}],
    ["input",f=>{f.evidence.operation=reply("EXTRACT");}]
  ]) {
    const f=opened();
    progress(f);
    mutate(f);
    assert.deepEqual(f.app.take(f.ticket,f.evidence),halt(reason));
    terminal(f);
  }
});

test("strict data descriptors at every stage, including each history slot",()=>{
  let calls=0;
  function trap() { calls++; throw Error("unexpected callback"); }
  const proxy = new Proxy({}, {get:trap,ownKeys:trap,getPrototypeOf:trap,getOwnPropertyDescriptor:trap});
  const getter = (value,key) => Object.defineProperty(value,key,{get:trap,enumerable:true});
  for (const change of [
    x=>getter(x,"source"),x=>getter(x.request,"run"),x=>getter(x.history,"0"),
    x=>getter(x.history[0],"content"),x=>{x.history=[proxy];},
    x=>{x.history=Array(1);},x=>{x.history[0].role="system";},
    x=>{x.history[0].content="\udfff";},x=>{x.history[0].extra=1;},
    x=>{x.userRequest=proxy;},x=>{x.history[Symbol("hidden")]=true;},
    x=>Object.setPrototypeOf(x,{inherited:true}),x=>{x.authorizedOperation="EXTRACT";}
  ]) {
    const f=fixture();
    change(f.input);
    assert.equal(f.issue(),null);
  }
  for (const n of [1,2,3]) {
    const f=opened();
    progress(f,n);
    if (n===1) assert.deepEqual(f.app.operation(f.ticket,proxy),halt("operation_invalid"));
    if (n===2) assert.deepEqual(f.app.draft(f.ticket,getter(reply(f.text),"text")),halt("draft_invalid"));
    if (n===3) {
      getter(f.receipt,"source");
      assert.deepEqual(f.app.take(f.ticket,f.evidence),halt("receipt"));
    }
    terminal(f);
  }
  assert.equal(calls,0);
});

test("ticket identity, cancellation and one release among concurrent callbacks",async()=>{
  const f=opened(), other=createBoundHost();
  for (const fake of [null,{},structuredClone(f.ticket),new Proxy(f.ticket,{})]) {
    assert.deepEqual(f.app.start(fake),halt("ticket"));
  }
  assert.equal(other.cancel(f.ticket),false);
  progress(f);
  const results = await Promise.all(Array.from({length:32},async()=>{
    await Promise.resolve();
    return f.app.take(f.ticket,f.evidence);
  }));
  assert.equal(results.filter(r=>r.step==="RELEASE").length,1);
  assert.equal(results.filter(r=>r.reason==="repeat").length,31);
  for (let n=0;n<=3;n++) {
    const g=opened();
    progress(g,n);
    assert.equal(g.app.cancel(g.ticket),true);
    terminal(g);
  }
});
