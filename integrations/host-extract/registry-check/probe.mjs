// Runs only in the isolated consumer. The host never receives an answer key.
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {openText, apply, undo, redo, originalBytes, project} from "beforeword-transform";
import {beforeword, rangeOf, restore, boundaryAt} from "beforeword-transform/record";
import {createHost} from "beforeword-transform/host";

const text = "\uFEFFЯ🙂e\u0301 [beforeword]\r\n";
const bytes = Buffer.from(text), map = beforeword(bytes);
assert.equal(map.source, text);
assert.equal(map.authority, "NONE");
assert.deepEqual(rangeOf(map,2,3), {from:2,to:3,byteStart:5,byteEnd:9,utf16Start:2,utf16End:4});
assert.throws(()=>boundaryAt(map,"utf16",3), {code:"NOT_BOUNDARY"});
assert.ok(bytes.equals(restore(map)));
const edited = apply(openText(text), {kind:"replace",from:2,to:3,value:"HALT"});
assert.equal(project(edited).text, text.replace("🙂","HALT"));
assert.equal(project(undo(edited)).text, text);
assert.deepEqual(project(redo(undo(edited))),project(edited));
assert.ok(bytes.equals(originalBytes(edited)));

const result = JSON.parse(readFileSync(0,"utf8")).map(({source,request,host:evidence})=>{
  const h=createHost();
  const ticket=h.issue({source,request},"local-extract-once");
  assert.ok(ticket);
  const first=h.take(ticket,evidence);
  assert.deepEqual(h.take(ticket,evidence),{step:"HALT",output:null});
  return first;
});
process.stdout.write(JSON.stringify(result));
