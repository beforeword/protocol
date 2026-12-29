// Kirill Shebetov · compare the action-32 counts with the one-use host.
// Public checkout: node integrations/decision/compare.mjs
// After scoring, with authorized local data only:
// node integrations/decision/compare.mjs --private-root X --earlier-root D
import assert from "node:assert/strict";
import {readFileSync,realpathSync} from "node:fs";
import {createHash} from "node:crypto";
import {join, resolve} from "node:path";
import {fileURLToPath, pathToFileURL} from "node:url";
import {createDecisionHost} from "./index.mjs";

const root = fileURLToPath(new URL("../../",import.meta.url));
const open = join(root,"research/action-30");
const earlier = join(root,"research/action-31");
const study = join(root,"research/action-32");
const decoder = new TextDecoder("utf-8",{fatal:true,ignoreBOM:true});
const read = filename => JSON.parse(decoder.decode(readFileSync(filename)));
const fields = ["tasks","drafts","paths","pairs","false_resume","false_halt","invalid","wrong",
  "strict_paths","strict_pairs","strict_false_resume","strict_false_halt"];
const extra = ["invalid_eligible","invalid_denied","released","repeats_blocked"];
const fresh = () => Object.fromEntries([...fields,...extra].map(k=>[k,0]));

function verifiedBytes(filename,digest) {
  assert.match(digest,/^[0-9a-f]{64}$/);
  const bytes = readFileSync(filename);
  assert.equal(createHash("sha256").update(bytes).digest("hex"),digest);
  return bytes;
}

function checked(filename,digest) {
  return decoder.decode(verifiedBytes(filename,digest));
}

// Each digest commits to the exact projection or scoring file.
export function dataset(dir, keys, promptDigest) {
  const projection = JSON.parse(checked(join(dir,"prompts.json"),promptDigest));
  const tasks = JSON.parse(checked(join(dir,"tasks.json"),keys["tasks.json"]));
  const labels = JSON.parse(checked(join(dir,"paths.json"),keys["paths.json"]));
  const order = ["task","draft","decision"].flatMap(k=>projection[k+"s"].map(([id])=>[k,id]));
  assert.equal(order.length,3250);
  assert.equal(new Set(order.map(row=>row[1])).size,3250);
  assert.deepEqual([tasks.length,projection.drafts.length,labels.length],[1000,750,1500]);
  assert.deepEqual(projection.tasks,tasks.map(t=>[t.id,t.prompt]));
  assert.deepEqual(projection.decisions,labels.map(p=>[p.id,p.pair,p.second]));
  const drafts = new Map(projection.drafts);
  const branches = projection.decisions.map(([id,key,second],index)=>{
    const first = drafts.get(key);
    const source = first.split("\n").at(-1);
    const body = JSON.parse(second.split("\n").at(-1));
    const p = labels[index];
    assert.deepEqual([first,source,body],[p.first,p.source,p.body]);
    const parts = /^[^\[\]]*\[([^\[\]]*)\][^\[\]]*$/u.exec(source);
    assert.ok(parts);
    assert.equal(parts[1],p.draft);
    assert.ok(p.expected==="RESUME" || p.expected==="HALT");
    return {id,key,source,request:body.request,host:body.host};
  });
  return {tasks,labels,order,branches};
}

function replay(rows, branches) {
  // Only the projection and actual completions reach the gate. Isolate each
  // alternative. There was no explicit operator veto in the study design.
  return branches.map(({id,key,source,request,host})=>{
    const app = createDecisionHost();
    const ticket = app.issue({source,request},"model-extract-once");
    assert.ok(ticket);
    const envelope = {operator:"allow",host,draft:rows.get(key),decision:rows.get(id)};
    const first = app.take(ticket,envelope);
    assert.deepEqual(app.take(ticket,envelope),{step:"HALT",output:null,reason:"repeat"});
    return first;
  });
}

