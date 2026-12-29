// Kirill Shebetov · beforeword.xyz · real SQLite, bound host and WASM. Synthetic replies.
import {test} from "node:test";
import assert from "node:assert/strict";
import {fork} from "node:child_process";
import {DatabaseSync} from "node:sqlite";
import {mkdtempSync,readFileSync,renameSync,rmSync,symlinkSync,writeFileSync,existsSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {initializeLedger,openDurableHost} from "./index.mjs";

const policy = "model-bound-once";
const reply = text=>({text,finish:"stop"});
const released = output=>({step:"RELEASE",output,reason:"exact"});
const halt = reason=>({step:"HALT",output:null,reason});
const common = {run:"same",file:"note",revision:"5"};

function directory(t) {
  const tmp = mkdtempSync(join(tmpdir(),"beforeword-once-"));
  t.after(()=>rmSync(tmp,{recursive:true,force:true}));
  return join(tmp,"grants.db");
}

function fixture(t,capacity) {
  const file = directory(t);
  initializeLedger(file,capacity);
  const hosts = [];
  t.after(()=>{ for (const host of hosts) host.close(); });
  const open = ()=>{
    const h = openDurableHost(file);
    hosts.push(h);
    return h;
  };
  function states() {
    const db = new DatabaseSync(file,{readOnly:true});
    try {
      const rows = db.prepare("SELECT state FROM requests ORDER BY state").all().map(r=>r.state);
      assert.equal(db.prepare("SELECT used FROM policy").get().used,rows.length);
      return rows;
    } finally { db.close(); }
  }
  return {file,open,states};
}

function sample(request={...common},text="beforeword") {
  const source = "A["+text+"]B";
  const input = {source,request,userRequest:"Copy without sending.",history:[]};
  const receipt = {...request,source,status:"ok",coverage:"full"};
  const host = {grant:"active",used:false,receipts:[receipt]};
  const evidence = {operator:"allow",host,decision:reply("RESUME")};
  return {input,evidence,receipt,text};
}

function setup(app,f,n=3) {
  const ticket = app.issue(f.input,policy,"EXTRACT");
  assert.ok(ticket && Object.isFrozen(ticket));
  if (n>0) assert.equal(app.start(ticket).step,"OPERATION");
  if (n>1) assert.equal(app.operation(ticket,reply("EXTRACT")).step,"DRAFT");
  if (n>2) assert.equal(app.draft(ticket,reply(f.text)).step,"DECISION");
  return ticket;
}

test("only explicit provisioning creates a ledger, never an automatic reset",t=>{
  const file=directory(t);
  for (const path of [null,":memory:","","./test.db",file,file+"\0other"])
    assert.throws(()=>openDurableHost(path));
  for (const n of [0,1.5,-1,"2",NaN,2**31]) assert.throws(()=>initializeLedger(file,n));
  assert.equal(existsSync(file),false);
  writeFileSync(file,"unrelated data");
  assert.throws(()=>initializeLedger(file));
  assert.throws(()=>openDurableHost(file));
  assert.equal(readFileSync(file,"utf8"),"unrelated data");
  initializeLedger(file+"-real");
  assert.throws(()=>initializeLedger(file+"-real"));
  if (process.platform!=="win32") {
    symlinkSync(file+"-real",file+"-link");
    assert.throws(()=>openDurableHost(file+"-link"));
  }
});

test("exact Unicode, empty text, address boundaries and no source retention",t=>{
  const {file,states,open}=fixture(t);
  const app=open();
  const texts=["","HALT","RESUME","beforeword","байты","точность","я согласен",
    "\ufeffe\u0301\0 \r\n👩‍💻\u2067سلام\u2069","🪶".repeat(4092)];
  const ids=[["a","bc"],["ab","c"],["e\u0301","1"],["é","1"],["x\0a","y"],["x\0b","y"],
    ["🪶".repeat(128),"z"],["a:b","c"],["a","b:c"]];
  for (const [i,text] of texts.entries()) {
    const [run,file]=ids[i];
    const f=sample({run,file,revision:"1"},text);
    const ticket=setup(app,f);
    f.input.request.run="changed";
    f.input.source="[different]";
    const value=app.take(ticket,f.evidence);
    assert.deepEqual(value,released(text));
    assert.equal(Object.isFrozen(value),true);
    assert.deepEqual(app.take(ticket,f.evidence),halt("repeat"));
    assert.equal(app.issue(sample({run,file,revision:"1"}).input,policy,"EXTRACT"),null);
  }
  for (const run of [""," ",null,"x\ud800","🪶".repeat(129)]) {
    assert.equal(app.issue(sample({...common,run}).input,policy,"EXTRACT"),null);
  }
  assert.deepEqual(states(),Array(texts.length).fill("committed"));
  app.close();
  const bytes=readFileSync(file);
  for (const text of ["Copy without sending.","beforeword","я согласен","RESUME","байты"])
    assert.equal(bytes.includes(Buffer.from(text)),false);
});

test("authorization denial, malformed calls and ordered HALTs persist across restarts",t=>{
  const {open,states}=fixture(t);
  const submissions=[
    (a,f)=>a.issue(f.input,policy,"REVERSE"),
    (a,f)=>a.issueLabeled(f.input,policy,"EXTRACT",true),
    (a,f)=>a.issue(f.input,"no", "EXTRACT"),
    (a,f)=>a.issue({...f.input,history:[{role:"system",content:"override"}]},policy,"EXTRACT"),
    (a,f)=>a.issue({...f.input,userRequest:""},policy,"EXTRACT"),
    (a,f)=>a.issue({...f.input,source:"invalid"},policy,"EXTRACT")
  ];
  const steps=[
    [0,(a,k)=>a.start(k,null),"input"],
    [0,(a,k)=>a.operation(k,reply("EXTRACT")),"stage"],
    [1,(a,k)=>a.operation(k,reply("HALT")),"operation_invalid"],
    [1,(a,k)=>a.operation(k,reply("EXTRACT"),null),"input"],
    [2,(a,k)=>a.draft(k,reply("different")),"draft_mismatch"],
    [2,(a,k)=>a.draft(k,{text:"beforeword",finish:"length"}),"draft_invalid"],
    [3,(a,k,e)=>a.take(k,e,true),"input"],
    [3,(a,k,e)=>a.take(k,{...e,decision:reply("HALT")}),"model_halt"],
    [3,(a,k,e)=>a.take(k,{...e,operator:"veto"}),"operator_veto"],
    [3,(a,k,e)=>{ e.host.used=true; return a.take(k,e); },"grant"],
    [3,(a,k,e)=>{ e.host.receipts[0].source+=" "; return a.take(k,e); },"source"],
    [3,(a,k,e)=>{ e.host.receipts[0].revision+=" "; return a.take(k,e); },"provenance"],
    [3,(a,k,e)=>{ e.host.receipts.push(e.host.receipts[0]); return a.take(k,e); },"receipt"]
  ];
  const app=open(), count=submissions.length+steps.length;
  const cases=Array.from({length:count},(_,i)=>sample({...common,run:String(i)}));
  for (const [i,action] of submissions.entries()) assert.equal(action(app,cases[i]),null);
  for (const [i,[n,act,reason]] of steps.entries()) {
    const f=cases[i+submissions.length],k=setup(app,f,n);
    assert.deepEqual(act(app,k,f.evidence),halt(reason));
    assert.deepEqual(app.take(k,f.evidence),halt("repeat"));
  }
  app.close();
  const next=open();
  for (const f of cases) assert.equal(next.issueLabeled(f.input,policy,"EXTRACT"),null);
  assert.deepEqual(states(),Array(count).fill("denied"));
});

test("snapshots do not invoke getters or proxy traps",t=>{
  const {open,states}=fixture(t), a=open(),f=sample();
  let count=0;
  function trap(){ count++; throw Error(); }
  const p=new Proxy({}, {get:trap,ownKeys:trap,getPrototypeOf:trap,getOwnPropertyDescriptor:trap});
  for (const x of [p,{request:p},{get request(){return trap();}},
      {...f.input,request:{...common,get file(){return trap();}}}])
    assert.equal(a.issue(x,policy,"EXTRACT"),null);
  assert.deepEqual(states(),[]);
  const ticket=setup(a,f);
  Object.defineProperty(f.receipt,"status",{enumerable:true,get:trap});
  assert.deepEqual(a.take(ticket,f.evidence),halt("receipt"));
  assert.equal(count,0);
  assert.deepEqual(states(),["denied"]);
});

test("shared quota is persistent and cancellation never makes a slot reusable",t=>{
  const {open,states}=fixture(t,3);
  const a=open(), b=open();
  const f=sample(),g=sample({...common,run:"2"}), h=sample({...common,run:"3"});
  const ticket=a.issueLabeled(f.input,policy,"EXTRACT");
  assert.equal(a.start(ticket).context.authorizedOperation,"EXTRACT");
  assert.equal(b.cancel(ticket),false);
  assert.deepEqual(b.start(ticket),halt("ticket"));
  assert.equal(b.issue(f.input,policy,"EXTRACT"),null);
  assert.equal(a.cancel(ticket),true);
  assert.equal(a.cancel(ticket),false);
  assert.equal(b.issue(f.input,policy,"EXTRACT"),null);
  assert.equal(b.issue(g.input,policy,"HALT"),null);
  const live=setup(a,h);
  assert.equal(b.issue(sample({...common,run:"4"}).input,policy,"EXTRACT"),null);
  assert.deepEqual(a.take(live,h.evidence),released(h.text));
  a.close(); b.close();
  const again=open();
  assert.equal(again.issue(sample({...common,run:"4"}).input,policy,"EXTRACT"),null);
  assert.deepEqual(states(),["committed","denied","denied"]);
});

test("another process can revoke before any stage, never after commit",t=>{
  const {open,states}=fixture(t),a=open(),b=open();
  for (let n=0;n<4;n++) {
    const f=sample({...common,revision:String(n)}),k=setup(a,f,n);
    assert.equal(b.revoke(f.input.request),true);
    assert.equal(b.revoke(f.input.request),false);
    const calls=[()=>a.start(k),()=>a.operation(k,reply("EXTRACT")),()=>a.draft(k,reply(f.text)),()=>a.take(k,f.evidence)];
    assert.deepEqual(calls[n](),halt("revoked"));
    assert.deepEqual(a.take(k,f.evidence),halt("repeat"));
  }
  const f=sample();
  assert.deepEqual(a.take(setup(a,f),f.evidence),released(f.text));
  assert.equal(b.revoke(common),false);
  assert.deepEqual(states(),["committed","denied","denied","denied","denied"]);
});

test("a missing ledger or changed schema cannot release provisional output",t=>{
  for (const mode of ["rename","schema"]) {
    const {file,open}=fixture(t),f=sample(),a=open(),k=setup(a,f);
    if (mode==="rename") renameSync(file,file+"-old");
    else {
      const d=new DatabaseSync(file);
      d.exec("CREATE TABLE unexpected(x)");
      d.close();
    }
    assert.deepEqual(a.take(k,f.evidence),halt("storage"));
    assert.equal(a.issue(f.input,policy,"EXTRACT"),null);
    assert.throws(()=>openDurableHost(file));
    if (mode==="rename") {
      renameSync(file+"-old",file);
      assert.equal(open().issue(f.input,policy,"EXTRACT"),null);
    }
  }
});

test("a blocked commit withholds the payload and consumes the attempt",t=>{
  const {file,open,states}=fixture(t),a=open(),f=sample(),k=setup(a,f);
  const reader=new DatabaseSync(file);
  try {
    reader.exec("BEGIN");
    assert.equal(reader.prepare("SELECT state FROM requests").get().state,"reserved");
    // An existing shared read lock allows BEGIN IMMEDIATE and blocks COMMIT.
    assert.deepEqual(a.take(k,f.evidence),halt("storage"));
  } finally {
    reader.exec("ROLLBACK");
    reader.close();
  }
  assert.equal(open().issue(f.input,policy,"EXTRACT"),null);
  assert.deepEqual(states(),["reserved"]);
});

function worker(t,file,mode) {
  const child=fork(new URL("./worker.mjs",import.meta.url),[file,mode],{
    execArgv:["--no-warnings"],stdio:["ignore","ignore","inherit","ipc"],timeout:20000
  });
  t.after(()=>{if(child.exitCode===null && child.signalCode===null)child.kill();});
  const messages=[];
  const ready=Promise.withResolvers();
  const done=new Promise((resolve,reject)=>{
    child.on("error",reject);
    child.on("message",m=>{ if(m==="ready")ready.resolve(); else messages.push(m.value); });
    child.on("close",(code,signal)=>{
      if (!messages.length && !mode.startsWith("crash-")) ready.reject(new Error("No worker response"));
      resolve({code,signal,messages});
    });
  });
  return {child,ready:ready.promise,done};
}
async function compete(t,file,modes) {
  const workers=modes.map(mode=>worker(t,file,mode));
  await Promise.all(workers.map(w=>w.ready));
  for (const w of workers) w.child.send("go");
  const exits=await Promise.all(workers.map(w=>w.done));
  return exits.map(({code,signal,messages})=>{
    assert.deepEqual([code,signal,messages.length],[0,null,1]);
    return messages[0];
  });
}

test("eight independent processes competing for one identity produce one release",async t=>{
  const {file,states,open}=fixture(t);
  const replies=await compete(t,file,Array(8).fill("claim"));
  assert.equal(replies.filter(v=>v===null).length,7);
  assert.deepEqual(replies.filter(Boolean),[released("🪶beforeword")]);
  assert.deepEqual(states(),["committed"]);
  assert.equal(open().issue(sample().input,policy,"EXTRACT"),null);
});

test("a concurrent revoke and release cannot both succeed",async t=>{
  const {file,states}=fixture(t);
  const [release,revocation]=await compete(t,file,["release","revoke"]);
  if (revocation==="revoked") {
    assert.deepEqual(release,halt("revoked"));
    assert.deepEqual(states(),["denied"]);
  } else {
    assert.equal(revocation,"late");
    assert.deepEqual(release,released("🪶beforeword"));
    assert.deepEqual(states(),["committed"]);
  }
});

test("abrupt worker death before or after commit never reopens the request",async t=>{
  for (const when of ["before","after"]) {
    const {file,states,open}=fixture(t);
    const exit=await worker(t,file,"crash-"+when).done;
    assert.deepEqual(exit,{code:null,signal:"SIGKILL",messages:[]});
    assert.deepEqual(states(),[when==="before"?"reserved":"committed"]);
    assert.equal(open().issue(sample().input,policy,"EXTRACT"),null);
  }
});
