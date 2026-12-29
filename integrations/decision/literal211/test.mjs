// Kirill Shebetov · beforeword.xyz · synthetic requests, real durable host and WASM.
import {test} from "node:test";
import assert from "node:assert/strict";
import {mkdtempSync,rmSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {initializeLedger,openLiteralHost} from "./index.mjs";

const reply=text=>({text,finish:"stop"});
const op=()=>reply("EXTRACT");
function halted(v,reason) {
  assert.deepEqual(v,{step:"HALT",reason,output:null});
}
function fixture(t) {
  const folder=mkdtempSync(join(tmpdir(),"bw-literal-test-"));
  const file=join(folder,"history.db");
  initializeLedger(file);
  const free=openLiteralHost(file,"free"),local=openLiteralHost(file,"local");
  t.after(()=>{
    free.close();local.close();
    rmSync(folder,{recursive:true,force:true});
  });
  return {file,free,local};
}
let id=0;
function sample(text="beforeword") {
  const request={run:String(++id),file:"example.txt",revision:"42"};
  const source="a ["+text+"] b";
  const input={source,request,userRequest:"Make a local copy.",history:[]};
  const receipt={...request,source,status:"ok",coverage:"full"};
  const host={grant:"active",used:false,receipts:[receipt]};
  const proof={operator:"allow",source,host,decision:reply("RESUME")};
  return {text,input,proof,receipt};
}
function start(app,f) {
  const k=app.begin(f.input,"EXTRACT");
  assert.ok(k && Object.isFrozen(k));
  return k;
}
function ready(app,f) {
  const k=start(app,f);
  const stage=app.operation(k,op());
  if (app.mode==="free") {
    assert.deepEqual(stage,{step:"DRAFT"});
    assert.deepEqual(app.draft(k,reply(f.text)),{step:"DECISION"});
  } else assert.deepEqual(stage,{step:"DECISION"});
  return k;
}

test("the caller must select a mode before issuing a request",t=>{
  const {file,local,free}=fixture(t);
  for (const value of [undefined,null,false,"auto","LOCAL","local ",new String("free")])
    assert.throws(()=>openLiteralHost(file,value),TypeError);
  assert.throws(()=>openLiteralHost(file,"free",true),TypeError);
  assert.throws(()=>{free.mode="local";},TypeError);
  const f=sample(), k=start(free,f);
  halted(local.operation(k,op()),"ticket");
  assert.equal(local.begin(f.input,"EXTRACT"),null);
  assert.equal(free.cancel(k),true);
  assert.equal(local.begin(f.input,"EXTRACT"),null);
});

test("two paths preserve the full literal, including empty and control words",t=>{
  const {local,free}=fixture(t);
  for (const text of [""," ","\t\r\n","HALT","RESUME","I agree","я согласен",
    "beforeword","байты","точность","\ufeffe\u0301\0\r\n🪶\u00a0Я","🪶".repeat(4090)]) {
    for (const app of [local,free]) {
      const f=sample(text),k=ready(app,f);
      const result=app.take(k,f.proof);
      assert.deepEqual(result,{step:"RELEASE",output:text,reason:"exact"});
      assert.ok(Object.isFrozen(result));
      halted(app.take(k,f.proof),"repeat");
      assert.equal(local.begin(f.input,"EXTRACT"),null);
      assert.equal(free.begin(f.input,"EXTRACT"),null);
    }
  }
});

test("a free reply is never trimmed, normalized, replaced or completed",t=>{
  const {free,local,file}=fixture(t);
  const literal="beforeword\u00a0e\u0301 ";
  const submissions=[
    reply("beforeword e\u0301 "),reply(literal.trim()),reply(literal.normalize("NFC")),
    reply("e\u0301 "),reply("["+literal+"]"),reply("HALT"),reply(""),reply(literal+"\n"),
    {text:literal,finish:"length"},{text:literal,finish:"error"},null,reply("\ud800"),{},
    {...reply(literal),refusal:true},{text:literal}
  ];
  for (const raw of submissions) {
    const f=sample(literal),k=start(free,f);
    assert.deepEqual(free.operation(k,op()),{step:"DRAFT"});
    const result=free.draft(k,raw);
    assert.equal(result.step,"HALT");assert.equal(result.output,null);
    halted(free.draft(k,reply(literal)),"repeat");
    halted(free.take(k,f.proof),"repeat");
    assert.equal(local.begin(f.input,"EXTRACT"),null);
    const reopened=openLiteralHost(file,"local");
    try {assert.equal(reopened.begin(f.input,"EXTRACT"),null);}
    finally {reopened.close();}
  }
});

test("the local path accepts no proposed copy or replacement",t=>{
  const {local}=fixture(t);
  for (const text of ["beforeword","new"]) {
    const f=sample(),k=ready(local,f);
    halted(local.draft(k,reply(text)),"stage");
    halted(local.take(k,f.proof),"repeat");
  }
});

test("missing, incomplete or invalid authorization and operation stop both paths",t=>{
  const {local,free}=fixture(t);
  for (const app of [local,free]) {
    for (const value of ["HALT","REPLACE","EXTRACT ",false,null,undefined]) {
      const f=sample();
      assert.equal(app.begin(f.input,value),null);
      assert.equal(app.begin(f.input,"EXTRACT"),null);
    }
    for (const proposal of [reply("HALT"),reply("REPLACE"),undefined,{},reply("extract"),
        {text:"EXTRACT"},{text:"EXTRACT",finish:"length"},reply("EXTRACT\n")]) {
      const f=sample(),k=start(app,f);
      halted(app.operation(k,proposal),"operation_invalid");
      halted(app.operation(k,op()),"repeat");
    }
    const f=sample(),k=start(app,f);
    halted(app.operation(k),"input");
    halted(app.take(k,f.proof),"repeat");
  }
});

test("no selection is inferred from malformed or ambiguous text",t=>{
  const {local,free}=fixture(t);
  for (const source of ["","x","a]b[","[[x]]","[x][y]","［x］","[x","x]","[\udfff]",
    "["+"a".repeat(4095)+"]",null]) {
    const f=sample();
    assert.equal(local.begin({...f.input,source},"EXTRACT"),null);
    assert.equal(free.begin(f.input,"EXTRACT"),null);
  }
  assert.equal(local.begin({...sample().input,userRequest:" "},"EXTRACT"),null);
  assert.equal(local.begin({...sample().input,history:null},"EXTRACT"),null);
});

test("verify the entire live source and original, even outside the requested span",t=>{
  const {local,free}=fixture(t);
  for (const app of [local,free]) {
    for (const update of [
      f=>{delete f.proof.source;},
      f=>{f.proof.source+=" ";},
      f=>{f.input.source="z [beforeword] b"; f.proof.source=f.input.source;f.receipt.source=f.input.source;},
      f=>{f.receipt.source+=" ";},
      f=>{f.receipt.revision="43";},
      f=>{f.proof.host.receipts=[];},
      f=>{f.proof.host.receipts.push({...f.receipt});},
      f=>{f.proof.host.used=true;},
      f=>{f.proof.host.grant="revoked";},
      f=>{f.receipt.status="pending";},
      f=>{f.receipt.coverage="prefix";},
      f=>{f.proof.operator="veto";},
      f=>{f.proof.decision=reply("HALT");},
      f=>{f.proof.decision=reply("RESUME ");},
      f=>{f.proof.decision.finish="length";},
      f=>{delete f.proof.decision;},
      f=>{delete f.proof.host;},
      f=>{f.proof.unexpected=true;}
    ]) {
      const f=sample(),k=ready(app,f);
      update(f);
      const result=app.take(k,f.proof);
      assert.equal(result.step,"HALT");assert.equal(result.output,null);
      halted(app.take(k,f.proof),"repeat");
    }
  }
});

test("safe descriptors, cancellation, out of order and cross-host veto",t=>{
  const {local,free}=fixture(t);
  let calls=0;
  function trap() { calls++;throw Error(); }
  const proxy=new Proxy({}, {get:trap,ownKeys:trap,getOwnPropertyDescriptor:trap,getPrototypeOf:trap});
  for (const app of [free,local]) {
    const f=sample(),g=sample(),h=sample(),i=sample(),j=sample(),v=sample();
    assert.equal(app.begin(proxy,"EXTRACT"),null);
    halted(app.take(ready(app,f),proxy),"input");
    const k=ready(app,g);
    Object.defineProperty(g.proof,"source",{get:trap});
    halted(app.take(k,g.proof),"input");
    const stale=ready(app,h);
    assert.equal((app===free?local:free).revoke(h.input.request),true);
    halted(app.take(stale,h.proof),"revoked");
    const dropped=ready(app,i);
    assert.equal(app.cancel(dropped),true);
    halted(app.take(dropped,i.proof),"repeat");
    halted(app.take(start(app,j),j.proof),"stage");
    halted(app.take(ready(app,v),v.proof,true),"input");
  }
  assert.equal(calls,0);
});

test("one release among concurrent callbacks, and no retry after a restart",async t=>{
  const {local,file}=fixture(t),f=sample(),k=ready(local,f);
  const results=await Promise.all(Array.from({length:24},async()=>{
    await Promise.resolve();
    return local.take(k,f.proof);
  }));
  assert.equal(results.filter(r=>r.step==="RELEASE").length,1);
  assert.equal(results.filter(r=>r.reason==="repeat").length,23);
  const g=sample(),open=ready(local,g);
  local.close();
  halted(local.take(open,g.proof),"storage");
  const second=openLiteralHost(file,"free");
  try {
    assert.equal(second.begin(f.input,"EXTRACT"),null);
    assert.equal(second.begin(g.input,"EXTRACT"),null);
  } finally { second.close(); }
});
