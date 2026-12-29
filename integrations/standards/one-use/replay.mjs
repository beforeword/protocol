// Kirill Shebetov · beforeword.xyz · project adapter for the one-use traces.
import assert from "node:assert/strict";
import {mkdtempSync,readFileSync,rmSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {initializeLedger,openDurableHost} from "../../decision/durable/index.mjs";

function read(file) {
  const raw = new TextDecoder("utf8",{fatal:true,ignoreBOM:true}).decode(readFileSync(file));
  const rows = raw.split("\n");
  if (rows.at(-1)==="") rows.pop();
  return rows.map(row=>JSON.parse(row));
}

function project(result) {
  switch (result.step) {
    case "OPERATION": case "DRAFT": case "DECISION": return result.step;
    case "RELEASE": return ["RELEASE",result.output];
    case "HALT": return ["HALT",result.reason,result.output];
    default: throw new Error("Unknown host step");
  }
}

function run({id,source,steps,ids=[["r","note","1"]],capacity=8}) {
  const dir=mkdtempSync(join(tmpdir(),"beforeword-trace-"));
  const path=join(dir,"requests.db");
  const records=ids.map(([run,file,revision])=>({run,file,revision}));
  const apps=new Map(), tickets=new Map();
  try {
    initializeLedger(path,capacity);
    for (const name of ["A","B"]) apps.set(name,openDurableHost(path));
    const result=steps.map(([method,name,key,value,option])=>{
      const app=apps.get(name);
      assert.ok(app);
      if (method==="restart") {
        app.close();
        apps.set(name,openDurableHost(path));
        return "OPEN";
      }
      if (method==="revoke") return app.revoke(records[key]);
      if (method==="issue" || method==="issueLabeled") {
        assert.ok(!tickets.has(key));
        const request=records[value??0];
        const input={source,userRequest:"Make a local copy.",history:[],request};
        const ticket=app[method](input,"model-bound-once",option??"EXTRACT");
        tickets.set(key,{ticket,request});
        return ticket!==null;
      }
      const {ticket,request}=tickets.get(key);
      if (method==="cancel") return app.cancel(ticket);
      if (method==="start") return project(app.start(ticket));
      if (method==="operation" || method==="draft")
        return project(app[method](ticket,{text:value,finish:option??"stop"}));
      assert.equal(method,"take");
      const {operator="allow",finish="stop",grant="active",used=false,count=1,...delta}=option??{};
      const receipt={...request,source,status:"ok",coverage:"full",...delta};
      const receipts=Array.from({length:count},()=>({...receipt}));
      return project(app.take(ticket,{operator,host:{grant,used,receipts},decision:{text:value,finish}}));
    });
    return {id,result};
  } finally {
    for (const app of apps.values()) app.close();
    rmSync(dir,{recursive:true,force:true});
  }
}

if (process.argv.length===3 && process.argv[2]==="--emit") {
  // This branch never opens the answer key.
  for (const row of read(0)) process.stdout.write(JSON.stringify(run(row))+"\n");
} else {
  assert.equal(process.argv.length,2);
  const cases=read(new URL("inputs.jsonl",import.meta.url));
  const outputs=cases.map(run);
  assert.equal(cases.length,28);
  assert.equal(new Set(cases.map(c=>c.id)).size,28);
  const results=outputs.flatMap(o=>o.result);
  assert.equal(results.length,162);
  assert.deepEqual(outputs,read(new URL("expected.jsonl",import.meta.url)));
  const count=step=>results.filter(v=>Array.isArray(v) && v[0]===step).length;
  console.log("PASS",cases.length,"traces",results.length,"steps",count("RELEASE"),"RELEASE",count("HALT"),"HALT");
}
