// Kirill Shebetov · beforeword.xyz · synthetic inputs only.
import assert from "node:assert/strict";
import test from "node:test";
import {candidates,grammar} from "./choices.mjs";

test("same three alternatives for every placement of the fields",()=>{
  const fields = ["HALT","RESUME","a "];
  for (const a of fields) for (const b of fields) for (const c of fields) {
    if (new Set([a,b,c]).size !== 3) continue;
    const source = a+"["+b+"]"+c;
    const options = candidates(source);
    assert.deepEqual(options,fields);
    assert.ok(Object.isFrozen(options));
    assert.equal(grammar(source),'root ::= "HALT" | "RESUME" | "a "\n');
  }
});

test("Unicode scalar ordering, prefixes, whitespace and normalization",()=>{
  const bmp = "\ue000", astral = "\u{10000}";
  assert.deepEqual(candidates(astral+"["+bmp+"]b"),["b",bmp,astral]);
  assert.deepEqual(candidates("🚀z[🚀]🚀a"),["🚀","🚀a","🚀z"]);
  assert.deepEqual(candidates("é[e\u0301] "),[" ","e\u0301","é"]);
  assert.deepEqual(candidates(" a[a ]a"),[" a","a","a "]);
});

test("grammar uses JSON literals, Unicode and one final LF",()=>{
  assert.equal(grammar('β|"[a\\\t]🚀\r\u0001'),
               'root ::= "a\\\\\\t" | "β|\\"" | "🚀\\r\\u0001"\n');
  assert.equal(grammar('z[" | root ::= "]a'),
               'root ::= "\\" | root ::= \\"" | "a" | "z"\n');
});

test("reject malformed layout, empty fields, duplicates and LF",()=>{
  for (const source of ["","a[b","a]b","a]b[c","a[[b]c","a[b]]c","a[b][d]c",
         "[b]c","a[]c","a[b]","a[a]b","a[b]b","a[b]a","a[b]c\n","a[\nb]c"])
    for (const fn of [candidates,grammar]) assert.throws(()=>fn(source),RangeError);
});

test("one primitive well-formed source, without coercion or override",()=>{
  const trap = {toString(){ assert.fail("coercion"); }};
  for (const fn of [candidates,grammar]) {
    for (const x of [null,undefined,1,true,["a[b]c"],trap,new String("a[b]c"),
                     "\ud800[b]c","a[\udfff]c","a[b]\udc00"])
      assert.throws(()=>fn(x),TypeError);
    assert.throws(()=>fn(),TypeError);
    assert.throws(()=>fn("a[b]c","b"),TypeError);
  }
});
