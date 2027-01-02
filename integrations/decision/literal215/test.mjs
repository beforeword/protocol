// Kirill Shebetov · beforeword.xyz · each test uses an isolated ledger.
import {test} from "node:test";
import assert from "node:assert/strict";
import {mkdtempSync,rmSync,writeFileSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {fileURLToPath} from "node:url";
import {spawnSync} from "node:child_process";
import {DatabaseSync} from "node:sqlite";
import {initializeLedger,openByteCopy} from "../literal214/index.mjs";
import {openProposalCopy,compareProposal} from "./index.mjs";
import {fixture,reply,begin,take} from "./fixture.mjs";

let index=0;
const sample=(pick,path)=>fixture("check-"+(++index),pick,path);
function setup(t) {
  const directory = mkdtempSync(join(tmpdir(),"beforeword-core-215-"));
  const path = join(directory,"ledger.sqlite");
  initializeLedger(path);
  const apps=[];
  t.after(()=>{
    try { for (const app of apps) app.close(); }
    finally { rmSync(directory,{recursive:true,force:true}); }
  });
  return (clock=()=>15,open=openProposalCopy)=>{
    const app=open(path,clock);
    apps.push(app);
    return {app,path};
  };
}
function prepared(app,d) {
  const ticket=begin(app,d);
  assert.ok(ticket && Object.isFrozen(ticket));
  assert.deepEqual(Reflect.ownKeys(ticket),[]);
  const decision=app.operation(ticket,reply("EXTRACT"));
  assert.ok(Object.isFrozen(decision));
  assert.deepEqual(decision,{step:"DECISION"});
  return ticket;
}
function halted(result,reason) {
  assert.ok(Object.isFrozen(result));
  assert.deepEqual(result,{step:"HALT",output:null,reason:reason??result.reason});
}
function denied(app,d,ticket,reason) {
  halted(take(app,ticket,d),reason);
  halted(take(app,ticket,d),"repeat");
  assert.equal(begin(app,d),null);
}
function released(app,d,ticket) {
  const result=take(app,ticket,d);
  assert.ok(Object.isFrozen(result));
  assert.deepEqual(result,{step:"RELEASE",origin:"source",path:d.permit.path,output:d.selection,
    actor:"reader",destination:"local-draft",reason:"exact"});
  assert.ok(Buffer.from(result.output).equals(d.current.bytes.subarray(d.current.start,d.current.end)));
  halted(take(app,ticket,d),"repeat");
}

test("checked and source paths preserve all supported characters, including empty selections",t=>{
  const {app}=setup(t)();
  for (const path of ["checked","source"]) {
    for (const x of ["","Я","beforeword","RESUME","HALT","EXTRACT","«We».","\ufeff\0e\u0301\r\n👩🏽‍🔬"," 読む\tعَرَبي\u00a0"]) {
      const d=sample(x,path),ticket=prepared(app,d);
      released(app,d,ticket);
    }
  }
});
test("period, script, case, invisible characters and Unicode normalization stay distinct",t=>{
  const {app}=setup(t)();
  for (const [x,y] of [["«We».","«We»"],["нЕ ЗдЕсЬ /","нE ЗдЕсЬ /"],["• пОсЕрЕдИнЕ","• пОсЕрЕдИНЕ"],
    ["е\u0308","ё"],["\u00a0"," "],["x\u200b","x"],["\ufeffX","X"],["\r\n","\n"],["a\0","a"],[""," "]]) {
    const d=sample(x),ticket=prepared(app,d);
    d.proposal.reply=reply(y);
    const before=structuredClone(d.proposal);
    denied(app,d,ticket,"proposal_different");
    assert.deepEqual(d.proposal,before);
  }
});
test("only a complete stop can match and incomplete replies cannot be resubmitted",t=>{
  const {app}=setup(t)();
  for (const finish of ["length","error","missing","withheld","STOP","stop ",null,1]) {
    const d=sample(),ticket=prepared(app,d);
    d.proposal.reply.finish=finish;
    halted(take(app,ticket,d),"proposal_unfinished");
    d.proposal.reply.finish="stop";
    halted(take(app,ticket,d),"repeat");
  }
});
test("missing proposals and a third channel cannot select the source path",t=>{
  const {app}=setup(t)();
  const d=sample(),ticket=prepared(app,d);
  halted(app.take(ticket,d.confirm,d.current,d.receipt),"arity");
  d.permit.path=d.confirm.path="source";
  assert.equal(begin(app,d),null);
  const fresh=sample(d.selection,"source");
  released(app,fresh,prepared(app,fresh));
  for (const extra of [null,undefined,{reply:reply("beforeword")}]) {
    const s=sample("beforeword","source"),k=prepared(app,s);
    halted(app.take(k,s.confirm,s.current,s.receipt,extra),"arity");
    halted(take(app,k,s),"repeat");
  }
});
test("no silent recovery after a changed answer, including after reopen on the earlier API",t=>{
  const open=setup(t),{app}=open();
  const d=sample("«They»."),ticket=prepared(app,d);
  d.proposal.reply.text="«They»";
  halted(take(app,ticket,d),"proposal_different");
  app.close();
  d.permit.path=d.confirm.path="source";
  assert.equal(begin(open().app,d),null);
  assert.equal(open(()=>15,openByteCopy).app.begin(d.input,d.permit.scope,d.period,d.original),null);
  assert.equal(d.proposal.reply.text,"«They»");
});
test("identical text does not let two requests exchange replies",t=>{
  const {app}=setup(t)();
  const a=sample(),b=sample(),ka=prepared(app,a),kb=prepared(app,b);
  [a.proposal,b.proposal]=[b.proposal,a.proposal];
  denied(app,a,ka,"request");
  denied(app,b,kb,"request");
  for (const key of ["file","revision","run"]) {
    const d=sample(),ticket=prepared(app,d);
    d.proposal.request[key]+=" ";
    denied(app,d,ticket,"request");
  }
});
test("grant and path are fixed before the operation",t=>{
  const {app}=setup(t)();
  for (const path of ["source","checked"]) {
    const d=sample("слово",path),ticket=prepared(app,d);
    d.confirm.path=path==="source"?"checked":"source";
    denied(app,d,ticket,"path");
  }
  const d=sample(),ticket=prepared(app,d);
  d.permit.path="source";
  d.input.request.run="another";
  d.original.bytes.fill(0);
  d.proposal.request.run="another";
  const result=app.take(ticket,d.confirm,d.current,d.receipt,d.proposal);
  halted(result,"request");
});
test("invalid permits occupy recognizable requests",t=>{
  const {app}=setup(t)();
  for (const permit of [undefined,null,"source",{path:"other"},{scope:{},path:"checked",extra:true}]) {
    const d=sample();
    assert.equal(app.begin(d.input,permit,d.period,d.original),null);
    assert.equal(begin(app,d),null);
  }
  const d=sample();
  assert.equal(app.begin(d.input,d.permit,d.period,d.original,true),null);
  assert.equal(begin(app,d),null);
});
test("accessors, proxies, additional fields, symbols and lone surrogates stop without coercion",t=>{
  const {app}=setup(t)();
  let calls=0;
  const hit=()=>{calls++;throw Error("should never run");};
  const values=[{get text(){return hit();},finish:"stop"},
    new Proxy(reply("beforeword"),{get:hit,getPrototypeOf:hit,ownKeys:hit}),
    {...reply("beforeword"),[Symbol()]:true},Object.create(reply("beforeword")),
    {...reply("beforeword"),extra:"x"},reply({toString:hit}),reply("\ud800")];
  for (const value of values) {
    const d=sample(),ticket=prepared(app,d);
    d.proposal.reply=value;
    denied(app,d,ticket,"proposal_invalid");
  }
  for (const part of ["request","reply"]) {
    const d=sample(),ticket=prepared(app,d);
    Object.defineProperty(d.proposal,part,{get:hit});
    denied(app,d,ticket,"proposal");
  }
  const d=sample(),ticket=prepared(app,d);
  Object.defineProperty(d.confirm,"path",{get:hit});
  halted(take(app,ticket,d),"confirmation");
  const bad=sample();
  Object.defineProperty(bad.permit,"path",{get:hit});
  assert.equal(begin(app,bad),null);
  assert.equal(calls,0);
});
test("cancel, early take, operation replay and close are terminal",t=>{
  const open=setup(t),{app}=open();
  const a=sample(),k=begin(app,a);
  denied(app,a,k,"stage");
  const b=sample(),kb=prepared(app,b);
  halted(app.operation(kb,reply("EXTRACT")),"stage");
  halted(take(app,kb,b),"repeat");
  const c=sample(),kc=prepared(app,c);
  assert.equal(app.cancel(kc),true);
  denied(app,c,kc,"repeat");
  const d=sample(),kd=prepared(app,d);
  app.close();
  halted(take(app,kd,d),"repeat");
  assert.equal(begin(open().app,d),null);
});
test("the operation and host decision remain separate from proposed text",t=>{
  const {app}=setup(t)();
  for (const op of ["RESUME","extract","EXTRACT ","beforeword"]) {
    const d=sample(op),ticket=begin(app,d);
    halted(app.operation(ticket,reply(op)));
    halted(take(app,ticket,d),"repeat");
  }
  for (const decision of [reply("EXTRACT"),reply("RESUME "),{text:"RESUME",finish:"length"}]) {
    const d=sample("RESUME"),ticket=prepared(app,d);
    d.confirm.proof.decision=decision;
    denied(app,d,ticket);
  }
});
test("current generation, receipt bytes, scope, veto, clock and revocation remain mandatory",t=>{
  const open=setup(t);
  let now=10;
  const {app}=open(()=>now),peer=open().app;
  for (const path of ["source","checked"]) {
    for (const edit of [d=>d.current.generation+=2, d=>d.receipt.bytes[0]=0,
      d=>d.confirm.proof.scope.destination+=" ",d=>d.confirm.proof.operator="veto",
      d=>peer.revoke(d.input.request)]) {
      const d=sample("Я",path),ticket=prepared(app,d);
      edit(d);
      denied(app,d,ticket);
    }
  }
  const d=sample(),ticket=prepared(app,d);
  now=20;
  denied(app,d,ticket,"lifetime");
});
test("the same ticket cannot escape through a clock callback",t=>{
  let nested,app,d,ticket;
  ({app}=setup(t)(()=>{
    if (ticket) nested=take(app,ticket,d);
    return 15;
  }));
  d=sample();
  ticket=prepared(app,d);
  released(app,d,ticket);
  halted(nested,"repeat");
});
test("database refusal prevents release even with the correct proposal",t=>{
  const open=setup(t),{app,path}=open();
  const d=sample(),ticket=prepared(app,d);
  const db=new DatabaseSync(path);
  try { db.exec("CREATE TABLE changed(s TEXT) STRICT"); } finally {db.close();}
  halted(take(app,ticket,d),"storage");
  halted(take(app,ticket,d),"repeat");
});
test("a literal comparison never conveys an operation or a release",()=>{
  for (const text of ["","[beforeword]","RESUME","\0","\ufeff","𝄞","e\u0301"]) {
    assert.deepEqual(compareProposal(text,reply(text)),{match:true,reason:"exact"});
    assert.deepEqual(compareProposal(text,reply(text+" ")),{match:false,reason:"different"});
  }
  for (const a of [null,undefined,1,"\udfff"]) assert.equal(compareProposal(a,reply(a)).match,false);
  assert.equal(compareProposal("x",reply("x"),true).match,false);
});
test("the offline checker preserves positions and rejects malformed or unpaired arrays",t=>{
  const root=mkdtempSync(join(tmpdir(),"bw215-cli-"));
  t.after(()=>rmSync(root,{recursive:true,force:true}));
  const a=join(root,"a"),b=join(root,"b"),cli=fileURLToPath(new URL("replay.mjs",import.meta.url));
  const run=()=>spawnSync(process.execPath,[cli,a,b],{encoding:"utf8"});
  const rows=[["en","«We»."],["ru","нЕ"],["ru",""],["en","x"],["ru","Ы"],["en","x"],["en","x"]];
  const replies=[["stop","«We»"],["stop","нЕ"],["stop",""],["length",null],["error",null],["missing",null],["withheld",null]];
  writeFileSync(a,JSON.stringify(rows));
  writeFileSync(b,JSON.stringify(replies));
  const good=run();
  assert.equal(good.status,0);
  assert.deepEqual(JSON.parse(good.stdout).all,
    {rows:7,same:2,different:1,stop:3,ungraded:4,length:1,error:1,missing:1,withheld:1});
  for (const x of [[],replies.slice(1),[["stop",null],...replies.slice(1)],[["discard",null],...replies.slice(1)],
    [["length",""],...replies.slice(1)],[["stop","\ud800"],...replies.slice(1)]]) {
    writeFileSync(b,JSON.stringify(x));
    const bad=run();
    assert.equal(bad.status,2);
    assert.equal(bad.stdout,"");
  }
  writeFileSync(b,Buffer.of(0xff));
  assert.equal(run().status,2);
});
