import {compactStructure,expandStructure,beforeword,structureOnly,restore,rangeOf,boundaryAt} from "../dist/index.js";
import A from "node:assert/strict";
import {readFileSync} from "node:fs";
import {createHash} from "node:crypto";
const report={runtime:process.version,coreSHA256:createHash("sha256").update(
  readFileSync(new URL("../dist/index.js",import.meta.url))).digest("hex"),checks:[]};
if(!global.gc)throw Error("Use node --expose-gc test/scale.mjs");
const fixture="A\r\nЯe\u0301👩🏽‍💻ש中0\u0000\uFEFF\u2067";
A.equal([...fixture].length,16);
function one(scalars,full){
  const text=fixture.repeat(scalars/16);
  const b=new TextEncoder().encode(text);
  global.gc();
  const base=process.memoryUsage().heapUsed;
  const obj=full===null?compactStructure(b):full?beforeword(b):structureOnly(b);
  global.gc();
  const heapDelta=process.memoryUsage().heapUsed-base;
  const m=full===null?expandStructure(obj):obj;
  A.equal(m.cells.length,scalars);
  A.equal(m.slots.length,scalars);
  for(const i of [0,1,scalars/2,scalars-1,scalars]){
    const p=rangeOf(m,i,i);
    A.equal(boundaryAt(m,"byte",p.byteEnd),i);
    A.equal(boundaryAt(m,"utf16",p.utf16End),i);
  }
  A.equal(rangeOf(m,0,scalars).byteEnd,b.length);
  if(full)A.deepEqual(b,restore(m));
  report.checks.push({scalars,bytes:b.length,mode:full===null?"compact":full?"record":"structure",heapDelta,jsonBytes:Buffer.byteLength(JSON.stringify(obj))});
}
for(const n of [4096,65536,262144])for(const full of [null,false,true])one(n,full);
console.log(JSON.stringify(report,null,2));
