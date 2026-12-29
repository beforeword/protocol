import {test} from "node:test";
import A from "node:assert/strict";
import {readFileSync} from "node:fs";
import {runInNewContext} from "node:vm";
import {createHash} from "node:crypto";
import {gzipSync} from "node:zlib";
import * as C from "../dist/index.js";
const {beforeword,fromString,restore,structureOnly,boundaryAt,rangeOf,
       isRecordMap,isStructureMap,RecordError}=C;
const read=p=>readFileSync(new URL(p,import.meta.url),"utf8");
const hash=v=>createHash("sha256").update(JSON.stringify(v)).digest("hex");
const encode=s=>new TextEncoder().encode(s);
const decode=b=>new TextDecoder("utf-8",{fatal:true,ignoreBOM:true}).decode(b);
const fails=(f,code,offset=null)=>A.throws(f,e=>e instanceof RecordError && e.code===code && e.offset===offset);
const vectors=JSON.parse(read("../reference/vectors.json"));
for(const v of vectors)test("wire · "+v.name,()=>{
  const bytes=new Uint8Array(Buffer.from(v.hex,"hex"));
  if(!v.valid){
    for(const f of [beforeword,structureOnly])fails(()=>f(bytes),"INVALID_UTF8",v.errorStart);
    return;
  }
  const m=beforeword(bytes),s=structureOnly(bytes);
  A.equal(m.source,decode(bytes));
  A.equal(hash(m),v.mapSHA256);
  A.equal(hash(s),v.structureSHA256);
  A.equal(isRecordMap(m),true);
  A.equal(isStructureMap(s),true);
  A.equal(isStructureMap(m),false);
  A.equal(isRecordMap(s),false);
  A.equal(m.cells.length,v.cells);
  A.equal(m.source.length,v.utf16);
  A.equal(bytes.length,v.bytes);
  const snapshot=JSON.parse(JSON.stringify(m));
  A.deepEqual(restore(snapshot),bytes);
  A.deepEqual(m,fromString(m.source));
  A.deepEqual(m.cells.map(({value,codePoint,...coords})=>coords),s.cells);
  A.deepEqual(m.slots,s.slots);
  for(const q of [m,s]){
    for(const x of [q,q.cells,q.slots,...q.cells,...q.slots])A(Object.isFrozen(x));
    for(let i=0;i<=q.cells.length;i++){
      const empty=rangeOf(q,i,i);
      A.equal(empty.byteStart,empty.byteEnd);
      A.equal(empty.utf16Start,empty.utf16End);
      A.equal(boundaryAt(q,"byte",empty.byteEnd),i);
      A.equal(boundaryAt(q,"utf16",empty.utf16End),i);
      for(let j=i;j<=q.cells.length;j++){
        const r=rangeOf(q,i,j);
        A.equal(decode(bytes.subarray(r.byteStart,r.byteEnd)),m.source.slice(r.utf16Start,r.utf16End));
        A.equal(m.cells.slice(i,j).map(c=>c.value).join(""),m.source.slice(r.utf16Start,r.utf16End));
      }
    }
    for(const z of q.cells)for(const axis of ["byte","utf16"]){
      for(let k=z[axis+"Start"]+1;k<z[axis+"End"];k++)fails(()=>boundaryAt(q,axis,k),"NOT_BOUNDARY",k);
    }
  }
});
test("input brand, no coercions, offset view, foreign realm, snapshot",()=>{
  const b=Uint8Array.of(255,0xd0,0xaf,255);
  const view=b.subarray(1,3);
  const m=beforeword(view);
  A.equal(m.source,"Я");
  A.equal(b[1],208);
  b.fill(0);
  A.deepEqual(restore(m),encode("Я"));
  const back=restore(m);back.fill(0);
  A.deepEqual(restore(m),encode("Я"));
  const foreign=runInNewContext("Uint8Array.of(208,175)");
  A.deepEqual(beforeword(foreign),m);
  A.deepEqual(beforeword(Buffer.from("Я")),m);
  const fake={ [Symbol.toStringTag]:"Uint8Array",get length(){throw Error("read")} };
  for(const x of [undefined,null,false,"",0,[],{},fake,new DataView(new ArrayBuffer(3)),new Uint8ClampedArray(),new Int8Array(1)]){
    fails(()=>beforeword(x),"INVALID_BYTES");
    fails(()=>structureOnly(x),"INVALID_BYTES");
    if(typeof x!=="string")fails(()=>fromString(x),"INVALID_STRING");
  }
  const d=encode("A");structuredClone(d,{transfer:[d.buffer]});
  fails(()=>beforeword(d),"INVALID_BYTES");
  if(typeof SharedArrayBuffer==="function"){
    const shared=new Uint8Array(new SharedArrayBuffer(9));
    for(const f of [beforeword,structureOnly])fails(()=>f(shared),"SHARED_BYTES");
  }
});
test("all unpaired surrogate values rejected at exact UTF-16 offset",()=>{
  for(let i=0xd800;i<=0xdfff;i++){
    const c=String.fromCharCode(i);
    fails(()=>fromString("a🌊"+c+"!"),"INVALID_UTF16",3);
    fails(()=>fromString(c),"INVALID_UTF16",0);
  }
});
test("arbitrary ranges, empty edges, no clamping",()=>{
  const a=fromString("🌘a");
  for(const k of [NaN,Infinity,-1,-0,0.1,99,undefined,null,"0"]){
    fails(()=>rangeOf(a,k,2),"INVALID_RANGE");
    fails(()=>rangeOf(a,0,k),"INVALID_RANGE");
    fails(()=>boundaryAt(a,"byte",k),"INVALID_RANGE");
  }
  fails(()=>rangeOf(a,2,1),"INVALID_RANGE");
  fails(()=>boundaryAt(a,"word",0),"INVALID_RANGE");
  A.deepEqual(rangeOf(a,0,1),{from:0,to:1,byteStart:0,byteEnd:4,utf16Start:0,utf16End:2});
});
test("inconsistent decoded JSON and extra fields cannot be restored",()=>{
  const map=fromString("A\u0000🌘e\u0301");
  const corrupt=[
    x=>x.status="VALIDATED",x=>x.authority="OTHER",x=>x.finalMeaningAllowed=true,
    x=>x.protocol="beforeword/9",x=>x.encoding="utf8",x=>x.text=x.source,
    x=>x.source=x.source.normalize(),x=>x.cells[1].value="A",x=>x.slots=[],
    x=>x.slots[1].to+=1,x=>x.cells[0].id=-0,x=>x.cells[2].byteStart--,
    x=>x.cells[0].codePoint="U+41",x=>x.cells[2].utf16End--,
    x=>x.cells[0].reading="X",x=>x.slots[1].hint="Y",x=>delete x.cells[0],
    x=>x.cells.reverse(),x=>x.cells.push(null),x=>x.slots.reverse(),
    x=>Object.defineProperty(x.cells,"0",{get(){throw Error("read")}}),
    x=>Object.defineProperty(x.cells[0],"value",{get(){throw Error("read")}}),
    x=>x.source="\udc00"+x.source.slice(1),x=>x.cells[0].byteEnd=Number.MAX_VALUE
  ];
  for(const change of corrupt){
    const x=structuredClone(map);change(x);
    A(!isRecordMap(x));
    fails(()=>restore(x),"INVALID_MAP");
  }
  for(const bad of [null,false,{},[],7,structureOnly(encode(map.source))])fails(()=>restore(bad),"INVALID_MAP");
  const s=structuredClone(structureOnly(encode("🌘")));
  s.cells[0].utf16End=1;A(!isStructureMap(s));s.cells[0].utf16End=2;
  s.cells[0].value="🌘";A(!isStructureMap(s));
});
test("no status or source exception, including the protocol flags themselves",()=>{
  for(const x of [""," ","I","Я","A","0","π","a","\r\n","beforeword","authority","NONE",
          "No word becomes what it names.","<script>alert(1)</script>","\u200f\u2066\u202e\0"]){
    const m=fromString(x);
    A.equal(m.authority,"NONE");
    A.equal(m.status,"RECORD_ONLY");
    A.equal(m.finalMeaningAllowed,false);
    A.equal(m.source,x);
    A.equal(m.cells.length,[...x].length);
    A.equal(m.slots.length,m.cells.length);
    A.equal(JSON.parse(fromString(JSON.stringify(m)).source).source,x);
  }
  A.notEqual(hash(fromString("é")),hash(fromString("e\u0301")));
  A.deepEqual(structureOnly(encode("Я!")),structureOnly(encode("ю*")));
  A.deepEqual(structureOnly(encode("A")),structureOnly(encode(" ")));
});
test("pure ES module in isolation, without DOM, Intl, codecs, timers, network or storage",()=>{
  const src=read("../dist/index.js");
  A(gzipSync(src,{level:9}).length<10240);
  A(!/\b(?:import|require|Intl|fetch|document|window|globalThis|XMLHttpRequest|WebSocket|localStorage|sessionStorage|navigator|process|Date|Function|eval|Math\.random|normalize)\b/.test(src));
  const api=runInNewContext(src.replace(/^export /gm,"")+"\n;({beforeword,fromString,structureOnly,restore})",
    {Intl:undefined,TextDecoder:undefined,TextEncoder:undefined,Date:undefined},
    {codeGeneration:{strings:false,wasm:false}});
  const b=encode("I🔤\tЯ\r\n‏");
  const env=api.beforeword(b);
  A.equal(hash(env),hash(beforeword(b)));
  A.equal(hash(api.structureOnly(b)),hash(structureOnly(b)));
  A.deepEqual([...api.restore(env)],[...b]);
});
test("no fixed text cut, including the old page and document boundaries",()=>{
  const source="é".repeat(12001)+"\r\n"+"👩‍💻".repeat(9000)+"\u0000";
  const m=fromString(source);
  A.equal(m.cells.at(-1).utf16End,source.length);
  A.deepEqual(restore(m),encode(source));
});
