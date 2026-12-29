import assert from "node:assert/strict";
import {spawnSync} from "node:child_process";
import {fileURLToPath} from "node:url";
import {perform} from "./tools.mjs";
const source="\ufeffЯ🙂e\u0301\r\n  HALT beforeword";
const get=(s,q,o=0)=>perform("beforeword_quote",{source:s,quote:q,occurrence:o});
assert.deepEqual(get(source,"🙂").range,{from:2,to:3,byteStart:5,byteEnd:9,utf16Start:2,utf16End:4});
assert.equal(get("aaa","aa",1).range.from,1);
assert(!get("e\u0301","é").found);
assert(!get("HALT","halt").found);
assert.equal(get(source,"beforeword").quote,"beforeword");
for(const v of ["","\ud800","a".repeat(4097)])assert.throws(()=>get(source,v));
for(const v of [-1,null,0.5,4096])assert.throws(()=>get(source,"x",v));
const rec=perform("beforeword_record",{source});
assert.equal(rec.source,source);assert.equal(rec.bytes,Buffer.byteLength(source));
assert.equal(rec.scalars,[...source].length);assert.equal(rec.utf16,source.length);
const compare=(s,t)=>perform("beforeword_compare",{source:s,candidate:t});
assert(compare("","").equal);
assert.equal(compare("🙂A","🙂").firstDifference.candidate.codePoint,null);
assert.equal(compare("🙂","🙂a").firstDifference.candidate.byte,4);
const call=(id,method,params={})=>JSON.stringify({jsonrpc:"2.0",id,method,params});
const task=(id,name,args)=>call(id,"tools/call",{name,arguments:args});
const wire=[call(0,"tools/list"),call(1,"initialize",{protocolVersion:"2025-11-25"}),call(undefined,"notifications/initialized"),
 call(2,"tools/list"),task(3,"beforeword_quote",{source:"aaa",quote:"aa",occurrence:1}),
 task(4,"grant",{}),task(5,"beforeword_record",{source,grant:true}),task(6,"beforeword_compare",{source,candidate:source}),
 "invalid","x".repeat(140000),call(9,"ping")].join("\n")+"\n";
const run=spawnSync(process.execPath,[fileURLToPath(new URL("server.mjs",import.meta.url))],{input:wire,encoding:"utf8"});
assert.equal(run.status,0);assert.equal(run.stderr,"");
const r=run.stdout.trim().split("\n").map(x=>JSON.parse(x));
assert.equal(r.length,10);assert(r[0].error);assert.equal(r[1].result.protocolVersion,"2025-11-25");
assert.equal(r[2].result.tools.length,3);assert.equal(r[3].result.structuredContent.range.from,1);
assert.equal(r[4].error.code,-32602);assert(r[5].result.isError);assert(r[6].result.structuredContent.equal);
assert.equal(r[7].error.code,-32700);assert.equal(r[8].error.code,-32600);assert.deepEqual(r[9].result,{});
console.log("Local tools and stdio checks passed.");
