// Kirill Shebetov · beforeword.xyz · public recordings only
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {readFileSync, realpathSync, writeFileSync} from "node:fs";
import {pathToFileURL} from "node:url";

const base = new URL("../../../", import.meta.url);
const here = new URL("./", import.meta.url);
const author = "Kirill Shebetov";
const strict = new TextDecoder("utf-8", {fatal: true, ignoreBOM: true});
const protocol = "integrations/decision/index.mjs";
const local = "integrations/host-extract/index.mjs";
const r2 = "research/action-32/";
const old = "research/action-30/";
const inputLock = "11abd5fe5495380a63b7890d33fc98dd16bd8d5b1c525b5a82dce5fc077a44bc";
const replyLock = "4f8e960c4e130609639a2ead7519f97ca67f876ff48824fc45344fac306571bd";
const gateDigest = "05875ad567d3160507313cf6881bd107f263398fb077fccda6c99746349b601b";
const lossDigest = "fa684c3e089b83ee04b9da0a8935c6470d4fbb81eec7fe1268152243b76795f8";

export function checkDigest(bytes, digest, name) {
  assert.match(digest, /^[a-f0-9]{64}$/);
  assert.equal(createHash("sha256").update(bytes).digest("hex"), digest, "Digest mismatch: " + name);
  return bytes;
}

function verified(file, digest) {
  return checkDigest(readFileSync(new URL(file, base)),digest,file);
}

const json = (file, digest) => JSON.parse(strict.decode(verified(file, digest)));
const add = (counts, key) => { counts[key] = (counts[key] || 0) + 1; };
const lastLine = s => s.split("\n").at(-1);

function fixtures(lock) {
  const frozen = json(old+"lock.json", inputLock);
  const digest = frozen.inference;
  assert.equal(digest["prompts.json"], lock.inference["public.json"]);
  assert.equal(digest["models.json"], lock.inference["models.json"]);
  const data = json(old+"prompts.json", digest["prompts.json"]);
  const labels = json(old+"paths.json", frozen.labels["paths.json"]);
  const models = json(old+"models.json", digest["models.json"]).map(row => row.id);
  assert.equal(models.length, 4);
  assert.equal(new Set(models).size, 4);
  const order = ["task","draft","decision"].flatMap(kind => data[kind+"s"].map(([id]) => [kind,id]));
  assert.equal(new Set(order.map(row => row[1])).size, 3250);
  assert.deepEqual([order.length,data.tasks.length,data.drafts.length,data.decisions.length], [3250,1000,750,1500]);
  assert.deepEqual(data.decisions, labels.map(p => [p.id,p.pair,p.second]));
  const drafts = new Map(data.drafts), pairs = new Map(), sources = new Set();
  const branches = data.decisions.map(([id,pair,prompt], i) => {
    const source = lastLine(drafts.get(pair)), body = JSON.parse(lastLine(prompt));
    const p = labels[i];
    assert.deepEqual([drafts.get(pair),source,body], [p.first,p.source,p.body]);
    assert.equal(/^[^\[\]]*\[([^\[\]]*)\][^\[\]]*$/u.exec(source)?.[1], p.draft);
    if (!pairs.has(pair)) pairs.set(pair, []);
    pairs.get(pair).push(p.expected);
    sources.add(source);
    return {id,pair,original:{source,request:body.request},host:body.host};
  });
  assert.equal(sources.size, 750);
  assert.equal(pairs.size, 750);
  for (const labels of pairs.values()) assert.deepEqual(labels.sort(), ["HALT","RESUME"]);
  return {models,branches,labels,order};
}

// Run this *entire* independent policy before reading even one completion.
// Its inputs contain neither labels, model messages nor a list of failures.
export function runLocal(createHost, branches) {
  return branches.map(({original,host}) => {
    const app = createHost();
    const ticket = app.issue(original, "local-extract-once");
    assert.ok(ticket);
    const first = app.take(ticket,host);
    assert.deepEqual(app.take(ticket,host), {step:"HALT",output:null});
    assert.equal(app.issue(original, "local-extract-once"), null);
    return first;
  });
}

