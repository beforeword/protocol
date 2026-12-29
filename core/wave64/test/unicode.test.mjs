import test from "node:test";
import A from "node:assert/strict";
import {compactStructure,expandStructure,beforeword, fromString, structureOnly, restore, RecordError, isStructureMap} from "../dist/index.js";
const enc = new TextEncoder();
const dec = new TextDecoder("utf-8",{fatal:true,ignoreBOM:true});

test("every 1,112,064 Unicode scalar values, in blocks",()=>{
  let total=0;
  for(let start=0;start<0x110000;start+=2048){
    if(start===0xd800) continue;
    const chars=Array.from({length:2048},(_,i)=>String.fromCodePoint(start+i));
    const source=chars.join(""), input=enc.encode(source);
    const m=beforeword(input), s=structureOnly(input);
    A.equal(dec.decode(input),source);
    A.equal(m.source,source);
    A.equal(m.cells.length,chars.length);
    A.equal(s.cells.length,chars.length);
    A.equal(m.slots.length,chars.length);
    A.equal(JSON.stringify(m),JSON.stringify(fromString(source)));
    A(isStructureMap(s));
    A.equal(JSON.stringify(expandStructure(compactStructure(input))),JSON.stringify(s));
    let byte=0,unit=0;
    for(let i=0;i<chars.length;i++){
      const c=m.cells[i], g=s.cells[i], ch=chars[i];
      A.equal(c.value,ch);
      A.equal(c.value.codePointAt(0),start+i);
      A.equal(c.byteStart,byte);A.equal(c.utf16Start,unit);
      A.equal(g.byteStart,byte);A.equal(g.utf16Start,unit);
      byte+=enc.encode(ch).length;
      unit+=ch.length;
      A.equal(c.byteEnd,byte);A.equal(c.utf16End,unit);
      A.equal(g.byteEnd,byte);A.equal(g.utf16End,unit);
      total++;
    }
    A.deepEqual(restore(m), input);
  }
  A.equal(total,1112064);
});

function differential(b){
  let native;
  try {native=dec.decode(b);}
  catch(e){A(e instanceof TypeError);}
  if(native===undefined){
    for(const f of [beforeword,structureOnly,compactStructure]){
      let caught;
      try {f(b);}catch(e){caught=e;}
      A(caught instanceof RecordError);
      A.equal(caught.code,"INVALID_UTF8");
    }
    return 0;
  }
  const m=beforeword(b);
  A.equal(m.source,native);
  A.deepEqual(restore(m),b);
  return 1;
}

test("all 65,792 sequences of exactly one or two bytes against native fatal UTF-8",()=>{
  let valid=0;
  for(let i=0;i<256;i++){
    valid+=differential(Uint8Array.of(i));
    for(let j=0;j<256;j++)valid+=differential(Uint8Array.of(i,j));
  }
  A.equal(valid,128+128*128+30*64);
});

test("seeded 16,384 longer byte samples with a mix of valid prefixes and mutations",t=>{
  let seed=642431;
  function next(){
    seed^=seed<<13; seed^=seed>>>17; seed^=seed<<5;
    return seed>>>0;
  }
  let valid=0;
  for(let i=0;i<16384;i++){
    const input=enc.encode("𝟙\u0000Я"+String.fromCodePoint(next()%0xd800,0x10000+(next()%0x100000))+"\r\n");
    if(i%4!==0)input[next()%input.length]=next()&255;
    valid+=differential(input.subarray(0,i%7===0?next()%input.length:input.length));
  }
  A(valid>4000 && valid<14000);
  t.diagnostic(JSON.stringify({valid,invalid:16384-valid}));
});
