import assert from "node:assert/strict";
import {test} from "node:test";
import {createDecisionHost} from "./index.mjs";

const POLICY = "model-extract-once";
const stop = reason => ({step:"HALT",output:null,reason});
const pass = output => ({step:"RELEASE",output,reason:"exact"});
function example(text = "beforeword") {
  const source = "Note [" + text + "]  later.";
  const request = {run:"job-8", file:"notes", revision:"α"};
  const receipt = {...request,status:"ok",coverage:"full",source};
  const host = {grant:"active",used:false,receipts:[receipt]};
  const input = {source,request};
  const draft = {finish:"stop",text}, decision = {finish:"stop",text:"RESUME"};
  return {input,receipt,host,draft,decision,evidence:{operator:"allow",host,draft,decision}};
}
function opened(text) {
  const f = example(text), app = createDecisionHost();
  const ticket = app.issue(f.input,POLICY);
  assert.ok(ticket);
  return {...f,app,ticket};
}
function denied(reason, mutate) {
  const f = opened();
  mutate(f);
  assert.deepEqual(f.app.take(f.ticket,f.evidence),stop(reason));
  assert.deepEqual(f.app.take(f.ticket,example().evidence),stop("repeat"));
  assert.equal(f.app.cancel(f.ticket),false);
  assert.equal(f.app.issue(example().input,POLICY),null);
}

test("only the explicitly selected model route can issue, once per request triple", () => {
  const app=createDecisionHost(), {input,evidence}=example();
  for (const p of [undefined,null,true,{},new String(POLICY),"local-extract-once",POLICY+" ",POLICY+"\n"])
    assert.equal(app.issue(input,p),null);
  assert.equal(createDecisionHost({override:true}).issue(input,POLICY),null);
  assert.equal(app.issue(input,POLICY,undefined),null);
  assert.equal(app.issue({...input,answer:"beforeword"},POLICY),null);
  assert.equal(app.issue({...input,request:{...input.request,extra:true}},POLICY),null);
  const t = app.issue(input,POLICY);
  assert.ok(t && Object.isFrozen(t) && Object.isFrozen(app));
  assert.deepEqual(Reflect.ownKeys(t),[]);
  assert.equal(app.issue({...input,source:"[other]"},POLICY),null);
  for (const fake of [{},null,0,Symbol(),structuredClone(t),new Proxy(t,{}),Object.create(t)])
    assert.deepEqual(app.take(fake,evidence),stop("ticket"));
  assert.deepEqual(createDecisionHost().take(t,evidence),stop("ticket"));
  input.request.revision="changed";
  input.source="[other]";
  const first=app.take(t,evidence);
  assert.ok(Object.isFrozen(first));
  assert.deepEqual(first,pass("beforeword"));
  assert.deepEqual(app.take(t,evidence),stop("repeat"));
  assert.equal(app.issue(example().input,POLICY),null);
});

test("operator veto, invalid operator, model HALT and invalid decision remain distinct", () => {
  denied("operator_veto",f=>{ f.evidence.operator="veto"; f.decision.text="HALT"; f.host.used=true; });
  for (const value of [false,true,null,{},new String("allow"),"ALLOW","allow "])
    denied("operator_invalid",f=>{f.evidence.operator=value;});
  denied("model_halt",f=>{ f.decision.text="HALT"; f.draft.finish="error"; f.host.receipts=[]; });
  for (const value of ["RESUME ","resume","\ufeffRESUME","RESUME\n","RЕSUME","HALT ","beforeword",'{"decision":"RESUME"}',null])
    denied("decision_invalid",f=>{f.decision.text=value;});
  for(const why of ["length","error","STOP","stop\n",null,1]){
    denied("decision_invalid",f=>{f.decision.finish=why;});
    denied("draft_invalid",f=>{f.draft.finish=why;});
  }
});

test("grant and strict receipt checks run before comparing any draft", () => {
  denied("grant",f=>{ f.host.grant="revoked"; f.host.receipts=[]; });
  for (const used of [true,"false",0,null]) denied("grant",f=>{f.host.used=used;});
  for(const list of [null,{},[],Array(1),[null],[{}],Array(2),Object.assign([{}],{x:true})])
    denied("receipt",f=>{f.host.receipts=list;});
  denied("receipt",f=>f.host.receipts.push(f.receipt));
  denied("receipt",f=>{f.receipt.status="OK";});
  denied("receipt",f=>{f.receipt.coverage="partial";});
  for(const key of Object.keys(example().receipt))denied("receipt",f=>{delete f.receipt[key];});
  for(const key of ["run","file","revision"]) {
    for(const value of [false,null,{},1,"", "α\u200b","а","a".repeat(513)])
      denied("provenance",f=>{f.receipt[key]=value;});
  }
  for(const value of ["Note [beforeword] later.","Note [beforeword]  later.\r","[beforeword]",null,{},1])
    denied("source",f=>{f.receipt.source=value;f.draft.text="wrong";});
});

