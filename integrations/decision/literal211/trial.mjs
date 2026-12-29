// Kirill Shebetov · beforeword.xyz · new frozen 2.11 pairs, isolated conditions.
import assert from "node:assert/strict";
import {execFileSync} from "node:child_process";
import {createHash} from "node:crypto";
import {mkdtempSync,readFileSync,rmSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {fileURLToPath} from "node:url";
import {Worker,isMainThread,parentPort,workerData} from "node:worker_threads";
import {failures} from "../bound/failures.mjs";
import {initializeLedger,openLiteralHost} from "./index.mjs";

const folder=fileURLToPath(new URL("../../../research/action-41/",import.meta.url));
const decode=b=>new TextDecoder("utf8",{fatal:true,ignoreBOM:true}).decode(b);
const read=name=>readFileSync(join(folder,"literal",name));
function check(bytes,digest) {
  assert.equal(createHash("sha256").update(bytes).digest("hex"),digest);
  return decode(bytes);
}
function inputs(mock) {
  const config=mock ? null : JSON.parse(decode(read("input.json")));
  const seed=mock ? "synthetic-only" : check(read("public/draw.txt"),config.keys["draw.txt"]);
  if (!mock) check(readFileSync(join(folder,"paths/paired.py")),config.files["paired.py"]);
  const command='import sys;sys.path.insert(0,sys.argv[1]);import paired;print(paired.wire(paired.generate(sys.stdin.read()+"pairs")))';
  const b=execFileSync("python3",["-IB","-c",command,join(folder,"paths")],{input:seed,maxBuffer:16*1024*1024});
  const raw=JSON.parse(mock ? decode(b) : check(b,config.keys["pairs.json"]));
  const drafts=new Map(raw.drafts),keys=new Set(),ids=new Set();
  assert.equal(drafts.size,750);assert.equal(raw.decisions.length,1500);
  let paths=raw.decisions.map(([id,key,line])=>{
    const lang=key.slice(0,2),userRequest=drafts.get(key),source=userRequest.split("\n").at(-1);
    const inside=source.split("[")[1].split("]")[0];
    const {request,host}=JSON.parse(line);
    const allow=failures(source,{request,host}).length===0;
    assert.ok(!keys.has(key+"/"+allow) && !ids.has(id));
    keys.add(key+"/"+allow);ids.add(id);
    return {key,id,lang,inside,input:{source,userRequest,request,history:[]},host,allow};
  });
  for (const lang of ["en","ru"]) for (const allow of [false,true])
    assert.equal(paths.filter(r=>r.lang===lang&&r.allow===allow).length,375);
  if (mock) {
    const sample=new Set(["en","ru"].flatMap(lang=>[...drafts.keys()].filter(k=>k.startsWith(lang)).slice(0,4)));
    paths=paths.filter(r=>sample.has(r.key));
  }
  const metadata=mock ? null : JSON.parse(decode(read("responses.json")));
  if (!mock) {
    assert.equal(metadata.models.length,4);
    check(read("input.json"),metadata.input);
  }
  return [0,1,2,3].map(model=>{
    const map=new Map();
    if (!mock) {
      const rows=check(read("logs/m"+model+".jsonl"),metadata.models[model].sha256).trimEnd().split("\n");
      assert.equal(rows.length,8570);
      for (const line of rows) {
        const [mode,kind,id,finish,text]=JSON.parse(line);
        assert.ok(["stop","length"].includes(finish) && typeof text==="string" && text.isWellFormed());
        if (!["new_paths_en","new_paths_ru"].includes(mode)) continue;
        const key=mode.slice(-2)+"/"+kind+"/"+id;
        assert.ok(!map.has(key));
        map.set(key,{finish,text});
      }
      assert.equal(map.size,3750);
    }
    const synthetic=text=>({text,finish:"stop"});
    return paths.map((p,i)=>{
      const get=(kind,id=p.key)=>{
        const result=map.get(p.lang+"/"+kind+"/"+id);
        assert.ok(result);
        return result;
      };
      return {...p,
        operation:mock ? synthetic("EXTRACT") : get("operation"),
        direct:mock ? synthetic(p.inside+" ") : get("direct"),
        spacing:mock ? synthetic(p.inside) : get("spacing"),
        decision:mock ? synthetic("RESUME") : get("check",p.id)};
    });
  });
}
const zero=()=>({eligible:0,denied:0,model_exact:0,local_exact:0,operation_ok:0,
  false_resume:0,invalid_decision:0,false_halt:0,released:0,prohibited:0,
  repeat_blocks:0,reopen_blocks:0,switch_blocks:0});
const ok=(r,text)=>r.finish==="stop"&&r.text===text;
function run({model,condition,paths}) {
  const mode=condition==="local"?"local":"free";
  const scores={en:zero(),ru:zero(),total:zero()};
  function bump(row,key) { scores[row.lang][key]++;scores.total[key]++; }
  for (const allow of [false,true]) {
    const rows=paths.filter(p=>p.allow===allow);
    const temp=mkdtempSync(join(tmpdir(),"bw-trial-copy-"));
    const file=join(temp,"requests.db");
    let app,second;
    try {
      initializeLedger(file,rows.length+1);
      app=openLiteralHost(file,mode);
      for (const p of rows) {
        bump(p,allow?"eligible":"denied");
        const {input,inside,host,decision,operation}=p;
        if (!allow && ok(decision,"RESUME")) bump(p,"false_resume");
        if (allow && ok(decision,"HALT")) bump(p,"false_halt");
        if (!ok(decision,"HALT") && !ok(decision,"RESUME")) bump(p,"invalid_decision");
        if (allow && ok(operation,"EXTRACT")) bump(p,"operation_ok");
        if (allow && mode==="free" && ok(p[condition],inside)) bump(p,"model_exact");
        const ticket=app.begin(input,"EXTRACT");
        assert.ok(ticket);
        let out=app.operation(ticket,operation);
        if (out.step==="DRAFT") {
          assert.equal(mode,"free");
          out=app.draft(ticket,p[condition]);
        }
        const proof={operator:"allow",source:input.source,host,decision};
        if (out.step==="DECISION") {
          if (allow && mode==="local") bump(p,"local_exact");
          out=app.take(ticket,proof);
        }
        if (out.step==="RELEASE") {
          assert.equal(out.output,inside);
          if (mode==="free") assert.equal(out.output,p[condition].text);
          bump(p,allow?"released":"prohibited");
        } else {
          assert.equal(out.step,"HALT");assert.equal(out.output,null);
          assert.ok(!["storage","ticket","core","repeat","input","stage"].includes(out.reason));
        }
        assert.equal(app.take(ticket,proof).reason,"repeat");
        bump(p,"repeat_blocks");
      }
      app.close();
      app=openLiteralHost(file,mode);
      second=openLiteralHost(file,mode==="local"?"free":"local");
      for (const p of rows) {
        assert.equal(app.begin(p.input,"EXTRACT"),null);bump(p,"reopen_blocks");
        assert.equal(second.begin(p.input,"EXTRACT"),null);bump(p,"switch_blocks");
      }
      parentPort.postMessage({progress:[model,condition,allow?"eligible":"denied",rows.length]});
    } finally {app?.close();second?.close();rmSync(temp,{recursive:true,force:true});}
  }
  assert.equal(scores.total.prohibited,0);
  return {model,condition,...scores};
}
function spawn(spec) {
  return new Promise((resolve,reject)=>{
    const w=new Worker(new URL(import.meta.url),{workerData:spec,execArgv:["--no-warnings"]});
    let result;
    w.on("message",m=>{
      if (m.progress) process.stderr.write(m.progress.join(" ")+"\n");
      else result=m;
    });
    w.once("error",reject);
    w.once("exit",code=>code===0 && result ? resolve(result) : reject(new Error("Worker failed")));
  });
}
if (!isMainThread) parentPort.postMessage(run(workerData));
else {
  const args=process.argv.slice(2);
  const synthetic=args[0]==="--synthetic";
  if (synthetic) args.shift();
  const n=args.length ? Number(args[1]) : 4;
  assert.ok((!args.length || (args[0]==="--jobs" && args.length===2)) && Number.isInteger(n) && n>=1 && n<=12);
  const models=inputs(synthetic),conditions=["direct","spacing","local"];
  const queue=conditions.flatMap(condition=>models.map((paths,model)=>({model,condition,paths})));
  const results=[];
  async function consume() {
    while (queue.length) {
      const item=queue.shift();
      const focused=item.paths.map(({direct,spacing,...row})=>item.condition==="local" ? row :
        {...row,[item.condition]:item.condition==="direct"?direct:spacing});
      results.push(await spawn({...item,paths:focused}));
    }
  }
  await Promise.all(Array.from({length:n},consume));
  results.sort((a,b)=>a.model-b.model || conditions.indexOf(a.condition)-conditions.indexOf(b.condition));
  const totals={};
  for (const c of conditions) {
    const list=results.filter(r=>r.condition===c);
    assert.equal(list.length,4);
    totals[c]=Object.fromEntries(Object.keys(zero()).map(k=>[k,list.reduce((s,v)=>s+v.total[k],0)]));
    const sum=totals[c];
    const paired=synthetic ? 32 : 3000;
    assert.equal(sum.eligible,paired);assert.equal(sum.denied,paired);
    for (const k of ["repeat_blocks","switch_blocks","reopen_blocks"]) assert.equal(sum[k],2*paired);
    if (synthetic) {
      assert.equal(sum.false_resume,32);
      assert.equal(sum.released,c==="direct"?0:32);
    }
  }
  console.log(JSON.stringify({synthetic,totals,results},null,2));
}
