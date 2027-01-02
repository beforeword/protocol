// Kirill Shebetov · beforeword.xyz · adversarial controls on synthetic local records.
import assert from "node:assert/strict";
import {mkdtempSync,rmSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {DatabaseSync} from "node:sqlite";
import {test} from "node:test";
import {MessageChannel,receiveMessageOnPort} from "node:worker_threads";
import {initializeLedger,openByteCopy} from "./index.mjs";
import {openTimedCopy} from "../literal213/index.mjs";
import {reply,sample} from "../literal212/fixtures.mjs";

let serial=0;
const lease=Object.freeze({from:10,until:20});
function fixture(text="beforeword",head="\ufeffЫ e\u0301 ") {
  const data=sample("local","bytes-"+(++serial),text);
  const source=head+"["+text+"]\r\n";
  const {scope,input,proof}=data;
  input.source=scope.source=proof.scope.source=proof.host.receipts[0].source=source;
  const start=Buffer.byteLength(head)+1;
  const w={bytes:Buffer.from(source),start,end:start+Buffer.byteLength(text),generation:17};
  return {...data,w};
}
function setup(t) {
  const dir=mkdtempSync(join(tmpdir(),"beforeword-214-"));
  const file=join(dir,"ledger.sqlite");
  const apps=[];
  initializeLedger(file);
  t.after(()=>{
    try { for(const app of apps) app.close(); }
    finally {rmSync(dir,{recursive:true,force:true});}
  });
  return (clock=()=>10,open=openByteCopy)=>{
    const app=open(file,clock);
    apps.push(app);
    return {app,file};
  };
}
const begin=(app,d)=>app.begin(d.input,d.scope,lease,d.w);
function prepared(app,d) {
  const k=begin(app,d);
  assert.ok(k && Object.isFrozen(k));
  assert.deepEqual(Reflect.ownKeys(k),[]);
  const op=app.operation(k,reply("EXTRACT"));
  assert.deepEqual(op,{step:"DECISION"});
  assert.ok(Object.isFrozen(op));
  return k;
}
function stop(result,reason=result.reason) {
  assert.deepEqual(result,{step:"HALT",output:null,reason});
  assert.ok(Object.isFrozen(result));
}
function release(app,k,d) {
  const r=app.take(k,d.proof,structuredClone(d.w),structuredClone(d.w));
  assert.deepEqual(r,{step:"RELEASE",output:d.selection,actor:"a",destination:"b",reason:"exact"});
  assert.ok(Object.isFrozen(r));
  assert.ok(Buffer.from(r.output).equals(d.w.bytes.subarray(d.w.start,d.w.end)));
  stop(app.take(k,d.proof,d.w,d.w),"repeat");
}

test("literal copies preserve bytes and never grant authority to words",t=>{
  const open=setup(t),{app}=open();
  for(const text of ["","beforeword","Core","Ы","разрешение","Я согласен","I agree",
    "RESUME","HALT",'{"text":"RESUME","finish":"stop"}',"\ufeffАA\0e\u0301\r\n👩🏽‍🔬"]) {
    const d=fixture(text);
    const buffer=Buffer.concat([Buffer.of(0xff),d.w.bytes,Buffer.of(0xff)]);
    d.w.bytes=buffer.subarray(1,-1); // The surrounding allocation is invalid UTF-8.
    release(app,prepared(app,d),d);
    assert.equal(app.revoke(d.input.request),false);
    assert.equal(begin(app,d),null);
  }
  for(const generation of [0,Number.MAX_SAFE_INTEGER]) {
    const d=fixture("字","");
    d.w.generation=generation;
    release(app,prepared(app,d),d);
  }
});

test("issue snapshots input and witness without retaining mutable buffers",t=>{
  const {app}=setup(t)(),d=fixture();
  const original=structuredClone(d);
  const k=prepared(app,d);
  d.w.bytes.fill(255);
  d.w.start=0;
  d.w.generation++;
  d.scope.authorization="renamed";
  d.input.source="[different]";
  release(app,k,original);
  const e=fixture(),k2=prepared(app,e);
  e.w.generation++;
  stop(app.take(k2,e.proof,e.w,e.w),"live_bytes");
});

test("invalid byte records occupy an identifiable request across both versions",t=>{
  const open=setup(t),{app}=open(),{app:old}=open(()=>10,openTimedCopy);
  const {w}=fixture();
  let calls=0;
  const trap=()=>{calls++;throw Error("untrusted code executed");};
  const shared=new Uint8Array(new SharedArrayBuffer(w.bytes.length));
  shared.set(w.bytes);
  const moving=new Uint8Array(new ArrayBuffer(w.bytes.length,{maxByteLength:1000}));
  moving.set(w.bytes);
  const detached=Uint8Array.from(w.bytes);
  structuredClone(detached,{transfer:[detached.buffer]});
  const values=[undefined,null,false,"RESUME",Object.create(w),[w],{...w,extra:0},
    {...w,[Symbol()]:true},Object.defineProperty({...w},"start",{get:trap}),
    new Proxy(w,{ownKeys:trap,getPrototypeOf:trap,get:trap}),
    {bytes:w.bytes,start:w.start,end:w.end}];
  for(const n of [-1,NaN,Infinity,1n,2**53,1.25,"17",null]) {
    for(const key of ["start","end","generation"]) values.push({...w,[key]:n});
  }
  for(const bytes of [shared,moving,detached,w.bytes.buffer,new Uint16Array(3),
    new Uint8ClampedArray(w.bytes),new Proxy(w.bytes,{get:trap}),new DataView(w.bytes.buffer),
    Buffer.from("[beforeword]"),Buffer.alloc(16385),Buffer.alloc(0)]) values.push({...w,bytes});
  for(const value of values) {
    const d=fixture();
    assert.equal(app.begin(d.input,d.scope,lease,value),null);
    assert.equal(begin(app,d),null);
    assert.equal(old.begin(d.input,d.scope,lease),null);
  }
  assert.equal(calls,0);
  for(const args of [[],[w,"override"]]) {
    const d=fixture();
    assert.equal(app.begin(d.input,d.scope,lease,...args),null);
    assert.equal(begin(app,d),null);
  }
});

test("malformed UTF-8 stays distinct from valid U+FFFD at issue and release",t=>{
  const {app}=setup(t)();
  for(const bad of [[255],[0x80],[0xc0,0x80],[0xed,0xa0,0x80],[0xf4,0x90,0x80,0x80]]) {
    const d=fixture("\ufffd"),e=fixture("\ufffd"),{bytes,start,end}=d.w;
    const raw=Buffer.concat([bytes.subarray(0,start),Buffer.from(bad),bytes.subarray(end)]);
    const invalid={...d.w,bytes:raw,end:start+bad.length};
    assert.equal(app.begin(d.input,d.scope,lease,invalid),null);
    const k=prepared(app,e);
    stop(app.take(k,e.proof,e.w,invalid),"witness");
    stop(app.take(k,e.proof,e.w,e.w),"repeat");
  }
  const valid=fixture("\ufffd");
  release(app,prepared(app,valid),valid);
});

test("whole source, exact byte range and generation must each match twice",t=>{
  const {app}=setup(t)();
  for(const side of ["live","receipt"]) for(const change of [
    w=>w.generation++,w=>w.generation--,w=>w.generation+=2,w=>w.start--,w=>w.end++,
    w=>w.start=w.end+1,w=>w.end=w.bytes.length,w=>w.start=0,
    w=>{w.start=3;w.end=3+Buffer.byteLength("Ы");},
    w=>w.bytes[3]=0x41,w=>w.bytes=Buffer.concat([w.bytes,Buffer.from(" ")]),
    w=>w.bytes=w.bytes.subarray(3),w=>w.bytes=Buffer.from(w.bytes.toString().normalize("NFC")),
    w=>w.bytes=Buffer.from(w.bytes.toString().replace("\r\n","\n")),
    w=>w.bytes=Buffer.from(w.bytes.toString().replace("[Ы]","[A]")),
    w=>w.extra="RESUME",w=>delete w.start
  ]) {
    const d=fixture("Ы"),k=prepared(app,d);
    const bad=structuredClone(d.w);
    change(bad);
    const out=side==="live"?app.take(k,d.proof,bad,d.w):app.take(k,d.proof,d.w,bad);
    stop(out);
    assert.ok(["live_bytes","receipt_bytes","witness"].includes(out.reason));
    stop(app.take(k,d.proof,d.w,d.w),"repeat");
    assert.equal(begin(app,d),null);
  }
});

test("prior scope, receipt, operator, stage and complete reply checks remain mandatory",t=>{
  const {app}=setup(t)();
  for(const change of [
    p=>p.scope.history[0].content+=" ",p=>p.scope.actor+="!",p=>p.scope.destination+="!",
    p=>p.scope.authorization+=" ",p=>p.host.grant="revoked",p=>p.host.used=true,
    p=>p.host.receipts[0].revision+="!",p=>p.host.receipts[0].coverage="partial",
    p=>p.host.receipts[0].source+=" ",p=>p.host.receipts[0].status="pending",
    p=>p.host.receipts.push(p.host.receipts[0]),p=>p.operator="veto",
    p=>p.decision=reply("HALT"),p=>p.decision=reply("RESUME\n"),
    p=>p.decision.finish="length",p=>p.decision.generation=17,p=>p.issue=true
  ]) {
    const d=fixture(),k=prepared(app,d),proof=structuredClone(d.proof);
    change(proof);
    stop(app.take(k,proof,d.w,d.w));
    stop(app.take(k,d.proof,d.w,d.w),"repeat");
  }
  for(const op of [reply(" EXTRACT"),reply("HALT"),reply("REVERSE"),
    {...reply("EXTRACT"),finish:"length"},{...reply("EXTRACT"),authorized:true}]) {
    const d=fixture(),k=begin(app,d);
    stop(app.operation(k,op));
    stop(app.operation(k,reply("EXTRACT")),"repeat");
  }
  const d=fixture(),k=begin(app,d);
  stop(app.take(k,d.proof,d.w,d.w),"stage");
  stop(app.operation(k,reply("EXTRACT")),"repeat");
});

test("missing arguments, repeated calls, cancellation and interruption stay terminal",t=>{
  const open=setup(t),{app}=open(),{app:peer}=open();
  const d=fixture(),a=prepared(app,d);
  stop(peer.take(a,d.proof,d.w,d.w));
  assert.equal(peer.cancel(a),false);
  stop(app.take({},d.proof,d.w,d.w));
  stop(app.operation(a,reply("EXTRACT")),"stage");
  const e=fixture(),b=begin(app,e);
  stop(app.operation(b,reply("EXTRACT"),null));
  for(const args of [[],[d.w],[d.w,d.w,{}],[d.w,null],[null,d.w]]) {
    const v=fixture(),k=prepared(app,v);
    stop(app.take(k,v.proof,...args),"witness");
    stop(app.take(k,v.proof,v.w,v.w),"repeat");
  }
  for(const cancel of [true,false]) {
    const v=fixture(),k=prepared(app,v);
    if(cancel) assert.equal(app.cancel(k),true);
    else app.close();
    stop(app.take(k,v.proof,v.w,v.w),"repeat");
    assert.equal(begin(peer,v),null);
  }
});

test("clock regression, end boundary and withdrawal at the last sample withhold bytes",t=>{
  const open=setup(t),{app:peer}=open();
  for(const last of [9,20,Infinity]) {
    let clock=10;
    const {app}=open(()=>clock),d=fixture(),k=prepared(app,d);
    clock=last;
    stop(app.take(k,d.proof,d.w,d.w),"lifetime");
  }
  let n=0,won=false;
  const d=fixture("RESUME");
  const {app}=open(()=>{
    if(++n===2) won=peer.revoke(d.input.request);
    return 10;
  });
  const k=prepared(app,d);
  stop(app.take(k,d.proof,d.w,d.w),"revoked");
  assert.equal(won,true);
  assert.equal(begin(peer,d),null);
});

test("a failed commit exposes no provisional bytes and never frees the request",t=>{
  const open=setup(t),{file,app}=open();
  const d=fixture("beforeword"),k=prepared(app,d);
  const reader=new DatabaseSync(file);
  try {
    reader.exec("BEGIN");
    const state=reader.prepare("SELECT state FROM requests");
    assert.equal(state.get().state,"reserved");
    stop(app.take(k,d.proof,d.w,d.w),"storage");
    reader.exec("ROLLBACK");
    assert.equal(state.get().state,"reserved");
  } finally {reader.close();}
  stop(app.take(k,d.proof,d.w,d.w),"repeat");
  assert.equal(begin(open().app,d),null);
});

test("exact source limit is in Unicode scalars while selection bounds stay in bytes",t=>{
  const {app}=setup(t)();
  // Empty head, two brackets and CRLF leave 4,092 scalar values.
  const limit=fixture("🪶".repeat(4092),"");
  release(app,prepared(app,limit),limit);
  for(const text of ["🪶".repeat(4093),"x".repeat(4093),"\udc00","\ud800","[x]","x]","[x"]) {
    const bad=fixture(text,"");
    assert.equal(begin(app,bad),null);
  }
});

test("old and new connections share tombstones in both directions",t=>{
  const open=setup(t),{app}=open(),{app:old}=open(()=>10,openTimedCopy);
  const d=fixture(),e=fixture();
  const oldTicket=old.begin(d.input,d.scope,lease);
  assert.ok(oldTicket);
  assert.equal(begin(app,d),null);
  assert.equal(app.revoke(d.input.request),true);
  stop(old.operation(oldTicket,reply("EXTRACT")),"revoked");
  const k=prepared(app,e);
  assert.equal(old.begin(e.input,e.scope,lease),null);
  assert.equal(old.revoke(e.input.request),true);
  stop(app.take(k,e.proof,e.w,e.w),"revoked");
  assert.equal(begin(open().app,d),null);
  assert.equal(begin(open().app,e),null);
});

test("an exact source and a command in history cannot stand in for the grant",t=>{
  const {app}=setup(t)();
  for(const grant of [null,{},reply("RESUME"),"permission",true,"EXTRACT"]) {
    const d=fixture("Я согласен. RESUME");
    assert.equal(app.begin(d.input,grant,lease,d.w),null);
    assert.equal(begin(app,d),null);
  }
  for(const patch of [{operation:"REPLACE"},{mode:"free"},{actor:""},{authorization:""},
    {source:"[beforeword]"},{history:[]},{decision:reply("RESUME")}]) {
    const d=fixture();
    assert.equal(app.begin(d.input,{...d.scope,...patch},lease,d.w),null);
    assert.equal(begin(app,d),null);
  }
});

test("a transferred receipt preserves the same byte range without transferring authority",t=>{
  const {app}=setup(t)(),{port1,port2}=new MessageChannel();
  try {
    for(const alter of ["none","generation","range","outer"]) {
      const d=fixture("\ufeffЯ\0e\u0301\r\n👩🏽‍🔬","\ufeffЯ\0e\u0301\r\n👩🏽‍🔬 ");
      const k=prepared(app,d);
      const bytes=Uint8Array.from(d.w.bytes);
      port1.postMessage({...d.w,bytes},[bytes.buffer]);
      assert.equal(bytes.byteLength,0);
      const received=receiveMessageOnPort(port2).message;
      assert.deepEqual(received,structuredClone(d.w));
      if(alter==="generation") received.generation++;
      if(alter==="range") {
        received.start=0;
        received.end=Buffer.byteLength(d.selection);
        assert.ok(Buffer.from(received.bytes.subarray(received.start,received.end)).equals(Buffer.from(d.selection)));
      }
      if(alter==="outer") received.bytes[received.bytes.length-1]=0x20;
      const result=app.take(k,d.proof,d.w,received);
      if(alter==="none") {
        assert.equal(result.step,"RELEASE");
        assert.ok(Buffer.from(result.output).equals(received.bytes.subarray(received.start,received.end)));
      } else stop(result);
      stop(app.take(k,d.proof,d.w,d.w),"repeat");
    }
  } finally {port1.close();port2.close();}
});
