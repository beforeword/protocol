import test from "node:test";
import A from "node:assert/strict";
import {readFileSync} from "node:fs";
import {runInNewContext} from "node:vm";
import {openText,openBytes,apply,revert,commit,reset,undo,redo,project,originalBytes,
  mapBoundary,serialize,deserialize,PLACEHOLDER} from "../dist/index.js";
import {steps,hash} from "./verify.mjs";
const text=s=>project(s).text;
const bytes=s=>new TextEncoder().encode(s);
const hide=(from,to)=>({kind:"hide",from,to});
const slot=(from,to)=>({kind:"slot",from,to});
const sub=(from,to,value)=>({kind:"replace",from,to,value});
const ins=(from,value)=>({kind:"insert",from,to:from,value});
const fail=(code,f)=>A.throws(f,{code});
const all=s=>[s,project(s),...s.edits,s.edits,s.record,...project(s).spans];
test("empty input, undo at start, redo at end, no hidden state",()=>{
  const s=openBytes(new Uint8Array());
  A.equal(s,reset(s));A.equal(undo(s),s);A.equal(redo(s),s);
  A.deepEqual(project(s).spans,[]);
  A.deepEqual(mapBoundary(project(s),"view",0),{min:0,max:0,exact:true});
  A.equal(text(apply(s,ins(0,"👩🏽‍💻"))),"👩🏽‍💻");
  A.equal(text(s),"");
  A.deepEqual(originalBytes(s),new Uint8Array());
});
test("all operations use original coordinates and keep separate provenance",()=>{
  const s=openText("aЯ🌘e\u0301b");
  const u=apply(s,ins(6,"?"),hide(0,1),slot(1,2),sub(2,3,"[ ___ ]"),ins(1,"\0"),ins(0,"!"));
  A.equal(text(u),"!\0[ ___ ][ ___ ]e\u0301b?");
  A.deepEqual(project(u).spans.map(x=>x.kind),["insert","hide","insert","slot","replace","keep","insert"]);
  A.equal(text(revert(u,1,2)),"!\0Я[ ___ ]e\u0301b?");
  A.equal(text(revert(u,1,1)),"![ ___ ][ ___ ]e\u0301b?");
  A.equal(serialize(u),serialize(apply(s,...u.edits.toReversed())));
  A.equal(serialize(u),serialize(deserialize(serialize(u))));
  A.equal(text(undo(u)),text(s));A.equal(text(redo(undo(u))),text(u));
  A(all(u).every(Object.isFrozen));
  A(Object.isFrozen(u.past.change.added));
  A.throws(()=>u.edits[0].from=9,TypeError);
  A.deepEqual(originalBytes(u),bytes("aЯ🌘e\u0301b"));
});
test("empty view, collapse, ambiguous reverse and insertion boundaries",()=>{
  const p=project(apply(openText("abcd🌊"),hide(0,1),hide(1,3),hide(3,5)));
  A.deepEqual(mapBoundary(p,"view",0),{min:0,max:5,exact:false});
  for(let i=0;i<=5;i++)A.deepEqual(mapBoundary(p,"source",i),{min:0,max:0,exact:true});
  const q=project(apply(openText("abcd"),ins(0,"🔥?"),sub(1,3,"zzz"),ins(4,"Ω")));
  A.deepEqual(mapBoundary(q,"source",0),{min:0,max:2,exact:false});
  A.deepEqual(mapBoundary(q,"source",2),{min:3,max:6,exact:false});
  A.deepEqual(mapBoundary(q,"view",5),{min:1,max:3,exact:false});
  A.deepEqual(mapBoundary(q,"view",0),{min:0,max:0,exact:true});
  A.deepEqual(mapBoundary(q,"source",4),{min:7,max:8,exact:false});
  fail("INVALID_RANGE",()=>mapBoundary(q,"scalar",0));
  fail("INVALID_RANGE",()=>mapBoundary(p,"view",1));
});
test("one atomic transaction can revise or merge several ranges",()=>{
  const a=apply(openText("012345"),hide(1,2),slot(2,4),ins(5,"!"));
  const b=commit(a,{remove:[{from:2,to:4},{from:1,to:2}],add:[sub(1,4,"X")]});
  A.equal(text(b),"0X4!5");A.equal(text(undo(b)),text(a));
  A.equal(text(redo(undo(b))),text(b));A.equal(text(reset(b)),"012345");
  const c=apply(undo(b),hide(4,5));A.equal(redo(c),c);
  A.equal(c.redoCount,0);A.equal(text(b),"0X4!5");
  A.equal(serialize(redo(deserialize(serialize(undo(b))))),serialize(b));
});
test("intersections, duplicate insertions and missing edits leave history untouched",()=>{
  const s=apply(openText("abcdef"),slot(1,4),ins(4,"X"));
  const snapshot=serialize(s);
  for(const e of [ins(2,"X"),ins(4,"X"),hide(1,4),hide(2,3),slot(3,6),sub(0,3,"a")]){
    fail("OVERLAP",()=>apply(s,e));A.equal(serialize(s),snapshot);
  }
  fail("MISSING_EDIT",()=>revert(s,1,2));
  fail("MISSING_EDIT",()=>commit(s,{remove:[{from:1,to:4},{from:1,to:4}],add:[]}));
  fail("OVERLAP",()=>commit(s,{remove:[{from:1,to:4}],add:[hide(0,6)]}));
  A.equal(snapshot,serialize(s));
});
test("strict malformed edits and UTF-8 or UTF-16",()=>{
  const s=openText("ok");
  for(const e of [sub(0,0,"a"),sub(0,1,""),slot(1,1),ins(0,""),hide(0,0),null,7,{},
             {...hide(0,1),value:"x"},{...ins(0,"x"),to:1},{...slot(0,1),kind:"meaning"}])
    fail("INVALID_EDIT",()=>apply(s,e));
  for(const k of [1.3,-0,-1,NaN,Infinity,3,null,1n,"0"])fail("INVALID_RANGE",()=>apply(s,hide(k,1)));
  for(const t of ["\ud800","\udfff"]){
    fail("INVALID_UTF16",()=>openText("x"+t));
    fail("INVALID_UTF16",()=>apply(s,ins(1,"👩"+t)));
  }
  for(const b of [[0xff],[0xe0,0x80,0x80],[0x41,0xf4,0x90,0x80,0x80]])fail("INVALID_UTF8",()=>openBytes(Uint8Array.from(b)));
  const act=hide(0,1);Object.defineProperty(act,"kind",{get(){throw Error("unexpected getter");}});
  fail("INVALID_EDIT",()=>apply(s,act));
});
test("bytes and caller arrays are snapshotted, no exceptions for beforeword or slot literals",()=>{
  const input=bytes("\ufeffbeforeword\r\n[ ___ ]\u0000\u2066"),s=openBytes(input);
  const copy=input.slice();input.fill(0);
  const e=sub(1,11,"beforeword"),a=[e],next=commit(s,{remove:[],add:a});
  e.value="edited";a.pop();A.equal(text(next),text(s));
  const restored=originalBytes(next);restored.fill(1);A.deepEqual(originalBytes(next),copy);
  A.deepEqual(originalBytes(deserialize(serialize(next))),copy);
  A.equal(project(next).spans[1].kind,"replace");
  A.equal(PLACEHOLDER,"[ ___ ]");
});
test("forged histories, including a malformed redo branch, are rejected",()=>{
  const s=undo(apply(openText("abc"),slot(0,2)));
  for(const mutate of [
    x=>x.source="",x=>x.source="\udc00",x=>x.steps.push({}),x=>x.cursor=2,x=>x.cursor=0.2,x=>x.cursor="0",
    x=>x.status="ok",x=>x.authority="reader",x=>x.encoding="ANSI",x=>x.finalMeaningAllowed=true,x=>x.protocol="old",
    x=>x.label="yes",x=>x.steps[0].add.push(hide(0,2)),x=>x.steps[0].add[0].value="x",
    x=>x.steps[0].add=[ins(1,"\udfff")],x=>x.steps[0].remove=[{from:0,to:2}]
  ]){
    const x=JSON.parse(serialize(s));mutate(x);fail("INVALID_SESSION",()=>deserialize(JSON.stringify(x)));
  }
  for(const x of ["","null","[]","{",{},12,"false"])fail("INVALID_SESSION",()=>deserialize(x));
});
test("ambient prototype value, no Intl, storage, DOM, codecs, network or clock",()=>{
  const read=n=>readFileSync(new URL("../dist/"+n+".js",import.meta.url),"utf8");
  const s=read("index").replace(/^(?:export \*|import ).*$/gm,"").replace(/^export /gm,"");
  const r=read("record").replace(/^export /gm,"");
  A(!/\b(?:localStorage|fetch|sessionStorage|Intl|globalThis|Date|document|window|XMLHttpRequest|WebSocket|eval|Math\.random|normalize)\b/.test(r+s));
  const src=r+"\n{"+s+'\nObject.prototype.value="test";project(apply(openText("abc"),{kind:"hide",from:0,to:1},{kind:"slot",from:1,to:2})).text}';
  const t=runInNewContext(src,{Intl:undefined,TextDecoder:undefined,TextEncoder:undefined,Date:undefined},{codeGeneration:{strings:false,wasm:false}});
  A.equal(t,"[ ___ ]c");
});
test("independent fixed timeline with surrogate pair and combining mark",async()=>{
  const payload=steps(openText("А🍏e\u0301")).map(s=>{const {text,spans}=project(s);return {text,spans};});
  A.equal(await hash(JSON.stringify(payload)),"0b05bd7f178182f91ac15d88739676adcee47ca4a1b8971300fdb1e9ed84a85f");
});
test("array subclass with an unrelated iterator cannot lose a transaction",()=>{
  class Masked extends Array { *[Symbol.iterator]() {} }
  const s=commit(openText("AB"),{add:new Masked(hide(0,1)),remove:[]});
  A.equal(text(deserialize(serialize(s))),"B");
  const t=commit(s,{add:[],remove:new Masked({from:0,to:1})});
  A.equal(text(t),"AB");
});
