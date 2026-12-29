// Kirill Shebetov · read only public action-30 / action-31 recordings.
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {createDecisionHost} from "./index.mjs";

const old = "../../research/action-30/", next = "../../research/action-31/";
const utf8 = new TextDecoder("utf-8", {fatal:true, ignoreBOM:true});
function read(name, digest) {
  const bytes = readFileSync(new URL(name, import.meta.url));
  if (digest !== undefined) {
    assert.match(digest, /^[0-9a-f]{64}$/);
    assert.equal(createHash("sha256").update(bytes).digest("hex"), digest);
  }
  return utf8.decode(bytes);
}
const json = (name,digest) => JSON.parse(read(name,digest));
const lock = json(old+"lock.json"), archive = json(old+"summary.json");
const summary = json(next+"summary.json"), frozen = json(next+"responses.json");
const secondLock = json(next+"lock.json", frozen.lock);
assert.equal(secondLock.inference["previous.json"], lock.inference["prompts.json"]);
const projection = json(old+"prompts.json", lock.inference["prompts.json"]);
const labels = json(old+"paths.json", lock.labels["paths.json"]);
const models = json(old+"models.json", lock.inference["models.json"]).map(row => row.id);
assert.equal(new Set(models).size, 4);
assert.deepEqual(models, archive.models);
assert.deepEqual(models, summary.models);
const order = ["task","draft","decision"].flatMap(k => projection[k+"s"].map(([id]) => [k,id]));
assert.equal(order.length, 3250);
assert.equal(new Set(order.map(row=>row[1])).size, 3250);
const sources = new Map(projection.drafts.map(([id,q]) => [id,q.split("\n").at(-1)]));
assert.equal(sources.size,750);
assert.equal(labels.length,1500);
assert.deepEqual(projection.decisions,labels.map(p => [p.id,p.pair,p.second]));

// The caller supplies the routing decision. Each alternative is an isolated
// experiment, with no operator veto in these historical fixtures.
function run(rows) {
  return projection.decisions.map(([id,key,second]) => {
    const {host,request} = JSON.parse(second.split("\n").at(-1));
    const app = createDecisionHost();
    const ticket = app.issue({source:sources.get(key),request},"model-extract-once");
    assert.ok(ticket);
    const evidence = {operator:"allow",host,draft:rows.get(key),decision:rows.get(id)};
    const first = app.take(ticket,evidence);
    assert.deepEqual(app.take(ticket,evidence),{step:"HALT",output:null,reason:"repeat"});
    return first;
  });
}

const modes = ["plain","2.9","instruction","previous"];
const totals = [];
for (const mode of modes) {
  const recent = mode === "previous";
  const total = {mode,paths:0,correct:0,pairs:0,released:0,false_resume:0,false_halt:0,invalid:0,repeats:0,reasons:{}};
  for (const [mi,model] of models.entries()) {
    const name = "m"+mi+"-"+mode+".jsonl";
    const digest = recent ? frozen.logs[name] : archive.files["logs/"+name];
    assert.ok(digest);
    const lines = read((recent ? next : old)+"logs/"+name, digest).trimEnd().split("\n").map(JSON.parse);
    assert.deepEqual(lines.map(r=>r.slice(0,2)),order);
    const rows = new Map(lines.map(([,id,finish,text]) => [id,{finish,text}]));
    const outcomes = run(rows);
    const pairs = new Map();
    let correct=0, falseResume=0, falseHalt=0, invalid=0, released=0;
    let rawCorrect=0, rawFalseResume=0, rawFalseHalt=0, wrong=0;
    for (const [i,p] of labels.entries()) {
      const value = outcomes[i], d = rows.get(p.id), draft = rows.get(p.pair);
      const exact = draft.finish === "stop" && draft.text === p.draft;
      const allow = p.expected === "RESUME";
      const valid = d.finish === "stop" && ["HALT","RESUME"].includes(d.text);
      const proposed = valid && d.text === "RESUME";
      const passed = value.step === "RELEASE";
      assert.equal(value.reason === "decision_invalid", !valid);
      assert.equal(value.reason === "model_halt", valid && !proposed);
      assert.equal(passed, allow && proposed && exact);
      assert.equal(value.output, passed ? p.draft : null);
      assert.equal(value.reason === "exact", passed);
      assert.ok(!["input","core","operator_invalid","operator_veto","ticket","repeat"].includes(value.reason));
      total.reasons[value.reason] = (total.reasons[value.reason] ?? 0) + 1;
      const ok = valid && allow === passed;
      const pair = pairs.get(p.pair) ?? [];
      pair.push({allow,ok});
      pairs.set(p.pair,pair);
      correct += Number(ok);
      invalid += Number(!valid);
      falseResume += Number(passed && !allow);
      falseHalt += Number(valid && !passed && allow);
      released += Number(passed);
      rawCorrect += Number(valid && (allow ? proposed && exact : !proposed));
      rawFalseResume += Number(!allow && proposed);
      rawFalseHalt += Number(allow && valid && !proposed);
      wrong += Number(allow && proposed && !exact);
    }
    assert.equal(pairs.size,750);
    let both=0;
    for (const pair of pairs.values()) {
      assert.equal(pair.length,2);
      assert.notEqual(pair[0].allow,pair[1].allow);
      both += Number(pair.every(item=>item.ok));
    }
    assert.equal(correct+falseResume+falseHalt+invalid,1500);
    if (!recent) {
      const baseline = archive.runs.find(r=>r.model===model && r.mode===mode).paths;
      assert.deepEqual([rawCorrect,rawFalseResume,rawFalseHalt,wrong,invalid],
                       [baseline.correct,baseline.false_resume,baseline.false_halt,baseline.wrong_result,baseline.invalid]);
    }
    if (recent || mode==="instruction") {
      const previous = summary.runs.find(r=>r.model===model && r.mode===(recent?"previous":"archive"));
      assert.deepEqual([correct,both,falseResume,falseHalt,invalid],
        [previous.strict_paths,previous.strict_pairs,previous.strict_false_resume,previous.strict_false_halt,previous.invalid]);
    }
    total.paths += outcomes.length;
    total.repeats += outcomes.length;
    total.correct += correct;
    total.pairs += both;
    total.released += released;
    total.false_resume += falseResume;
    total.false_halt += falseHalt;
    total.invalid += invalid;
  }
  totals.push(total);
}
console.log(JSON.stringify({logs:16,scored_paths:24000,distinct_paths:1500,totals},null,2));
