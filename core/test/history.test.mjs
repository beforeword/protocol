import {test} from "node:test";
import A from "node:assert/strict";
import {openText,commit,apply,revert,reset,undo,redo,project,originalBytes,serialize,deserialize,mapBoundary} from "../dist/index.js";
let seed=65073511;
function rand(n){seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return (seed>>>0)%n;}
const pick=a=>a[rand(a.length)];
const raw=["A","I","Я"," ","\r","\n","\0","\u00a0","e","\u0301","\uFEFF","🇹🇭","צ","ث","木","🍏","𐀀","🇯","\u2066","🏽","\u200d","[ ___ ]","👩‍💻"];
const val=e=>e.kind==="hide"?"":e.kind==="slot"?"[ ___ ]":e.value;
function expected(chars,plan){
  const out=chars.slice();
  for(const e of plan.slice().sort((x,y)=>y.from-x.from||y.to-x.to))
    out.splice(e.from,e.to-e.from,val(e));
  return out.join("");
}
test("10,000 seeded history actions against independent splice model",t=>{
  const counters={add:0,remove:0,rewrite:0,reset:0,undo:0,redo:0,checkpoints:0};
  for(let k=0;k<100;k++){
    const source=Array.from({length:18},()=>pick(raw)).join(""),chars=[...source];
    const snapshots=[[]];let cursor=0,s=openText(source);
    for(let step=0;step<100;step++){
      const op=rand(10),active=snapshots[cursor];
      const push=next=>{snapshots.splice(++cursor,Infinity,next);};
      if(op===0){s=undo(s);if(cursor)cursor--;counters.undo++;}
      else if(op===1){s=redo(s);if(cursor<snapshots.length-1)cursor++;counters.redo++;}
      else if(op===2 && active.length){s=reset(s);push([]);counters.reset++;}
      else if(op===3 && active.length){
        const x=pick(active);s=revert(s,x.from,x.to);push(active.filter(e=>e!==x));counters.remove++;
      }else{
        const insert=rand(3)===0,from=rand(chars.length+(insert?1:0)),to=from+(insert?0:1);
        const kind=insert?"insert":pick(["replace","slot","hide"]);
        const x={kind,from,to};
        if(insert||kind==="replace")x.value=pick(raw)+pick(raw);
        const old=active.find(e=>e.from===from && e.to===to);
        s=old?commit(s,{remove:[{from,to}],add:[x]}):apply(s,x);
        if(old)counters.rewrite++;else counters.add++;
        push(active.filter(e=>e!==old).concat(x));
      }
      A.equal(s.undoCount,cursor);
      A.equal(s.redoCount,snapshots.length-cursor-1);
      A.equal(project(s).text,expected(chars,snapshots[cursor]));
      if(step%10===9){
        const serialized=serialize(s);s=deserialize(serialized);
        A.equal(serialize(s),serialized);counters.checkpoints++;
        A.deepEqual(originalBytes(s),new TextEncoder().encode(source));
      }
    }
    while(s.undoCount)s=undo(s);
    A.equal(project(s).text,source);
  }
  t.diagnostic(JSON.stringify(counters));
});
test("no stack recursion after 4096 undo and redo transitions",()=>{
  let s=openText("x");
  for(let n=0;n<2048;n++){
    s=apply(s,{kind:"hide",from:0,to:1});
    s=revert(s,0,1);
  }
  const saved=serialize(s);
  s=deserialize(saved);
  for(let n=0;n<4096;n++)s=undo(s);
  A.equal(s.undoCount,0);A.equal(s.redoCount,4096);
  for(let n=0;n<4096;n++)s=redo(s);
  A.equal(serialize(s),saved);
});
test("all scalar values can be hidden, inserted, substituted and recovered",()=>{
  for(let base=0;base<0x110000;base+=2048){
    if(base===0xd800)continue;
    const input=String.fromCodePoint(...Array.from({length:2048},(_,i)=>base+i));
    const s=openText(input);
    const t=apply(s,{kind:"hide",from:0,to:2048},{kind:"insert",from:2048,to:2048,value:input});
    A.equal(project(t).text,input);
    A.equal(project(undo(t)).text,input);
    const u=apply(s,{kind:"replace",from:0,to:2048,value:input+input});
    const p=project(u);A.equal(p.text,input+input);
    A.equal(p.spans[0].view.utf16End,input.length*2);
    A.deepEqual(mapBoundary(p,"source",1),{min:0,max:4096,exact:false});
    A.deepEqual(originalBytes(deserialize(serialize(u))),new TextEncoder().encode(input));
  }
});
