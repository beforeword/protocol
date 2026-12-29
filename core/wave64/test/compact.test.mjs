import {test} from "node:test";
import A from "node:assert/strict";
import {readFileSync} from "node:fs";
import {compactStructure,expandStructure,isCompactMap,structureOnly,isStructureMap,
        isRecordMap,restore,RecordError} from "../dist/index.js";
const enc=new TextEncoder(),make=t=>compactStructure(enc.encode(t));
test("compact projection at every scratch-buffer boundary",()=>{
  for(const k of [0,1,4095,4096,4097,8191,8192,8193]){
    for(const chars of [" ","α","水","🌾","0𐌼\x00\u200dЯ"]){
      const text=[...chars.repeat(k)].slice(0,k).join("");
      const x=make(text);
      A(isCompactMap(x) && !isStructureMap(x) && !isRecordMap(x));
      A(Object.isFrozen(x));
      A.equal(x.widths,[...text].map(ch=>enc.encode(ch).length).join(""));
      A.deepEqual(expandStructure(JSON.parse(JSON.stringify(x))),structureOnly(enc.encode(text)));
    }
  }
  A.equal(make("Я 🍀\r\n").widths,"21411");
  A.deepEqual(make("NAME"),make("0 a?"));
  A.throws(()=>restore(make("")),{code:"INVALID_MAP"});
});
test("compact strict shape, invalid widths, damaged inputs and views",()=>{
  const x=make("И");
  for(const bad of [null,[],false,{...x,source:""},{...x,protocol:"old"},{...x,status:0},{...x,authority:"x"},
        ...["\n","12\n"," 1","15","0","٠","-1","Ⅲ",1,false,{},null,[]].map(widths=>({...x,widths}))]){
    A(!isCompactMap(bad));
    A.throws(()=>expandStructure(bad),{code:"INVALID_MAP"});
  }
  const vectors=JSON.parse(readFileSync(new URL("../reference/vectors.json",import.meta.url)));
  for(const v of vectors){
    const raw=Buffer.from(v.hex,"hex");
    if(v.valid)A.deepEqual(expandStructure(compactStructure(raw)),structureOnly(raw));
    else A.throws(()=>compactStructure(raw),e=>e instanceof RecordError && e.code==="INVALID_UTF8" && e.offset===v.errorStart);
  }
  const b=Uint8Array.of(255,65,0xc3,0xa9,255).subarray(1,4);
  A.equal(compactStructure(b).widths,"12");
  A.throws(()=>compactStructure(new Uint16Array()),{code:"INVALID_BYTES"});
  if(typeof SharedArrayBuffer==="function")A.throws(()=>compactStructure(new Uint8Array(new SharedArrayBuffer(4))),{code:"SHARED_BYTES"});
});