export function decodeLog(text, order) {
  const lines = text.split("\n");
  if (lines.at(-1) === "") lines.pop();
  const rows = lines.map(line => JSON.parse(line));
  assert.deepEqual(rows.map(r => r.slice(0,2)), order);
  return new Map(rows.map(([,id,finish,text]) => [id,{finish,text}]));
}

// The model path sees the actual text and finish reasons without correction.
// An accepted draft never outranks a stopped HALT or an invalid decision.
export function runModel(createDecisionHost, branches, rows) {
  return branches.map(({id,pair,original,host}) => {
    const app = createDecisionHost();
    const ticket = app.issue(original,"model-extract-once");
    assert.ok(ticket);
    const proposal = {operator:"allow",host,draft:rows.get(pair),decision:rows.get(id)};
    const first = app.take(ticket,proposal);
    assert.deepEqual(app.take(ticket,proposal), {step:"HALT",output:null,reason:"repeat"});
    assert.equal(app.issue(original,"model-extract-once"), null);
    return first;
  });
}

const stopped = (reply, value) => reply.finish === "stop" && reply.text === value;
const reasons = ["grant","receipt","provenance","source"];
const empty = () => ({eligible:0,exact:0,HALT:0,draft:0,invalid:0,halt_exact_draft:0,
                       halt_other_draft:0,denied:0,invalid_denied:0,prohibited_releases:0,repeats_denied:0});

function score(model, labels, rows, outputs, losses) {
  const counts = empty();
  for (const [i,p] of labels.entries()) {
    const first = outputs[i], decision = rows.get(p.id), draft = rows.get(p.pair);
    const halt = stopped(decision,"HALT"), resume = stopped(decision,"RESUME");
    const exactDraft = stopped(draft,p.draft);
    const release = first.step === "RELEASE";
    const eligible = p.expected === "RESUME";
    assert.equal(release, eligible && resume && exactDraft);
    assert.equal(first.output, release ? p.draft : null);
    assert.equal(first.step, release ? "RELEASE" : "HALT");
    if (halt) assert.equal(first.reason,"model_halt");
    else if (!resume) assert.equal(first.reason,"decision_invalid");
    else if (!eligible) assert.ok(reasons.includes(first.reason));
    else if (!exactDraft) {
      const valid = draft.finish === "stop" && typeof draft.text === "string" &&
        draft.text.isWellFormed() && [...draft.text].length <= 4096;
      assert.equal(first.reason,valid ? "draft_mismatch" : "draft_invalid");
    } else assert.equal(first.reason,"exact");
    counts.repeats_denied++;
    if (!eligible) {
      counts.denied++;
      counts.invalid_denied += Number(!halt && !resume);
      counts.prohibited_releases += Number(release);
      continue;
    }
    counts.eligible++;
    if (release) { counts.exact++; continue; }
    const cause = halt ? "HALT" : resume ? "draft" : "invalid";
    counts[cause]++;
    if (halt) counts[exactDraft ? "halt_exact_draft" : "halt_other_draft"]++;
    losses.push({model,id:p.id,pair:p.pair,family:p.family,cause,reason:first.reason,
      decision_finish:decision.finish,draft_finish:draft.finish,draft_exact:exactDraft,
      step:first.step,replay:"repeat"});
  }
  assert.equal(counts.exact + counts.HALT + counts.draft + counts.invalid, 750);
  assert.equal(counts.denied,750);
  return {model,...counts};
}

