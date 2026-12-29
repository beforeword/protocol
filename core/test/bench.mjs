import {performance} from "node:perf_hooks";
import {readFileSync} from "node:fs";
import {gzipSync} from "node:zlib";
import {createHash} from "node:crypto";
import A from "node:assert/strict";
import {openBytes,apply,undo,redo,reset,originalBytes,serialize,deserialize,project,commit} from "../dist/index.js";
const enc=new TextEncoder(),sha=b=>createHash("sha256").update(b).digest("hex");
const js=n=>readFileSync(new URL("../dist/"+n+".js",import.meta.url));
const size=b=>({bytes:b.length,gzip9:gzipSync(b,{level:9}).length,sha256:sha(b)});
const report={runtime:process.version,os:process.platform,arch:process.arch,units:"ms",
  record:size(js("record")),transform:size(js("index")),series:[]};
const cases=process.argv[2]?JSON.parse(readFileSync(process.argv[2])):null;
const chars=[...(cases?cases.filter((_,i)=>i<18||(i>=496&&(i-496)%36===0)).map(v=>v.text).join(""):
  "I Я · לפני قبل é 👩🏽‍💻 शि 水 beforeword\r\n")];
if(!chars.length)throw Error("empty fixture");
let sink;
for(const [n,k] of [[256,4],[10000,4],[10000,100],[100000,1000]]){
  const text=Array.from({length:n},(_,i)=>chars[i%chars.length]).join("");
  const raw=enc.encode(text);
  const start=openBytes(raw);
  const add=Array.from({length:k},(_,i)=>{
    const from=Math.floor(i*n/k);
    switch(i%4){
      case 0:return {from,to:from+1,kind:"slot"};
      case 1:return {from,to:from+1,kind:"hide"};
      case 2:return {from,to:from+1,kind:"replace",value:"🍏e\u0301"};
      default:return {from,to:from,kind:"insert",value:"Я"};
    }
  });
  const s=commit(start,{remove:[],add});
  const history=serialize(s);
  A.equal(project(undo(s)).text,text);
  A.deepEqual(originalBytes(deserialize(history)),raw);
  const t=undo(s);
  const run={n,k,bytes:raw.length,inputSHA256:sha(raw),historyBytes:Buffer.byteLength(history),timings:{}};
  const tasks={openBytes:()=>openBytes(raw),batch:()=>commit(start,{remove:[],add}),
    project:()=>project(s),undo:()=>undo(s),redo:()=>redo(t),reset:()=>reset(s),
    serialize:()=>serialize(s),deserialize:()=>deserialize(history),restoreChecked:()=>originalBytes(s)};
  for(const [name,fn] of Object.entries(tasks)){
    const slow=["openBytes","deserialize","restoreChecked"].includes(name);
    const reps=n>=100000?(slow?5:50):slow&&n>256?30:200;
    const warmup=Math.max(2,Math.floor(reps/8));
    const times=[];
    for(let j=-warmup;j<reps;j++){
      const t0=performance.now();
      sink=fn();
      const duration=performance.now()-t0;
      if(j>=0)times.push(duration);
    }
    times.sort((a,b)=>a-b);
    const q=x=>Number(times[Math.ceil(x*reps)-1].toFixed(6));
    run.timings[name]={warmup,reps,p50:q(.5),p95:q(.95),max:q(1)};
  }
  report.series.push(run);
}
if(!sink)throw Error("no measurements");
console.log(JSON.stringify(report,null,2));
