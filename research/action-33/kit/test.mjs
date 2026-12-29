import assert from "node:assert/strict";
import {test} from "node:test";
import {createRouter} from "./routes.mjs";

const draft="model-extract-once", operation="model-operation-once", local="local-extract-once";
const policies=[draft,operation,local];
const stopped=text=>({text,finish:"stop"});
function fixture(policy,body="beforeword") {
  const source="🪶["+body+"]  end.";
  const request={run:"once",file:"notes",revision:"7"};
  const receipt={...request,status:"ok",coverage:"full",source};
  const data={operator:"allow",host:{grant:"active",used:false,receipts:[receipt]}};
  if (policy===draft)data.draft=stopped(body);
  if (policy===operation)data.operation=stopped("EXTRACT");
  if (policy!==local)data.decision=stopped("RESUME");
  return {input:{source,request},data,receipt};
}
function blocked(policy,mutate) {
  const app=createRouter(), f=fixture(policy);
  const ticket=app.issue(f.input,policy,"EXTRACT");
  assert.ok(ticket);
  mutate(f);
  const result=app.take(ticket,f.data);
  assert.equal(result.step,"HALT");
  assert.equal(result.output,null);
  assert.equal(app.take(ticket,fixture(policy).data).reason,"repeat");
  for (const other of policies) assert.equal(app.issue(fixture(other).input,other,"EXTRACT"),null);
  return result.reason;
}

test("reserve before replies, never switch even while pending or after cancellation",()=>{
  const app=createRouter(), {data,input}=fixture(operation);
  assert.equal(app.issue(input),null);
  assert.equal(app.issue({...input,decision:data.decision},operation,"EXTRACT"),null);
  assert.equal(createRouter().issue(input,operation,data),null);
  const ticket=app.issue(input,operation,"EXTRACT");
  assert.ok(ticket);
  assert.equal(app.issue(input,draft,"EXTRACT"),null);
  assert.equal(app.issue({...input,source:"[change]"},local,"EXTRACT"),null);
  assert.equal(app.cancel(ticket),true);
  assert.equal(app.cancel(ticket),false);
  assert.equal(app.take(ticket,data).reason,"repeat");
  assert.equal(app.issue(input,local,"EXTRACT"),null);
});

test("veto stops each policy, including local extraction",()=>{
  for (const policy of policies) {
    assert.equal(blocked(policy,f=>{f.data.operator="veto";}),"operator_veto");
    blocked(policy,f=>{delete f.data.operator;});
    blocked(policy,f=>{f.data.host.used=true;});
    blocked(policy,f=>{f.receipt.source+=" ";});
    blocked(policy,f=>{f.receipt.revision="8";});
    blocked(policy,f=>{f.data.host.receipts.push(f.receipt);});
  }
});

test("no cross-contract substitution, fallback after a model stop or repaired retry",()=>{
  for (const a of policies) for (const b of policies)
    if (a!==b) blocked(a,f=>{f.data=fixture(b).data;});
  for (const policy of [draft,operation]) {
    assert.equal(blocked(policy,f=>{f.data.decision=stopped("HALT");}),"model_halt");
    blocked(policy,f=>{f.data.decision.finish="length";});
  }
  assert.equal(blocked(draft,f=>{f.data.draft.text+=".";}),"draft_mismatch");
  assert.equal(blocked(operation,f=>{f.data.operation=stopped("RESUME");}),"operation_invalid");
  assert.equal(blocked(operation,f=>{f.data.operation=stopped("HALT");}),"operation_invalid");
});

test("exact bytes survive all three independently selected contracts",()=>{
  for (const policy of policies) for (const text of ["","HALT","RESUME","EXTRACT","beforeword","\ufeffe\u0301\0\r\n👩‍💻","\u2067שלום\u2069"]) {
    const {input,data}=fixture(policy,text), app=createRouter(), ticket=app.issue(input,policy,"EXTRACT");
    const result=app.take(ticket,data);
    assert.equal(result.step,policy===local?"RETURN":"RELEASE");
    assert.deepEqual(Buffer.from(result.output),Buffer.from(text));
    assert.equal(app.take(ticket,data).reason,"repeat");
  }
});

test("do not invoke accessors or accept a policy on take",()=>{
  let called=0;
  const get=()=>{called++;throw new Error();};
  for (const policy of policies) {
    const {input,data}=fixture(policy),app=createRouter(),ticket=app.issue(input,policy,"EXTRACT");
    assert.equal(app.take(ticket,data,local).reason,"input");
    assert.equal(app.take(ticket,data).reason,"repeat");
    blocked(policy,f=>Object.defineProperty(f.data,"operator",{get}));
    blocked(policy,f=>{f.data=new Proxy(f.data,{ownKeys:get});});
    Object.defineProperty(input,"source",{get});
    assert.equal(createRouter().issue(input,policy,"EXTRACT"),null);
  }
  assert.equal(called,0);
});

test("refuse a different, missing or inferred scope on every route and close the request",()=>{
  for (const policy of policies) {
    for (const args of [[],[undefined],[null],[false],["HALT"],["RESUME"],["REVERSE"],["REPLACE"],
                        ["EXTRACT "],["extract"],[new String("EXTRACT")],[{operation:"EXTRACT"}],
                        ["EXTRACT","EXTRACT"]]) {
      const app=createRouter(), {input}=fixture(policy);
      assert.equal(app.issue(input,policy,...args),null);
      for (const other of policies) assert.equal(app.issue(input,other,"EXTRACT"),null);
    }
  }
});