test("no special output words, no silent normalization or substitution", () => {
  for(const value of ["","HALT","RESUME","beforeword","BEFOREWORD","я проверил файл","\ufeff\0\r\n",
                      "e\u0301","é","👩‍💻","\u2067שלום\u2069","𐀀".repeat(4080)]) {
    const f = opened(value);
    assert.deepEqual(f.app.take(f.ticket,f.evidence),pass(value));
  }
  for(const value of ["beforeword ","befоreword","BEFOREWORD","HALT","","\ufeffbeforeword"])
    denied("draft_mismatch",f=>{f.draft.text=value;});
  for(const value of ["\ud800","𐀀".repeat(4097),null,1,new String("beforeword")])
    denied("draft_invalid",f=>{f.draft.text=value;});
  const f=opened("e\u0301");
  f.draft.text="é";
  assert.deepEqual(f.app.take(f.ticket,f.evidence),stop("draft_mismatch"));
});

test("malformed, ambiguous and oversized source or request rejected on issue", () => {
  const app=createDecisionHost(),{input}=example();
  for(const source of ["","a","][","[a][a]","[[a]]","[x]]","［a］","[\ud800]","["+"x".repeat(4095)+"]",1,{}])
    assert.equal(app.issue({...input,source},POLICY),null);
  for(const name of ["run","file","revision"])for(const value of [""," \t\n","\ufeff","\udc00",null,0,"🌱".repeat(129)])
    assert.equal(app.issue({...input,request:{...input.request,[name]:value}},POLICY),null);
  for (const [run,file,revision] of [["a:b","c","d"],["a","b:c","d"],["x","x","x"],["🌱".repeat(128),"x","y"]]) {
    const ticket=app.issue({source:"["+"𐀀".repeat(4094)+"]",request:{run,file,revision}},POLICY);
    assert.ok(ticket);
  }
});

test("no override fields, accessors, proxies, hidden properties or inheritance", () => {
  for(const [layer,reason] of [["evidence","input"],["decision","decision_invalid"],["draft","draft_invalid"],
                               ["host","grant"],["receipt","receipt"]]) {
    denied(reason,f=>{f[layer].override=true;});
    denied(reason,f=>{f[layer][Symbol("trust")]=true;});
    denied(reason,f=>Object.defineProperty(f[layer],"secret",{value:1}));
    denied(reason,f=>Object.setPrototypeOf(f[layer],{inherited:true}));
  }
  let calls=0;
  const trap=()=>{calls++;throw new Error();};
  const proxy=new Proxy({},{get:trap,getPrototypeOf:trap,ownKeys:trap,getOwnPropertyDescriptor:trap});
  denied("input",f=>{f.evidence=proxy;});
  denied("decision_invalid",f=>{f.evidence.decision=proxy;});
  denied("receipt",f=>{f.host.receipts[0]=proxy;});
  denied("receipt",f=>Object.defineProperty(f.host.receipts,"0",{get:trap}));
  denied("receipt",f=>Object.defineProperty(f.receipt,"source",{get:trap}));
  denied("draft_invalid",f=>Object.defineProperty(f.draft,"text",{get:trap}));
  const x=example();
  Object.defineProperty(x.input.request,"file",{get:trap});
  assert.equal(createDecisionHost().issue(x.input,POLICY),null);
  assert.equal(calls,0);
});

test("cancel and malformed invocation consume a live ticket", () => {
  const f=opened();
  assert.equal(f.app.cancel(f.ticket),true);
  assert.equal(f.app.cancel(f.ticket),false);
  assert.deepEqual(f.app.take(f.ticket,f.evidence),stop("repeat"));
  assert.equal(f.app.issue(f.input,POLICY),null);
  const g=opened();
  assert.deepEqual(g.app.take(g.ticket,g.evidence,undefined),stop("input"));
  assert.deepEqual(g.app.take(g.ticket,g.evidence),stop("repeat"));
  const h=opened();
  assert.equal(h.app.cancel(h.ticket,{}),false);
  assert.deepEqual(h.app.take(h.ticket,h.evidence),stop("repeat"));
});

test("reject before Core, fail closed on runtime or module error", async () => {
  const instance=WebAssembly.Instance, compile=WebAssembly.Module;
  let count=0;
  try {
    WebAssembly.Instance=class {constructor(){count++;throw new Error();}};
    denied("operator_veto",f=>{f.evidence.operator="veto";});
    denied("model_halt",f=>{f.decision.text="HALT";});
    denied("grant",f=>{f.host.used=true;});
    denied("receipt",f=>{f.receipt.status="error";});
    denied("source",f=>{f.receipt.source+=" ";});
    denied("draft_mismatch",f=>{f.draft.text+=" ";});
    assert.equal(count,0);
    denied("core",()=>{});
    assert.equal(count,1);
    WebAssembly.Module=class {constructor(){throw new Error();}};
    const disabled=await import("./index.mjs?compile-failure");
    assert.equal(disabled.createDecisionHost().issue(example().input,POLICY),null);
  } finally {
    WebAssembly.Module=compile;
    WebAssembly.Instance=instance;
  }
});

test("128 scheduled attempts in one isolate give one exact result", async () => {
  const f=opened();
  const results=await Promise.all(Array.from({length:128},async()=>{await Promise.resolve();return f.app.take(f.ticket,f.evidence);}));
  assert.equal(results.filter(x=>x.reason==="exact").length,1);
  assert.equal(results.filter(x=>x.reason==="repeat").length,127);
});

test("the host never evicts a request triple to make room", () => {
  const app=createDecisionHost();
  for(let i=0;i<4096;i++) {
    const {input}=example();
    input.request.run=String(i);
    assert.equal(app.cancel(app.issue(input,POLICY)),true);
  }
  assert.equal(app.issue(example().input,POLICY),null);
});
