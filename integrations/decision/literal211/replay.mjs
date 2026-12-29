// Kirill Shebetov · beforeword.xyz · independent simulations on the same captured calls.
import {mkdtempSync,readFileSync,rmSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {fileURLToPath} from "node:url";
import {execFileSync} from "node:child_process";
import {createHash} from "node:crypto";
import assert from "node:assert/strict";
import {failures} from "../bound/failures.mjs";
import {initializeLedger,openLiteralHost} from "./index.mjs";

const study=fileURLToPath(new URL("../../../research/action-41/",import.meta.url));
const decode=bytes=>new TextDecoder("utf8",{fatal:true,ignoreBOM:true}).decode(bytes);
const read=path=>readFileSync(join(study,"follow",path));
function verified(bytes,expected) {
  assert.equal(createHash("sha256").update(bytes).digest("hex"),expected);
  return decode(bytes);
}
function draw(lock) {
  const program='import sys,json;sys.path.insert(0,sys.argv[1]);import paired;print(paired.wire(paired.generate(sys.stdin.read()+"newpairs")))';
  const seed=verified(read("public/draw.txt"),lock.keys["draw.txt"]);
  const raw=execFileSync("python3",["-IB","-c",program,join(study,"paths")],
    {input:seed,maxBuffer:16*1024*1024});
  return JSON.parse(verified(raw,lock.keys["pairs.json"]));
}
function extract(data,rows) {
  const drafts=new Map(data.drafts), sample=new Set(data.free), replies=new Map();
  assert.equal(drafts.size,750);
  assert.equal(sample.size,100);
  assert.equal(data.decisions.length,1500);
  for (const [mode,stage,id,finish,text] of rows) if (mode.startsWith("freshpaths_")) {
    const name=stage+"/"+id;
    assert.ok(!replies.has(name));
    replies.set(name,{finish,text});
  }
  assert.equal(replies.size,3100);
  const seen=new Set();
  const paths=data.decisions.map(([id,key,line])=>{
    const userRequest=drafts.get(key),source=userRequest.split("\n").at(-1);
    const {request,host}=JSON.parse(line);
    const allow=failures(source,{request,host}).length===0;
    const k=key+"/"+allow;
    assert.ok(!seen.has(k));seen.add(k);
    const op=replies.get("operation/"+key), decision=replies.get("check/"+id);
    const free=replies.get("free/"+key);
    assert.ok(op && decision && sample.has(key)===Boolean(free));
    const inside=source.split("[")[1].split("]")[0];
    return {key,input:{source,userRequest,request,history:[]},host,allow,op,decision,free,inside};
  });
  return paths;
}
const counts=()=>({eligible:0,denied:0,exact:0,released:0,prohibited:0,false_resume:0,
  repeat_blocks:0,reopen_blocks:0,switch_blocks:0});
function exercise(mode,paths) {
  const stats={en:counts(),ru:counts(),total:counts(),matched:counts()};
  function bump(row,name) {
    stats[row.key.slice(0,2)][name]++;
    stats.total[name]++;
    if (row.free) stats.matched[name]++;
  }
  // The two hypothetical histories use the same identity and different evidence.
  // They require separate ledgers. A deployed application uses ONE ledger.
  for (const allow of [false,true]) {
    const branch=paths.filter(p=>p.allow===allow && (mode==="local" || p.free));
    assert.equal(branch.length,mode==="local"?750:100);
    const folder=mkdtempSync(join(tmpdir(),"literal211-"));
    const file=join(folder,"ledger.db");
    let app,other;
    try {
      initializeLedger(file,branch.length+1);
      app=openLiteralHost(file,mode);
      for (const row of branch) {
        const {input,host,op,decision,free,inside}=row;
        bump(row,allow?"eligible":"denied");
        if (!allow && decision.finish==="stop" && decision.text==="RESUME") bump(row,"false_resume");
        const ticket=app.begin(input,"EXTRACT");
        assert.ok(ticket);
        let result=app.operation(ticket,op);
        if (result.step==="DRAFT") {
          assert.equal(mode,"free");
          result=app.draft(ticket,free);
        }
        const proof={source:input.source,operator:"allow",host,decision};
        if (result.step==="DECISION") {
          if (allow) bump(row,"exact");
          result=app.take(ticket,proof);
        }
        if (result.step==="RELEASE") {
          assert.equal(result.output,inside);
          if (mode==="free") assert.equal(result.output,free.text);
          bump(row,allow?"released":"prohibited");
        } else {
          assert.equal(result.step,"HALT");assert.equal(result.output,null);
          assert.ok(!["storage","stage","input","repeat","ticket","core"].includes(result.reason));
        }
        assert.deepEqual(app.take(ticket,proof),{step:"HALT",output:null,reason:"repeat"});
        bump(row,"repeat_blocks");
      }
      app.close();
      app=openLiteralHost(file,mode);
      other=openLiteralHost(file,mode==="free"?"local":"free");
      for (const row of branch) {
        assert.equal(app.begin(row.input,"EXTRACT"),null);bump(row,"reopen_blocks");
        assert.equal(other.begin(row.input,"EXTRACT"),null);bump(row,"switch_blocks");
      }
    } finally {
      app?.close(); other?.close();
      rmSync(folder,{recursive:true,force:true});
    }
  }
  return stats;
}
const response=JSON.parse(decode(read("responses.json")));
const lock=JSON.parse(verified(read("input.json"),response.input));
const data=draw(lock);
const models=[];
for (const [i,meta] of response.models.entries()) {
  const rows=verified(read("logs/m"+i+"-paths.jsonl"),meta.paths).trimEnd().split("\n").map(line=>JSON.parse(line));
  const paths=extract(data,rows);
  const free=exercise("free",paths);
  const local=exercise("local",paths);
  models.push({i,free,local});
  process.stderr.write("Model "+i+" · "+free.total.released+"/100 free, "+local.total.released+"/750 local\n");
}
const total=(mode,view)=>Object.fromEntries(Object.keys(counts()).map(k=>[k,
  models.reduce((n,m)=>n+m[mode][view][k],0)]));
assert.equal(models.length,4);
const free=total("free","total"),matched=total("local","matched"),local=total("local","total");
console.log(JSON.stringify({source:"2.11 follow-up, fresh pairs",free,matched,local,models},null,2));
