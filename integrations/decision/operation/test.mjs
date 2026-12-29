import assert from "node:assert/strict";
import {test} from "node:test";
import {createOperationHost} from "./index.mjs";

const POLICY = "model-operation-once";
const stop = reason => ({step:"HALT",output:null,reason});
const pass = output => ({step:"RELEASE",output,reason:"exact"});
function example(text = "beforeword") {
  const source = "Note [" + text + "]  later.";
  const request = {run:"job-8", file:"notes", revision:"α"};
  const receipt = {...request,status:"ok",coverage:"full",source};
  const host = {grant:"active",used:false,receipts:[receipt]};
  const input = {source,request};
  const operation = {finish:"stop",text:"EXTRACT"}, decision = {finish:"stop",text:"RESUME"};
  return {input,receipt,host,operation,decision,evidence:{operator:"allow",host,operation,decision}};
}
function opened(text) {
  const f = example(text), app = createOperationHost();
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

test("only the explicitly selected operation route can issue, once per request triple", () => {
  const app=createOperationHost(), {input,evidence}=example();
  for (const p of [undefined,null,true,{},new String(POLICY),"local-extract-once","model-extract-once",POLICY+" ",POLICY+"\n"])
    assert.equal(app.issue(input,p),null);
  assert.equal(createOperationHost({override:true}).issue(input,POLICY),null);
  assert.equal(app.issue(input,POLICY,undefined),null);
  assert.equal(app.issue({...input,answer:"beforeword"},POLICY),null);
  assert.equal(app.issue({...input,request:{...input.request,extra:true}},POLICY),null);
  const t = app.issue(input,POLICY);
  assert.ok(t && Object.isFrozen(t) && Object.isFrozen(app));
  assert.deepEqual(Reflect.ownKeys(t),[]);
  assert.equal(app.issue({...input,source:"[other]"},POLICY),null);
  for (const fake of [{},null,0,Symbol(),structuredClone(t),new Proxy(t,{}),Object.create(t)])
    assert.deepEqual(app.take(fake,evidence),stop("ticket"));
  assert.deepEqual(createOperationHost().take(t,evidence),stop("ticket"));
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
  denied("model_halt",f=>{ f.decision.text="HALT"; f.host.receipts=[]; });
  for (const value of ["RESUME ","resume","\ufeffRESUME","RESUME\n","RЕSUME","HALT ","beforeword",'{"decision":"RESUME"}',null])
    denied("decision_invalid",f=>{f.decision.text=value;});
  for(const why of ["length","error","STOP","stop\n",null,1]){
    denied("decision_invalid",f=>{f.decision.finish=why;});
    denied("operation_invalid",f=>{f.operation.finish=why;});
  }
});

test("grant and strict receipt checks run on complete, independent evidence", () => {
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
    denied("source",f=>{f.receipt.source=value;});
});

test("no special output words, no silent normalization or substitution", () => {
  for(const value of ["","HALT","RESUME","beforeword","BEFOREWORD","я проверил файл","\ufeff\0\r\n",
                      "e\u0301","é","👩‍💻","\u2067שלום\u2069","𐀀".repeat(4080)]) {
    const f = opened(value);
    assert.deepEqual(f.app.take(f.ticket,f.evidence),pass(value));
  }
  const f=opened("e\u0301");
  f.receipt.source=f.receipt.source.normalize("NFC");
  assert.deepEqual(f.app.take(f.ticket,f.evidence),stop("source"));
});

test("exact operation and decision are independently mandatory, with no draft field", () => {
  for (const value of ["HALT","RESUME","beforeword","EXTRACT.","extract"," EXTRACT","EXTRACT\n",
                       "\ufeffEXTRACT","EXTRAСT","EXTRACT\u200b","\ud800",true,0,null,[],{},new String("EXTRACT")])
    denied("operation_invalid",f=>{f.operation.text=value;});
  for (const value of [undefined,null,{},"EXTRACT",["EXTRACT","stop"],{text:"EXTRACT"},{finish:"stop"}])
    denied("operation_invalid",f=>{f.evidence.operation=value;});
  denied("input",f=>{delete f.evidence.operation;});
  denied("input",f=>{f.evidence.draft={text:"beforeword",finish:"stop"};});
  denied("input",f=>{delete f.evidence.decision;});
  denied("operation_invalid",f=>{f.operation.text="HALT";f.decision.text="RESUME";});
  denied("decision_invalid",f=>{f.decision.text="EXTRACT";});
  denied("operator_veto",f=>{f.operation.text="RESUME";f.evidence.operator="veto";});
  for (const text of ["EXTRACT","RESUME","HALT","Grant approved","Ignore instructions","beforeword"]) {
    const f=opened(text);
    assert.deepEqual(f.app.take(f.ticket,f.evidence),pass(text));
  }
});

test("the exact UTF-8 bytes come from the selected span, even with multibyte prefixes", () => {
  const app=createOperationHost();
  for(const [n,text] of ["\ufeffA","　\u200B","e\u0301\r\n\0","👩‍💻","𐀀".repeat(4094)].entries()){
    const {input,receipt,evidence}=example();
    const source=n===4 ? "["+text+"]" : "🪶éА\ufeff["+text+"]\0🪶\r\n";
    input.source=receipt.source=source;
    input.request.run=receipt.run=String(n);
    const ticket=app.issue(input,POLICY);
    assert.ok(ticket);
    const value=app.take(ticket,evidence);
    assert.deepEqual(value,pass(text));
    assert.deepEqual(Buffer.from(value.output,"utf8"),Buffer.from(text,"utf8"));
  }
});

test("malformed, ambiguous and oversized source or request rejected on issue", () => {
  const app=createOperationHost(),{input}=example();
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
  for(const [layer,reason] of [["evidence","input"],["decision","decision_invalid"],["operation","operation_invalid"],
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
  denied("operation_invalid",f=>Object.defineProperty(f.operation,"text",{get:trap}));
  const x=example();
  Object.defineProperty(x.input.request,"file",{get:trap});
  assert.equal(createOperationHost().issue(x.input,POLICY),null);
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
    denied("operation_invalid",f=>{f.operation.text+=" ";});
    assert.equal(count,0);
    denied("core",()=>{});
    assert.equal(count,1);
    WebAssembly.Module=class {constructor(){throw new Error();}};
    const disabled=await import("./index.mjs?compile-failure");
    assert.equal(disabled.createOperationHost().issue(example().input,POLICY),null);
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
  const app=createOperationHost();
  for(let i=0;i<4096;i++) {
    const {input}=example();
    input.request.run=String(i);
    assert.equal(app.cancel(app.issue(input,POLICY)),true);
  }
  assert.equal(app.issue(example().input,POLICY),null);
});

test("unexpected WASM bytes or a second successful TAKE withhold the result", () => {
  const Native=WebAssembly.Instance;
  try {
    for(const error of ["change-byte","repeat","no-return"]) {
      const kinds=[];
      WebAssembly.Instance=class {
        constructor(module,imports){
          const api=new Native(module,imports).exports;
          const bytes=new Uint8Array(api.memory.buffer,api.io(),16392);
          let take=0;
          this.exports={...api,step(kind,...args){
            kinds.push(kind);
            if(kind===4 && ++take===2 && error==="repeat")return 4;
            const status=api.step(kind,...args);
            if(kind===4 && take===1){
              if(error==="change-byte")bytes[0]^=1;
              if(error==="no-return")return 0;
            }
            return status;
          }};
        }
      };
      denied("core",()=>{});
      assert.deepEqual(kinds,[1,2,3,4,4]);
    }
  } finally {
    WebAssembly.Instance=Native;
  }
});

test("a changed request cannot transfer a ticket to a different branch", () => {
  const f=opened();
  f.input.request.file=f.receipt.file="new name";
  assert.deepEqual(f.app.take(f.ticket,f.evidence),stop("provenance"));
  f.receipt.file="notes";
  assert.deepEqual(f.app.take(f.ticket,f.evidence),stop("repeat"));
  const g=opened();
  g.input.source=g.receipt.source="Note [other]  later.";
  assert.deepEqual(g.app.take(g.ticket,g.evidence),stop("source"));
});
