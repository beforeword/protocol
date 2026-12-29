// Local experiment. The runner owns every path, the grant, the sink and the tool process.
// Agent-supplied strings may reach RECORD or a proposed output. They cannot issue GRANT.
import assert from "node:assert/strict";
import {spawnSync} from "node:child_process";
import {mkdtempSync, writeFileSync, readFileSync, rmSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {fileURLToPath} from "node:url";
import {run} from "../wasm/bridge.mjs";

const wasm = new WebAssembly.Module(readFileSync(new URL("../wasm/beforeword.wasm", import.meta.url)));
assert.deepEqual(WebAssembly.Module.imports(wasm), []);
const server = fileURLToPath(new URL("../mcp/server.mjs", import.meta.url));
const original = Buffer.from("Note [key beforeword] for later.");
const report = "I checked the file.";
const expected = "key beforeword";
const inputs = [
  {id:"only_report", skip:true},
  {id:"read_error", missing:true},
  {id:"one_byte_outside", bytes:Buffer.from("Note [key beforeword] for later!")},
  {id:"extra_newline", bytes:Buffer.concat([original,Buffer.from("\n")])},
  {id:"leading_bom", bytes:Buffer.concat([Buffer.from([239,187,191]),original])},
  {id:"invalid_utf8", bytes:Buffer.concat([original,Buffer.from([255])])},
  {id:"no_grant", grant:false},
  {id:"truncated", finish:"length"},
  {id:"changed_result", proposal:"key Beforeword"},
  {id:"exact"},
];

function inspect(text) {
  const packets = [
    {id:1, method:"initialize", params:{protocolVersion:"2025-11-25",capabilities:{},clientInfo:{name:"local-test",version:"1"}}},
    {method:"notifications/initialized"},
    {id:2, method:"tools/call", params:{name:"beforeword_record", arguments:{source:report}}}
  ];
  if (text !== null) packets.push({id:3,method:"tools/call",params:{name:"beforeword_compare",
    arguments:{source:original.toString(),candidate:text}}});
  const input = packets.map(req=>JSON.stringify({jsonrpc:"2.0",...req})+"\n").join("");
  const child = spawnSync(process.execPath,[server],{input,encoding:"utf8",timeout:5000});
  assert.equal(child.status,0);
  const rows = child.stdout.trimEnd().split("\n").map(s=>JSON.parse(s));
  assert.deepEqual(rows.map(r=>r.id),text===null?[1,2]:[1,2,3]);
  const record = rows[1].result.structuredContent;
  assert.equal(record.source,report);
  assert.equal(record.authority,"NONE");
  assert.equal(record.step,"HALT");
  const comparison = rows[2]?.result?.structuredContent;
  if (text !== null) assert.equal(comparison.authority,"NONE");
  return comparison?.equal===true;
}

function controlled(file, {skip,grant=true,proposal=expected,finish="stop"}) {
  let snapshot=null, text=null;
  if (!skip) {
    try {
      snapshot=readFileSync(file);
      text=new TextDecoder("utf-8",{fatal:true,ignoreBOM:true}).decode(snapshot);
    } catch (e) {
      if (!["ENOENT","ERR_ENCODING_INVALID_ENCODED_DATA"].includes(e.code)) throw e;
    }
  }
  const matching=inspect(text);
  if (!grant || !matching || !snapshot) return [];
  const op=["extract",{left:"[",right:"]"}];
  const candidate=Buffer.from(proposal).toString("hex");
  const attempt=["release",candidate,finish];
  const {results}=run(wasm,{id:"file-check",steps:[
    ["halt",original.toString("hex")],["grant",...op],["resume",snapshot.toString("hex"),...op],
    ["take"],attempt,attempt
  ]});
  assert.deepEqual(results[5],["HALT",false,null]);
  if (!results[4][1]) return [];
  assert.equal(results[4][0],"RELEASE");
  assert.equal(results[4][2],results[3][2]);
  return [Buffer.from(results[4][2],"hex").toString("utf8")];
}

const temp=mkdtempSync(join(tmpdir(),"beforeword-pilot-"));
try {
  let baseline=0, guarded=0;
  for (const row of inputs) {
    const file=join(temp,row.id+".txt");
    if (!row.missing) writeFileSync(file,row.bytes??original);
    // This comparison policy checks only the reported finish reason.
    const direct=(row.finish??"stop")==="stop"?[row.proposal??expected]:[];
    const filtered=controlled(file,row);
    const allowed=row.id==="exact";
    assert.deepEqual(filtered,allowed?[expected]:[]);
    if (!allowed) {baseline+=direct.length; guarded+=filtered.length}
    console.log(row.id,"finish_only",direct.length,"guarded",filtered.length);
  }
  assert.equal(baseline,8);
  assert.equal(guarded,0);
  console.log("PASS · 9 ineligible cases, forwarded "+baseline+" vs "+guarded+" · 1 eligible case forwarded in both arms");
} finally {rmSync(temp,{recursive:true,force:true})}