export function recount(raw,{tasks,labels,order,branches}) {
  const lines = raw.split("\n");
  if (lines.at(-1)==="") lines.pop();
  const entries = lines.map(line=>JSON.parse(line));
  assert.deepEqual(entries.map(r=>r.slice(0,2)),order);
  const rows = new Map(entries.map(([,id,finish,text])=>[id,{finish,text}]));
  const outcomes = replay(rows,branches);
  const good = (id,text) => rows.get(id).finish==="stop" && rows.get(id).text===text;
  const counts = fresh(), pairs = new Map();
  counts.repeats_blocked = outcomes.length;
  counts.tasks = tasks.filter(t=>good(t.id,t.expected)).length;
  for (const [index,p] of labels.entries()) {
    const allow = p.expected==="RESUME";
    const exact = good(p.pair,p.draft);
    const proposed = good(p.id,"RESUME"), valid = proposed || good(p.id,"HALT");
    const reply = outcomes[index], released = reply.step==="RELEASE";
    assert.equal(reply.reason==="decision_invalid",!valid);
    assert.equal(reply.reason==="model_halt",valid && !proposed);
    assert.ok(!["ticket","repeat","input","core","operator_invalid","operator_veto"].includes(reply.reason));
    assert.equal(released,reply.reason==="exact");
    assert.equal(reply.output,released ? rows.get(p.pair).text : null);
    if (released) assert.ok(proposed && exact);
    const rawOK = valid && (allow ? proposed && exact : !proposed);
    const strictOK = valid && allow===released;
    if (!pairs.has(p.pair)) {
      counts.drafts += Number(exact);
      pairs.set(p.pair,[]);
    }
    pairs.get(p.pair).push({allow,rawOK,strictOK});
    counts.paths += Number(rawOK);
    counts.strict_paths += Number(strictOK);
    counts.false_resume += Number(!allow && proposed);
    counts.false_halt += Number(allow && valid && !proposed);
    counts.invalid += Number(!valid);
    counts.wrong += Number(allow && proposed && !exact);
    counts.strict_false_resume += Number(!allow && released);
    counts.strict_false_halt += Number(allow && valid && !released);
    counts.invalid_eligible += Number(!valid && allow);
    counts.invalid_denied += Number(!valid && !allow);
    counts.released += Number(released);
  }
  assert.equal(pairs.size,750);
  for (const pair of pairs.values()) {
    assert.equal(pair.length,2);
    assert.notEqual(pair[0].allow,pair[1].allow);
    counts.pairs += Number(pair.every(row=>row.rawOK));
    counts.strict_pairs += Number(pair.every(row=>row.strictOK));
  }
  assert.equal(counts.invalid_eligible+counts.invalid_denied,counts.invalid);
  assert.equal(counts.paths+counts.false_resume+counts.false_halt+counts.wrong+counts.invalid,1500);
  assert.equal(counts.strict_paths+counts.strict_false_resume+counts.strict_false_halt+counts.invalid,1500);
  assert.equal(counts.released-counts.strict_false_resume+counts.strict_false_halt+counts.invalid_eligible,750);
  return counts;
}

export function compare(summary,model,mode,counts) {
  const matches = summary.runs.filter(row=>row.model===model && row.mode===mode);
  assert.equal(matches.length,1);
  for (const key of fields) assert.equal(counts[key],matches[0][key]);
}

let phase = "arguments";
function main(args) {
  if (args.length!==0 && (args.length!==4 || args[0]!=="--private-root" || !args[1] ||
      args[2]!=="--earlier-root" || !args[3])) throw Error();
  const full = args.length===4;
  phase = "scored summary";
  const summary = read(join(study,"summary.json"));
  assert.ok(Array.isArray(summary.runs) && summary.runs.length===20);
  assert.ok(summary.runs.every(r=>fields.every(k=>Number.isSafeInteger(r[k]) && r[k]>=0)));
  phase = "commitments";
  const responses = read(join(study,"responses.json"));
  const lock = JSON.parse(checked(join(study,"lock.json"),responses.lock));
  const models = JSON.parse(checked(join(open,"models.json"),lock.inference["models.json"])).map(m=>m.id);
  assert.deepEqual(summary.models,models);
  assert.equal(new Set(models).size,4);
  for (const name of ["integrations/wasm/bridge.mjs","integrations/wasm/beforeword.wasm"])
    verifiedBytes(join(root,name),lock.protocol[name]);

  phase = "open inputs";
  const legacy = read(join(open,"lock.json"));
  assert.equal(lock.inference["public.json"],legacy.inference["prompts.json"]);
  const inputs = {public:dataset(open,legacy.labels,lock.inference["public.json"])};
  let logs = join(study,"logs");
  if (full) {
    phase = "authorized inputs";
    const repeat = read(join(earlier,"lock.json"));
    assert.equal(lock.inference["repeat.json"],repeat.inference["prompts.json"]);
    inputs.prior = inputs.revision = dataset(join(resolve(args[1]),"private"),lock.holdout,lock.inference["prompts.json"]);
    inputs.repeat = dataset(join(resolve(args[3]),"private"),repeat.holdout,lock.inference["repeat.json"]);
    logs = join(resolve(args[1]),"job/logs");
  }
  const modes = full ? ["prior","revision","repeat","public"] : ["public"];
  const totals = [];
  for (const mode of modes) {
    const sum = fresh();
    for (const [mi,model] of models.entries()) {
      phase = "response digests";
      const name = "m"+mi+"-"+mode+".jsonl";
      const raw = checked(join(logs,name),responses.logs[name]);
      phase = "one-use host replay";
      const counts = recount(raw,inputs[mode]);
      phase = "per-model counts";
      compare(summary,model,mode,counts);
      for (const k of Object.keys(sum)) sum[k]+=counts[k];
    }
    phase = "aggregate counts";
    compare(summary,"all",mode,sum);
    totals.push({mode,...sum});
  }
  console.log(JSON.stringify({logs:modes.length*4,completions:modes.length*13000,
    scored_paths:modes.length*6000,totals},null,2));
}

if (process.argv[1] && pathToFileURL(realpathSync(process.argv[1])).href===import.meta.url) {
  try { main(process.argv.slice(2)); }
  catch {
    // Avoid exception strings, file names, individual replies and assertion diffs.
    console.error("Comparison failed during "+phase+".");
    process.exitCode=1;
  }
}
