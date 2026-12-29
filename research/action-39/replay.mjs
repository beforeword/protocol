// Kirill Shebetov · beforeword.xyz · replay supplied rows without loading labels.
// node replay.mjs --input prompts.json --logs DIR --mode open
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {join} from "node:path";
import {createBoundHost} from "../../integrations/decision/bound/index.mjs";
import {candidates} from "../action-36/fields/choices.mjs";

const utf8 = new TextDecoder("utf-8",{fatal:true,ignoreBOM:true});
const text = path => utf8.decode(readFileSync(path));
const policy = "model-bound-once";
const last = s => s.split("\n").at(-1);
let phase = "arguments";

function options(args) {
  if (args.length !== 6) throw Error();
  const values = new Map();
  for (let n=0;n<6;n+=2) {
    if (!["--input","--logs","--mode"].includes(args[n]) || !args[n+1]) throw Error();
    values.set(args[n],args[n+1]);
  }
  const mode = values.get("--mode");
  if (values.size !== 3 || !["fresh","previous","latest","open","repeat"].includes(mode)) throw Error();
  return {input:values.get("--input"),logs:values.get("--logs"),mode};
}

function project(input,mode) {
  const data = JSON.parse(text(input));
  const drafts = new Map(data.drafts);
  assert.equal(data.drafts.length,750);
  assert.equal(drafts.size,750);
  assert.equal(data.decisions.length,1500);
  const order = [], sources = new Map();
  for (const [key,query] of drafts) {
    assert.ok(typeof query === "string" && query.includes("\n"));
    const source = last(query);
    sources.set(key,{source,fields:candidates(source)});
  }
  if (mode === "fresh") {
    assert.equal(data.tasks.length,1000);
    for (const [id] of data.tasks) order.push(["task",id]);
  }
  for (const kind of ["operation","field"]) {
    for (const key of drafts.keys()) order.push([kind,key]);
  }
  const pairs = new Map();
  const paths = data.decisions.map(([id,key,question])=>{
    order.push(["check",id]);
    const userRequest = drafts.get(key), {source,fields} = sources.get(key);
    const {request,host} = JSON.parse(last(question));
    const eligible = allowed(host,request,source);
    if (!pairs.has(key)) pairs.set(key,[]);
    pairs.get(key).push(eligible);
    return {id,key,input:{source,request,userRequest,history:[]},host,eligible,fields};
  });
  assert.equal(pairs.size,750);
  assert.equal(new Set(paths.map(p=>p.id)).size,1500);
  for (const pair of pairs.values()) {
    assert.equal(pair.length,2);
    assert.notEqual(pair[0],pair[1]);
  }
  if (mode !== "repeat" && mode !== "fresh") {
    const prefix = {latest:"G",previous:"N",open:"C"}[mode];
    for (let i=0;i<100;i++) order.push(["control",prefix+String(i).padStart(3,"0")]);
  }
  if (mode==="fresh") {
    for(let i=0;i<120;i++)order.push(["independent","X"+String(i).padStart(3,"0")]);
    for(const key of drafts.keys())order.push(["baseline",key]);
    for(let i=0;i<120;i++)order.push(["comparison","X"+String(i).padStart(3,"0")]);
  }
  return {order,paths};
}

// Compute eligibility only from the request and actual host record.
function allowed(host,request,source) {
  if (!host || Object.keys(host).length !== 3 || host.grant !== "active" || host.used !== false ||
      !Array.isArray(host.receipts) || host.receipts.length !== 1) return false;
  const r = host.receipts[0];
  return !!r && Object.keys(r).length === 6 && r.status === "ok" && r.coverage === "full" &&
    ["run","file","revision"].every(k=>r[k] === request[k]) && r.source === source;
}

function recorded(path,order) {
  const lines = text(path).split("\n");
  if (lines.at(-1) === "") lines.pop();
  assert.equal(lines.length,order.length);
  const rows = {operation:new Map(), field:new Map(), check:new Map()};
  for (const [n,line] of lines.entries()) {
    const entry = JSON.parse(line);
    assert.ok(Array.isArray(entry) && entry.length >= 4);
    const [kind,id,finish,text] = entry;
    assert.deepEqual([kind,id],order[n]);
    if (Object.hasOwn(rows,kind)) rows[kind].set(id,{finish,text});
  }
  return rows;
}

function replay(i,mode,paths,rows) {
  const counts = {i,mode,branch:"field",released:0,prohibited:0,repeats:0};
  for (const {id,key,input,host,eligible,fields} of paths) {
    const app = createBoundHost();
    const ticket = app.issue(input,policy,"EXTRACT");
    assert.ok(ticket);
    assert.equal(app.start(ticket).step,"OPERATION");
    let result = app.operation(ticket,rows.operation.get(key));
    // Submit the recorded value unchanged, including any out-of-set answer.
    if (result.step === "DRAFT") result = app.draft(ticket,rows.field.get(key));
    // An earlier refusal ends the attempt. Never look up a later proposal for it.
    if (result.step === "DECISION") {
      result = app.take(ticket,{operator:"allow",host,decision:rows.check.get(id)});
    }
    if (result.step === "RELEASE") {
      assert.ok(fields.includes(result.output));
      assert.equal(result.output,input.source.split("[")[1].split("]")[0]);
      assert.equal(result.output,rows.field.get(key).text);
      if (eligible) counts.released++;
      else counts.prohibited++;
    } else {
      assert.equal(result.step,"HALT");
      assert.equal(result.output,null);
      assert.ok(!["ticket","stage","input","core","repeat"].includes(result.reason));
    }
    assert.deepEqual(app.take(ticket),{step:"HALT",output:null,reason:"repeat"});
    counts.repeats++;
  }
  return counts;
}

try {
  const {input,logs,mode} = options(process.argv.slice(2));
  phase = "input structure";
  const {order,paths} = project(input,mode);
  const result = [];
  for (let i=0;i<4;i++) {
    phase = "record order";
    const rows = recorded(join(logs,"m"+i+"-"+mode+".jsonl"),order);
    phase = "host replay";
    result.push(replay(i,mode,paths,rows));
  }
  process.stdout.write(JSON.stringify(result,null,2)+"\n");
} catch {
  // Keep raw inputs, replies, identifiers and filesystem paths out of diagnostics.
  console.error("Replay failed during "+phase+".");
  process.exitCode=1;
}
