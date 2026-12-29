import {readFileSync} from "node:fs";
import {gzipSync} from "node:zlib";
import {createHash} from "node:crypto";
import {performance} from "node:perf_hooks";
import {compactStructure,beforeword,fromString,structureOnly,restore} from "../dist/index.js";
const file=readFileSync(new URL("../dist/index.js",import.meta.url));
const sha=b=>createHash("sha256").update(b).digest("hex");
const report={runtime:process.version,os:process.platform,arch:process.arch,coreSHA256:sha(file),
  raw:file.length,gzip9:gzipSync(file,{level:9}).length,units:"ms",series:[]};
const rows=process.argv[2]?JSON.parse(readFileSync(process.argv[2])):null;
const text=rows?rows.filter((_,i)=>i<18 || (i>=496 && (i-496)%36===0)).map(x=>x.text).join(""):
  "I Я قبل é e\u0301 👩🏽‍💻 शि 水 beforeword\r\n";
const chars=[...text];
if(!chars.length)throw Error("empty benchmark");
const enc=new TextEncoder();
let sink=0;
for(const size of [256,10000]){
  const source=Array.from({length:size},(_,i)=>chars[i%chars.length]).join("");
  const input=enc.encode(source),map=beforeword(input);
  const runs={beforeword:()=>beforeword(input).cells.length,structureOnly:()=>structureOnly(input).cells.length,
    compactStructure:()=>compactStructure(input).widths.length,
    fromString:()=>fromString(source).cells.length,restoreChecked:()=>restore(map).length};
  const stats={scalars:size,bytes:input.length,inputSHA256:sha(input),timings:{}};
  for(const [name,f] of Object.entries(runs)){
    const samples=name==="restoreChecked" && size>256?60:200;
    const warmup=samples===60?8:30;
    const times=[];
    for(let j=-warmup;j<samples;j++){
      const start=performance.now();
      sink+=f();
      const dt=performance.now()-start;
      if(j>=0)times.push(dt);
    }
    times.sort((a,b)=>a-b);
    const at=q=>+times[Math.ceil(q*samples)-1].toFixed(5);
    stats.timings[name]={warmup,samples,p50:at(.50),p95:at(.95),p99:at(.99),max:at(1)};
  }
  report.series.push(stats);
}
if(!sink)throw Error("invalid run");
console.log(JSON.stringify(report,null,2));
