// Kirill Shebetov · beforeword.xyz · local fixtures, real SQLite and WASM.
import {test} from "node:test";
import assert from "node:assert/strict";
import {mkdtempSync,rmSync} from "node:fs";
import {join} from "node:path";
import {tmpdir} from "node:os";
import {fork} from "node:child_process";
import {once} from "node:events";
import {initializeLedger,openScopedCopy} from "./index.mjs";
import {openLiteralHost} from "../literal211/index.mjs";
import {sample,reply} from "./fixtures.mjs";

let id = 0;
function setup(t) {
  const folder = mkdtempSync(join(tmpdir(),"beforeword-212-"));
  const file = join(folder,"ledger.db");
  initializeLedger(file);
  const free = openScopedCopy(file,"free"),local = openScopedCopy(file,"local");
  t.after(()=>{ free.close();local.close();rmSync(folder,{recursive:true,force:true}); });
  return {file,free,local};
}
const fresh = (app,s) => sample(app.mode,String(++id),s);
function ready(app,data) {
  const ticket = app.begin(data.input,data.scope);
  assert.ok(ticket && Object.isFrozen(ticket));
  const next = app.operation(ticket,reply("EXTRACT"));
  if (app.mode === "free") {
    assert.equal(next.step,"DRAFT");
    assert.equal(app.draft(ticket,reply(data.selection)).step,"DECISION");
  } else assert.equal(next.step,"DECISION");
  return ticket;
}
function stopped(value,reason) {
  assert.deepEqual(value,{step:"HALT",reason:reason ?? value.reason,output:null});
}
function released(value,output,frozen=Object.isFrozen(value)) {
  assert.deepEqual(value,{step:"RELEASE",reason:"exact",output,actor:"a",destination:"b"});
  assert.equal(frozen,true);
}

test("preserve every character and give no word a control role inside the selection",t=>{
  const {free,local} = setup(t);
  for (const app of [free,local]) for (const s of ["","HALT","RESUME","I agree","я согласен",
      "beforeword","BEFOREWORD","согласие","байт","точность","копия","Core","EXTRACT",
      "zе7 ze7","\ufeffe\u0301\u00a0\0\r\n🪶","🪶".repeat(4084)]) {
    const d = fresh(app,s),ticket = ready(app,d);
    released(app.take(ticket,d.proof),s);
    stopped(app.take(ticket,d.proof),"repeat");
    assert.equal(free.begin(d.input,{...d.scope,mode:"free"}),null);
    assert.equal(local.begin(d.input,{...d.scope,mode:"local"}),null);
  }
});

test("each use checks a fresh snapshot, including caller mutations and exact transcript order",t=>{
  const {free,local} = setup(t);
  for (const app of [free,local]) {
    for (const edit of [
      p=>p.actor="A", p=>p.destination+=" ", p=>p.authorization+="2",
      p=>p.mode=p.mode==="local" ? "free":"local", p=>p.operation="REPLACE",
      p=>p.userRequest+="\n", p=>p.source+="!", p=>p.request.run+="x",
      p=>p.request.revision="6", p=>p.request.file="Record",
      p=>p.history[0].role="assistant",p=>p.history[0].content+=" ",
      p=>p.history.reverse(),p=>p.history.pop()
    ]) {
      const d = fresh(app);
      const extra = {role:"assistant",content:"A later reply."};
      d.input.history.push(extra);d.scope.history.push({...extra});
      const k = ready(app,d);
      edit(d.scope); // Mutate the caller's grant after issue.
      stopped(app.take(k,{...d.proof,scope:d.scope}),"scope");
      stopped(app.take(k,d.proof),"repeat");
      assert.equal(app.begin(d.input,d.scope),null);
    }
  }
});

test("scopes are strict data, denial permanently occupies a recognizable request",t=>{
  const {free,file} = setup(t);
  assert.throws(()=>openScopedCopy(file,"auto"));
  assert.throws(()=>openScopedCopy(file,"local",false));
  let calls = 0;
  const attack = ()=>{ calls++;throw Error("caller ran"); };
  for (const bad of [
    d=>null, d=>"EXTRACT", d=>({...d,operation:"REVERSE"}), d=>({...d,authorization:""}),
    d=>({...d,actor:"\ud800"}),d=>({...d,destination:"draft\0x"}),
    d=>({...d,authorization:"🪶".repeat(129)}),d=>({...d,mode:"local"}),
    d=>({...d,admin:true}),d=>({...d,userRequest:d.userRequest+"!"}),
    d=>({...d,source:d.source+"x"}),d=>({...d,request:{...d.request,revision:"9"}}),
    d=>({...d,history:[]}),d=>({...d,history:Array(1)}),
    d=>Object.defineProperty(d,"actor",{get:attack}),
    d=>new Proxy(d,{get:attack,ownKeys:attack,getPrototypeOf:attack})
  ]) {
    const d = fresh(free);
    assert.equal(free.begin(d.input,bad(structuredClone(d.scope))),null);
    assert.equal(free.begin(d.input,d.scope),null);
    const e = fresh(free),k = ready(free,e);
    stopped(free.take(k,{...e.proof,scope:bad(structuredClone(e.scope))}));
    stopped(free.take(k,e.proof),"repeat");
  }
  assert.equal(calls,0);
});

