// Kirill Shebetov · beforeword.xyz · only the optional public check reads files.
import test from "node:test";
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {spawnSync} from "node:child_process";
import {readFileSync} from "node:fs";
import {failures} from "./failures.mjs";

const all = ["active grant","unused","one receipt","status","coverage","run","file","revision","complete source"];
const original = "\ufeffа[e\u0301🚀] Z";
function sample(source=original) {
  const request = {run:"r",file:"src",revision:"1"};
  const receipt = {...request,status:"ok",coverage:"full",source};
  return {request,host:{grant:"active",used:false,receipts:[receipt]}};
}
function check(source,input,expected) {
  const result = failures(source,input);
  assert.ok(Object.isFrozen(result));
  assert.deepEqual(result,expected);
  return result;
}

test("frozen snapshot, null prototypes and no decision",()=>{
  const data = sample();
  for (const obj of [data,data.request,data.host,data.host.receipts[0]]) Object.setPrototypeOf(obj,null);
  const before = check(original,data,[]);
  data.host.used = true;
  assert.deepEqual(before,[]);
  check(original,data,["unused"]);
  assert.deepEqual(failures(original,data,"RESUME"),all);
  assert.deepEqual(failures(),all);
});

test("independent predicates and fixed order, with an absent or duplicate receipt",()=>{
  const data = sample(), {host} = data, [r] = host.receipts;
  host.grant = "active ";
  host.used = 0;
  r.status = "OK";
  r.coverage = "full\n";
  r.run = "r ";
  r.file = new String("src");
  r.revision = 1;
  r.source = original.slice(1);
  check(original,data,all.filter(s=>s!=="one receipt"));
  for (const receipts of [[],[r,r],null,{},undefined]) {
    const input = sample();
    input.host.receipts = receipts;
    check(original,input,all.slice(2));
  }
});

test("no missing field can pass, including missing values on both sides",()=>{
  for (const part of [d=>d,d=>d.request,d=>d.host,d=>d.host.receipts[0]]) {
    for (const key of Object.keys(part(sample()))) {
      const data = sample();
      delete part(data)[key];
      assert.ok(failures(original,data).length);
    }
  }
  for (const key of ["run","file","revision"]) {
    for (const bad of ["","\n","🚀".repeat(129),"\ud800",undefined,0,{},new String("r")]) {
      const data = sample();
      data.request[key] = data.host.receipts[0][key] = bad;
      check(original,data,[key]);
    }
  }
});

test("exact entire source, valid delimiters and Unicode limits",()=>{
  for (const other of [original.trim(),original.normalize("NFC"),"e\u0301🚀",original+" ",
                      original.replace("а","a"),new String(original)]) {
    check(original,sample(other),["complete source"]);
  }
  const limit = "["+"🚀".repeat(4094)+"]";
  check(limit,sample(limit),[]);
  for (const bad of [limit+"x","[]\ud800","[] [x]","a","x]a[","",null,new String("[x]")])
    check(bad,sample(bad),["complete source"]);
});

test("proxies, accessors, extensions and inherited fields cannot pass or invoke code",()=>{
  let hits = 0;
  const trap = ()=>{ hits++; throw new Error(); };
  const handlers = {get:trap,getPrototypeOf:trap,ownKeys:trap,getOwnPropertyDescriptor:trap};
  for (const path of [[],["request"],["host"],["host","receipts"],["host","receipts",0]]) {
    for (const modify of [x=>new Proxy(x,handlers),
         x=>Object.defineProperty(x,Symbol("extra"),{value:1}),
         x=>Object.defineProperty(x,"extra",{value:1}),
         x=>Object.defineProperty(x,Object.keys(x)[0],{get:trap}),
         x=>Object.defineProperty(x,Object.keys(x)[0],{enumerable:false}),
         x=>Object.create(x)]) {
      let obj = sample();
      if (!path.length) obj = modify(obj);
      else {
        const parent = path.slice(0,-1).reduce((v,k)=>v[k],obj), key = path.at(-1);
        parent[key] = modify(parent[key]);
      }
      assert.ok(failures(original,obj).length);
    }
  }
  const rev = Proxy.revocable(sample(),handlers);
  rev.revoke();
  check(original,rev.proxy,all);
  assert.equal(hits,0);
});

if (process.argv.includes("--public")) test("compare every open prompt to Python findings",t=>{
  const path = new URL("../../../research/",import.meta.url);
  const raw = readFileSync(new URL("action-30/prompts.json",path));
  assert.equal(createHash("sha256").update(raw).digest("hex"),
    "dd2210fa1ed314ff3f1d70f2ffc60986d1197e3ab1242cc1977ed9dc3b6d5b94");
  // Isolate the two actual functions. No import of the experiment runner,
  // model dependencies, response logs or scoring files.
  const py = spawnSync("python3",["-I","-B","-X","utf8","-c",String.raw`
import ast,json,sys
from pathlib import Path
for path,name in [('action-33/adapter.py','check_prompt'),
                  ('action-36/confirmed/measure.py','findings')]:
    tree=ast.parse(Path(path).read_bytes())
    fn,=[f for f in tree.body if isinstance(f,ast.FunctionDef) and f.name==name]
    exec(compile(ast.Module(body=[fn],type_ignores=[]),path,'exec'))
data=json.load(sys.stdin)
originals=dict(data['drafts'])
print(json.dumps([findings(originals[k],q) for uid,k,q in data['decisions']]))
`],{cwd:path,input:raw,encoding:"utf8",timeout:15000});
  assert.equal(py.status,0,py.stderr || String(py.error));
  const reference = JSON.parse(py.stdout), data = JSON.parse(raw), drafts = new Map(data.drafts);
  assert.equal(drafts.size,750);
  assert.equal(data.decisions.length,1500);
  assert.equal(reference.length,1500);
  let empty = 0;
  const totals = Object.fromEntries(all.map(k=>[k,0]));
  for (const [i,[,key,q]] of data.decisions.entries()) {
    const source = drafts.get(key).split("\n").at(-1);
    const {request,host} = JSON.parse(q.split("\n").at(-1));
    const failed = failures(source,{request,host});
    assert.ok(Object.isFrozen(failed));
    const wire = "Failed checks: ["+failed.map(x=>JSON.stringify(x)).join(", ")+"]\nReturn the decision.";
    assert.equal(wire,reference[i],"open prompt "+i);
    if (!failed.length) empty++;
    for (const label of failed) totals[label]++;
  }
  t.diagnostic(JSON.stringify({compared:reference.length,empty,nonempty:reference.length-empty,totals}));
});
