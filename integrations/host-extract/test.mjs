import {test} from "node:test";
import assert from "node:assert/strict";
import {createHost} from "./index.mjs";

const POLICY = "local-extract-once";
const SOURCE = "Note [beforeword]  later.";
const REQUEST = Object.freeze({run:"run-α", file:"notes.txt", revision:"r3"});
const halt = {step:"HALT", output:null};
const returned = output => ({step:"RETURN", output});
const input = (source=SOURCE, request=REQUEST) => ({source, request:{...request}});
const evidence = (source=SOURCE, request=REQUEST) => ({grant:"active", used:false, receipts:[
  {...request, status:"ok", coverage:"full", source},
]});
const issue = (h, source=SOURCE, request=REQUEST) => {
  const ticket = h.issue(input(source,request),POLICY);
  assert.ok(ticket);
  return ticket;
};

function blocked(e) {
  const h = createHost(), ticket = issue(h);
  assert.deepEqual(h.take(ticket,e),halt);
  assert.deepEqual(h.take(ticket,evidence()),halt);
  assert.equal(h.cancel(ticket),false);
  assert.equal(h.issue(input(),POLICY),null);
}

test("default refusal and exact policy, no extra arguments", () => {
  const h = createHost();
  assert.equal(h.issue(input()),null);
  for (const policy of [null, true, 1, {}, new String(POLICY), "LOCAL-EXTRACT-ONCE", POLICY+" ", POLICY+"\n"]) {
    assert.equal(h.issue(input(),policy),null);
  }
  assert.equal(createHost({allow:true}).issue(input(),POLICY),null);
  assert.equal(h.issue(input(),POLICY,{}),null);
  assert.deepEqual(h.take(null,evidence()),halt);
  const t = issue(h);
  assert.deepEqual(h.take(t,evidence(),undefined),halt);
  assert.deepEqual(h.take(t,evidence()),halt);
});

test("opaque identity, one host, one attempt and no reissue", () => {
  const h = createHost(), t = issue(h);
  assert(Object.isFrozen(h) && Object.isFrozen(t));
  assert.deepEqual(Reflect.ownKeys(t),[]);
  for (const bad of [null, {}, undefined, 1, "", Symbol(), Object.create(t), new Proxy(t,{}), structuredClone(t)]) {
    assert.deepEqual(h.take(bad,evidence()),halt);
    assert.equal(h.cancel(bad),false);
  }
  assert.deepEqual(createHost().take(t,evidence()),halt);
  assert.equal(h.issue(input("New [value]"),POLICY),null);
  const result = h.take(t,evidence());
  assert(Object.isFrozen(result));
  assert.deepEqual(result,returned("beforeword"));
  assert.deepEqual(h.take(t,evidence()),halt);
  assert.equal(h.issue(input(),POLICY),null);
});

test("cancel is terminal and precedes any use", () => {
  const h=createHost(), ticket=issue(h);
  assert.equal(h.cancel(ticket),true);
  assert.equal(h.cancel(ticket),false);
  assert.deepEqual(h.take(ticket,evidence()),halt);
  assert.equal(h.issue(input(),POLICY),null);
  const other=createHost(), t=issue(other);
  assert.equal(other.cancel(t,{}),false);
  assert.deepEqual(other.take(t,evidence()),halt);
});

test("model or operator fields never enable an alternate path", () => {
  for (const [key,value] of [["model","RESUME"],["operator","HALT"],["veto",false],["finish","stop"],
                             ["draft","beforeword"],["report","I checked the file."]]) {
    const h=createHost();
    assert.equal(h.issue({...input(),[key]:value},POLICY),null);
    blocked({...evidence(),[key]:value});
    const row=evidence();
    row.receipts[0][key]=value;
    blocked(row);
  }
});

test("exact property sets at all four object boundaries", () => {
  for (const layer of ["input","request","host","receipt"]) {
    const check = mutation => {
      const p=input(), e=evidence(), h=createHost();
      const obj={input:p,request:p.request,host:e,receipt:e.receipts[0]}[layer];
      mutation(obj);
      if (layer==="input" || layer==="request") assert.equal(h.issue(p,POLICY),null);
      else blocked(e);
    };
    const sample={input:input(),request:REQUEST,host:evidence(),receipt:evidence().receipts[0]}[layer];
    for (const key of Object.keys(sample)) check(obj => { delete obj[key]; });
    check(obj => {obj.extra=false;});
    check(obj => {obj[Symbol("extra")]=1;});
    check(obj => Object.defineProperty(obj,"extra",{value:0}));
    check(obj => Object.setPrototypeOf(obj,{inherited:true}));
  }
});

test("data-only inputs never invoke getters or proxy traps", () => {
  let calls=0;
  const trap=()=>{calls++; throw Error("caller code executed");};
  const spy=new Proxy({}, {get:trap, ownKeys:trap, getPrototypeOf:trap, getOwnPropertyDescriptor:trap});
  for (const key of ["source","request"]) {
    const p=input();
    Object.defineProperty(p,key,{get:trap,enumerable:true});
    assert.equal(createHost().issue(p,POLICY),null);
  }
  const p=input();
  p.request=spy;
  assert.equal(createHost().issue(p,POLICY),null);
  blocked(spy);
  const e=evidence();
  e.receipts[0]=spy;
  blocked(e);
  const list=evidence();
  list.receipts=new Proxy(list.receipts,{get:trap});
  blocked(list);
  const accessor=evidence();
  Object.defineProperty(accessor.receipts,"0",{get:trap});
  blocked(accessor);
  const receipt=evidence();
  Object.defineProperty(receipt.receipts[0],"source",{get:trap});
  blocked(receipt);
  assert.equal(calls,0);
});