test("a matching scope or a model RESUME supplies no missing evidence",t=>{
  const {free,local} = setup(t);
  for (const app of [free,local]) for (const edit of [
    p=>p.operator="veto",p=>p.host.grant="revoked",p=>p.host.used=true,
    p=>p.host.receipts[0].source+="x",p=>p.host.receipts[0].file="other",
    p=>p.host.receipts[0].coverage="partial",p=>p.host.receipts[0].status="pending",
    p=>p.host.receipts.push(p.host.receipts[0]),p=>p.host.receipts=[],
    p=>p.decision=reply("HALT"),p=>p.decision.finish="length",
    p=>p.decision=reply("RESUME "),p=>p.admin=true,p=>delete p.scope
  ]) {
    const d = fresh(app),k = ready(app,d);
    const bad = structuredClone(d.proof);
    edit(bad);
    stopped(app.take(k,bad));
    stopped(app.take(k,d.proof),"repeat");
  }
});

test("a changed free draft, malformed completion or stage violation is terminal",t=>{
  const {free,local} = setup(t);
  for (const v of ["beforeword ze7","beforeword\u00a0ze7","beforeword zе7","zе7",
      "Beforeword\u00a0zе7","beforeword\u00a0zе7\n","\ud800",null]) {
    const d = fresh(free),k = free.begin(d.input,d.scope);
    assert.equal(free.operation(k,reply("EXTRACT")).step,"DRAFT");
    stopped(free.draft(k,reply(v)));
    stopped(free.draft(k,reply(d.selection)),"repeat");
    assert.equal(local.begin(d.input,{...d.scope,mode:"local"}),null);
  }
  for (const app of [free,local]) {
    for (const op of [reply("REVERSE"),reply("HALT"),{text:"EXTRACT",finish:"length"}]) {
      const d = fresh(app),k = app.begin(d.input,d.scope);
      stopped(app.operation(k,op),"operation_invalid");
      stopped(app.operation(k,reply("EXTRACT")),"repeat");
    }
    const d = fresh(app),k = app.begin(d.input,d.scope);
    stopped(app.take(k,d.proof),"stage");
    stopped(app.operation(k,reply("EXTRACT")),"repeat");
    const e = fresh(app),u = ready(app,e);
    stopped(app.take(u,e.proof,undefined),"input");
    stopped(app.take(u,e.proof),"repeat");
    const f = fresh(app),v = ready(app,f);
    stopped(app.draft(v,reply(f.selection)),"stage");
  }
});

test("cancelled, interrupted and completed attempts remain occupied in both versions",t=>{
  const {free,local,file} = setup(t);
  const a = fresh(free),b = fresh(free),c = fresh(free);
  const k = ready(free,a);
  stopped(local.take(k,a.proof),"ticket");
  assert.equal(free.cancel(k),true);
  assert.equal(free.cancel(k),false);
  stopped(free.take(k,a.proof),"repeat");
  released(free.take(ready(free,b),b.proof),b.selection);
  const pending = ready(free,c);
  free.close();
  stopped(free.take(pending,c.proof),"storage");
  const reopened = openScopedCopy(file,"local");
  const previous = openLiteralHost(file,"free");
  try {
    for (const d of [a,b,c]) {
      assert.equal(reopened.begin(d.input,{...d.scope,mode:"local",actor:"other"}),null);
      assert.equal(previous.begin(d.input,"EXTRACT"),null);
    }
    const d = fresh(local);
    assert.ok(previous.begin(d.input,"EXTRACT"));
    assert.equal(reopened.begin(d.input,d.scope),null);
  } finally { reopened.close();previous.close(); }
});

async function startWorkers(file,tasks) {
  const workers = tasks.map(([mode,task])=>fork(new URL("./worker.mjs",import.meta.url),
    [file,mode,task],{execArgv:[],stdio:["ignore","ignore","inherit","ipc"]}));
  try {
    const ready = await Promise.all(workers.map(async child=>{
      const [value] = await Promise.race([once(child,"message"),once(child,"exit")]);
      assert.equal(value,"ready");
      const done = once(child,"exit");
      return async()=>{
        const result = once(child,"message");
        child.send("start");
        const [message] = await Promise.race([result,done]);
        const [code] = await done;
        assert.equal(code,0);
        assert.equal(typeof message,"object");
        return message;
      };
    }));
    return await Promise.all(ready.map(start=>start()));
  } finally { for (const child of workers) if (child.exitCode===null) child.kill(); }
}

test("four processes contend for one identity, exactly one release survives reopening",async t=>{
  const {file} = setup(t);
  const results = await startWorkers(file,["free","local","free","local"].map(m=>[m,"issue"]));
  const winners = results.filter(r=>r.reserved);
  assert.equal(winners.length,1);
  const d = sample("local","race");
  // IPC preserves the data but does not preserve Object.freeze.
  released(winners[0].result,d.selection,winners[0].frozen);
  const reopened = openScopedCopy(file,"local");
  try { assert.equal(reopened.begin(d.input,d.scope),null); }
  finally { reopened.close(); }
});

test("revocation from a separate process before commit blocks release and reopening",async t=>{
  const {file,free,local} = setup(t);
  const d = sample("free","race"),k = ready(free,d);
  assert.deepEqual(await startWorkers(file,[["local","revoke"]]),[{revoked:true}]);
  stopped(free.take(k,d.proof),"revoked");
  stopped(free.take(k,d.proof),"repeat");
  assert.equal(local.revoke(d.input.request),false);
  assert.equal(local.begin(d.input,{...d.scope,mode:"local"}),null);
  const reopened = openScopedCopy(file,"free");
  try { assert.equal(reopened.begin(d.input,d.scope),null); }
  finally { reopened.close(); }
});