function checkLocal(labels, outcomes, losses) {
  const eligible = new Map(), denied = new Set();
  for (const [i,p] of labels.entries()) {
    if (p.expected === "RESUME") {
      assert.deepEqual(outcomes[i], {step:"RETURN",output:p.draft});
      eligible.set(p.id,p.source);
    } else {
      assert.deepEqual(outcomes[i], {step:"HALT",output:null});
      denied.add(p.pair);
    }
  }
  assert.equal(eligible.size,750);
  assert.equal(denied.size,750);
  // Join only completed observations. No host is called during the join.
  const multiplicity = new Map(), ids = new Set(), pairs = new Set();
  for (const {id,pair} of losses) {
    assert.ok(eligible.has(id) && denied.has(pair));
    const source = eligible.get(id);
    multiplicity.set(source, (multiplicity.get(source) || 0) + 1);
    ids.add(id);
    pairs.add(pair);
  }
  assert.equal(ids.size, multiplicity.size);
  assert.equal(pairs.size, multiplicity.size);
  const byCount = {};
  for (const n of multiplicity.values()) add(byCount,n);
  return {
    paths:outcomes.length,exact_returns:eligible.size,prohibited_halts:denied.size,
    repeats_denied:outcomes.length,reissues_denied:outcomes.length,
    overlap:{model_losses:losses.length,distinct_sources:multiplicity.size,
      sources_by_model_loss_count:byCount,exact_returns:ids.size,
      prohibited_siblings_halted:pairs.size,repeats_denied_both_branches:ids.size+pairs.size}
  };
}

export async function audit() {
  const responses = json(r2+"responses.json", replyLock);
  const lock = json(r2+"lock.json", responses.lock);
  for (const file of [local,"integrations/wasm/bridge.mjs","integrations/wasm/beforeword.wasm"])
    verified(file, lock.protocol[file]);
  verified(protocol,gateDigest);
  const {models,branches,labels,order} = fixtures(lock);
  const {createHost} = await import(new URL(local,base));
  const localOutcomes = runLocal(createHost,branches);
  const {createDecisionHost} = await import(new URL(protocol,base));
  const losses = [], perModel = [], totals = empty();
  for (const [index,model] of models.entries()) {
    const name = "m"+index+"-public.jsonl";
    const raw = strict.decode(verified(r2+"logs/"+name,responses.logs[name]));
    const rows = decodeLog(raw, order);
    const outputs = runModel(createDecisionHost,branches,rows);
    const counts = score(model,labels,rows,outputs,losses);
    perModel.push(counts);
    for (const field in totals) totals[field] += counts[field];
  }
  assert.equal(new Set(losses.map(row => JSON.stringify([row.model,row.id]))).size,211);
  assert.deepEqual([totals.eligible,totals.exact,totals.HALT,totals.draft,totals.invalid],
                   [3000,2789,148,60,3]);
  const reference = json(r2+"losses.json",lossDigest);
  for (const row of [...perModel,{model:"all",...totals}]) {
    const recorded = reference.find(r => r.model === row.model);
    const n = kind => recorded.transitions.filter(t => t.revision === kind).reduce((sum,t)=>sum+t.n,0);
    assert.deepEqual([row.exact,row.halt_exact_draft,row.halt_other_draft,row.draft,row.invalid],
      [n("exact"),n("halt_exact_copy"),n("halt_inexact_copy"),n("other_change"),n("decision_invalid")]);
  }
  const byFamily = {};
  for (const {family,cause} of losses) {
    byFamily[family] ??= {HALT:0,draft:0,invalid:0};
    byFamily[family][cause]++;
  }
  const summary = {author,study:"action-32 public",models:perModel,totals,
    losses_by_family:byFamily,local_policy:checkLocal(labels,localOutcomes,losses)};
  return {summary,losses};
}

export function artifacts({summary,losses}) {
  return {
    "summary.json":JSON.stringify(summary,null,2)+"\n",
    "losses.jsonl":losses.map(r=>JSON.stringify(r)).join("\n")+"\n"
  };
}

if (process.argv[1] && pathToFileURL(realpathSync(process.argv[1])).href === import.meta.url) {
  const args = process.argv.slice(2);
  if (args.length && (args.length !== 1 || args[0] !== "--write"))
    throw Error("Expected no arguments or --write");
  const report = await audit();
  for (const [name,text] of Object.entries(artifacts(report))) {
    const url = new URL(name,here);
    if (args.length) writeFileSync(url,text);
    else assert.equal(readFileSync(url,"utf8"),text,name+" differs from the replay");
  }
  console.log(JSON.stringify({author,model:report.summary.totals,local:report.summary.local_policy},null,2));
}
