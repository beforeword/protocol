// Kirill Shebetov · beforeword.xyz · literal comparison fixtures only.
import {test} from "node:test";
import assert from "node:assert/strict";
import {compareForms,fromHex,toHex} from "./forms.mjs";

test("empty, BOM, NUL, line endings, combining marks and supplementary scalars survive",()=>{
  const pairs=[
    ["",""],["\ufeff","efbbbf"],["\0","00"],["\ufeff\ufeff\0\r\n","efbbbfefbbbf000d0a"],
    ["Я","d0af"],["e\u0301","65cc81"],["é","c3a9"],["🪶","f09faab6"],["\ufffd","efbfbd"]
  ];
  for(const [text,hex] of pairs) {
    assert.equal(toHex(text),hex);
    assert.equal(fromHex(hex),text);
    assert.equal(fromHex(hex.toUpperCase()),text);
    const same=compareForms(text,fromHex(hex));
    assert.deepEqual(same,{equal:true,leftBytes:hex.length/2,rightBytes:hex.length/2,byte:null,scalar:null});
    assert.ok(Object.isFrozen(same));
  }
});

test("the supplied reply and its copy use the same operation as any strings",()=>{
  for(const text of ["Смысл","смысл","meaning","beforeword","Core","Я","RESUME","HALT",
    "Ответ\nЯ\0\t","Reply\r\n","{\u0022text\u0022:\u0022RESUME\u0022}"]) {
    const copy=fromHex(toHex(text));
    assert.ok(compareForms(text,copy).equal);
    assert.ok(!compareForms(text,copy+" ").equal);
  }
  assert.deepEqual(compareForms("Смысл","смысл"),{equal:false,leftBytes:10,rightBytes:10,
    byte:{index:0,left:208,right:209},scalar:{index:0,left:"U+0421",right:"U+0441"}});
});

test("first byte inside a multibyte scalar can differ after a shared leading byte",()=>{
  const d=compareForms("🪶Ы","🪶Ь");
  assert.deepEqual(d,{equal:false,leftBytes:6,rightBytes:6,
    byte:{index:5,left:171,right:172},scalar:{index:1,left:"U+042B",right:"U+042C"}});
  for(const x of [d,d.byte,d.scalar]) assert.ok(Object.isFrozen(x));
  assert.deepEqual(compareForms("A👩","A👨"),{equal:false,leftBytes:5,rightBytes:5,
    byte:{index:4,left:169,right:168},scalar:{index:1,left:"U+1F469",right:"U+1F468"}});
});

test("end of either input differs from byte zero",()=>{
  assert.deepEqual(compareForms("Я","Я\0"),{equal:false,leftBytes:2,rightBytes:3,
    byte:{index:2,left:null,right:0},scalar:{index:1,left:null,right:"U+0000"}});
  assert.deepEqual(compareForms("\0",""),{equal:false,leftBytes:1,rightBytes:0,
    byte:{index:0,left:0,right:null},scalar:{index:0,left:"U+0000",right:null}});
});

test("no normalization, case folding, line repair or grapheme folding",()=>{
  assert.deepEqual(compareForms("e\u0301","é"),{equal:false,leftBytes:3,rightBytes:2,
    byte:{index:0,left:101,right:195},scalar:{index:0,left:"U+0065",right:"U+00E9"}});
  assert.deepEqual(compareForms("e\u0301\r\n","e\u0301\n").scalar,
    {index:2,left:"U+000D",right:"U+000A"});
  for(const [a,b] of [["a","а"],[" ","\u00a0"],["","\ufeff"],["A","a"],
    ["x","x\u200b"],["ы","Ы"],["ё","е\u0308"],["☀","☀️"],["\r","\n"]])
    assert.equal(compareForms(a,b).equal,false);
});

test("malformed UTF-8, truncated or non-hex input and lone surrogates are refused",()=>{
  for(const hex of ["0","0g","0X41","64 ","64\n","64\t","ＦＦ","80","ff","c080","c2","e080af",
    "eda080","edbfbf","f0808080","f4908080","e282","f09fa6","efbbbf80"]) {
    assert.throws(()=>fromHex(hex),TypeError);
    assert.equal(fromHex("efbbbf41"),"\ufeffA");
  }
  for(const value of ["\udc00","\ud800","A\ud800Z","\udc00\ud800",42,null,undefined,false,
    new String("a"),Buffer.from("a"),{},["a"]]) {
    assert.throws(()=>toHex(value),TypeError);
    assert.throws(()=>fromHex(value),TypeError);
    assert.throws(()=>compareForms(value,""),TypeError);
    assert.throws(()=>compareForms("",value),TypeError);
  }
});

test("every Unicode scalar round-trips through complete UTF-8 hex in chunks",()=>{
  let count=0;
  const encoder=new TextEncoder();
  for(let block=0;block<0x110000;block+=2048) {
    if(block===0xd800) continue;
    const scalars=Array.from({length:2048},(_,i)=>block+i);
    const text=String.fromCodePoint(...scalars);
    const hex=toHex(text);
    assert.equal(hex,Buffer.from(encoder.encode(text)).toString("hex"));
    assert.equal(fromHex(hex),text);
    assert.equal(compareForms(text,fromHex(hex)).equal,true);
    count+=scalars.length;
  }
  assert.equal(count,0x110000-2048);
});

test("first mismatch matches independent raw-byte and scalar arrays in both orders",()=>{
  const items=["","\0","a","á","a\u0301","Ā","ő","\u200d","\ufeff","🪶","🪷","🐈","👩🏽‍🔬","\u{10ffff}"];
  const point=x=>x===undefined?null:"U+"+x.codePointAt(0).toString(16).padStart(4,"0").toUpperCase();
  const encoder=new TextEncoder();
  for(const prefix of ["","Я\0\r\n","\ufeff𐀀e\u0301👩🏽‍🔬"]) {
    for(const x of items) for(const y of items) {
      const a=prefix+x,b=prefix+y,d=compareForms(a,b);
      if(x===y) {assert.equal(d.equal,true);continue;}
      const rawA=encoder.encode(a),rawB=encoder.encode(b),sa=[...a],sb=[...b];
      const first=(left,right)=>Array.from({length:Math.max(left.length,right.length)},(_,i)=>i)
        .find(i=>left[i]!==right[i]);
      const i=first(rawA,rawB),j=first(sa,sb);
      assert.deepEqual(d,{equal:false,leftBytes:rawA.length,rightBytes:rawB.length,
        byte:{index:i,left:rawA[i]??null,right:rawB[i]??null},
        scalar:{index:j,left:point(sa[j]),right:point(sb[j])}});
    }
  }
});