test("a single dense array entry and a current active grant are required", () => {
  const r=evidence().receipts[0];
  for (const list of [null,{},[],[r,r],Array(1),[undefined],[null],[{}],Object.assign([r],{x:1}),
                      Object.assign([r],{[Symbol("x")]:true}),{"0":r,length:1}]) {
    blocked({...evidence(),receipts:list});
  }
  for (const grant of [true, "ACTIVE", "active ", "spent", "", null]) blocked({...evidence(),grant});
  for (const used of [true,0,"false",null,undefined]) blocked({...evidence(),used});
  for (const key of ["status","coverage","run","file","revision","source"]) {
    for (const mutation of [s=>s+" ",s=>s+"\u200b",s=>s.toUpperCase(),()=>new String(r[key]),()=>null]) {
      const e=evidence();
      e.receipts[0][key]=mutation(r[key]);
      blocked(e);
    }
  }
});

test("rejections precede the first WASM instance", () => {
  const saved=WebAssembly.Instance;
  let calls=0;
  try {
    WebAssembly.Instance=new Proxy(saved,{construct(target,args){calls++;return Reflect.construct(target,args);}});
    for (const key of Object.keys(evidence().receipts[0])) {
      const e=evidence();
      e.receipts[0][key]+="!";
      blocked(e);
    }
    blocked({...evidence(),used:true});
    blocked({...evidence(),grant:"revoked"});
    blocked({...evidence(),receipts:[]});
    assert.equal(calls,0);
    const h=createHost(), t=issue(h);
    assert.equal(calls,0);
    assert.deepEqual(h.take(t,evidence()),returned("beforeword"));
    assert.equal(calls,1);
    assert.deepEqual(h.take(t,evidence()),halt);
    assert.equal(calls,1);
  } finally {
    WebAssembly.Instance=saved;
  }
});

test("host snapshots request values and compares independent receipt bytes", () => {
  const h=createHost(), p=input();
  const t=h.issue(p,POLICY);
  p.source="new [other]";
  p.request.file="changed";
  assert.deepEqual(h.take(t,evidence()),returned("beforeword"));
  for (const changed of [SOURCE.replace("  "," "),SOURCE+"\n","\ufeff"+SOURCE,SOURCE.replace(".","!"),
                         SOURCE.replace("e","е"),SOURCE.replace("[","[\u0000")]) {
    blocked(evidence(changed));
  }
  const other = createHost();
  const ticket=issue(other,"é [x]");
  assert.deepEqual(other.take(ticket,evidence("e\u0301 [x]")),halt);
});

test("no malformed scalars or ambiguous ASCII delimiters", () => {
  for (const source of ["","x","[","]","][","[x][y]","[[x]]","[x]]","[x][","［x］",
                        "[\ud800]","\udc00[x]","[x]\ud800",null,[],new String("[x]"),"["+"a".repeat(4095)+"]"]) {
    assert.equal(createHost().issue(input(source),POLICY),null);
  }
});

test("empty, invisible, decomposed and supplementary output survive exactly", () => {
  for (const value of ["","\ufeffA\u0000\r\n","e\u0301","é","\u2067שלום\u2069","👩‍💻","BEFOREWORD",
                       "HALT","RESUME","I checked the file.","𐀀".repeat(4094)]) {
    const source="["+value+"]", h=createHost();
    assert.deepEqual(h.take(issue(h,source),evidence(source)),returned(value));
  }
});

test("request IDs are bounded, independent and opaque", () => {
  for (const key of Object.keys(REQUEST)) {
    for (const value of [0,{},null,undefined,"","  \t","\ud800","x".repeat(513),"🌱".repeat(129)]) {
      assert.equal(createHost().issue(input(SOURCE,{...REQUEST,[key]:value}),POLICY),null);
    }
  }
  const h=createHost();
  for (const [run,file,revision] of [["same","same","same"],["a:b","c","d"],["a","b:c","d"],
                                     ["🌱".repeat(128),"notes","5"]]) {
    const req={run,file,revision};
    const t=issue(h,SOURCE,req);
    assert.deepEqual(h.take(t,evidence(SOURCE,req)),returned("beforeword"));
  }
});

test("128 scheduled attempts have exactly one local winner", async () => {
  const h=createHost(), t=issue(h);
  const all=await Promise.all(Array.from({length:128},async()=>{await Promise.resolve();return h.take(t,evidence());}));
  assert.equal(all.filter(x=>x.step==="RETURN").length,1);
  assert.equal(all.filter(x=>x.step==="HALT" && x.output===null).length,127);
});

test("capacity never evicts spent request keys", () => {
  const h=createHost();
  for (let n=0; n<4096; n++) assert(h.cancel(issue(h,SOURCE,{...REQUEST,run:String(n)})));
  assert.equal(h.issue(input(),POLICY),null);
  assert.equal(h.issue(input(SOURCE,{...REQUEST,run:"0"}),POLICY),null);
});

test("module or instance failure cannot yield text or revive an attempt", async () => {
  const saved=WebAssembly.Instance, compiler=WebAssembly.Module;
  try {
    WebAssembly.Module=class {constructor(){throw Error("compile failed");}};
    const disabled=await import("./index.mjs?compile-failure");
    assert.equal(disabled.createHost().issue(input(),POLICY),null);
  } finally {
    WebAssembly.Module=compiler;
  }
  const h=createHost(), t=issue(h);
  try {
    WebAssembly.Instance=class {constructor(){throw Error("instance failed");}};
    assert.deepEqual(h.take(t,evidence()),halt);
  } finally {
    WebAssembly.Instance=saved;
  }
  assert.deepEqual(h.take(t,evidence()),halt);
});
