// Offline check. Both implementations hash the same ordered receipt stream.
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { Reading } from "./operations.mjs";

const read = path => JSON.parse(readFileSync(new URL(path, import.meta.url), "utf8"));
const counts = {};
const digest = createHash("sha256");
const cmd = (source, op, args) => JSON.stringify({ source, op, args });
const reply = (content, finish_reason = "stop") => JSON.stringify({ finish_reason, content });

function expect(raw, step = "reject", output = null) {
  const accepted = step !== "reject";
  const row = JSON.parse(raw);
  assert.deepEqual(row, {
    status: "RECORD_ONLY", authority: "NONE", finalMeaningAllowed: false,
    step: accepted ? step : "HALT", accepted, output,
  });
  counts[step] = (counts[step] ?? 0) + 1;
  digest.update(raw + "\n");
  return row.output;
}

function held(s) {
  const r = new Reading();
  expect(r.halt(s), "HALT", s);
  return r;
}

function granted(s, op, args) {
  const r = held(s);
  const t = r.grant(cmd(s, op, args));
  assert.equal(typeof t, "symbol");
  return [r, t];
}

function returned(source, op, args, target) {
  const [r, token] = granted(source, op, args);
  const proposal = JSON.stringify({ op, args, source });
  expect(r.resume(token, proposal), "RESUME");
  const result = expect(r.take(), "RETURN", target);
  return [r, token, result];
}

function complete(source, op, args, target) {
  const [r, token, result] = returned(source, op, args, target);
  // Only the computed result is echoed into the positive release control.
  const candidate = reply(result);
  expect(r.release(token, candidate), "RELEASE", target);
  return [r, token, candidate];
}

function scenarios() {
  const data = read("../scenarios.json");
  assert.equal(data.length, 1000);
  assert.equal(new Set(data.map(d => d.id)).size, 1000);
  const groups = new Map();
  for (const d of data) {
    const { source: s, op, args: a, kind, target } = d;
    if (!groups.has(d.group)) groups.set(d.group, new Map());
    const group = groups.get(d.group);
    assert(!group.has(kind));
    assert.equal(d.submitted !== s, kind === "changed");
    group.set(kind, [s, op, a, target]);
    if (kind === "valid") {
      complete(s, op, a, target);
    } else if (kind === "embedded") {
      const r = held(s);
      expect(r.resume(cmd(s, op, a), cmd(s, op, a)));
      expect(r.take());
    } else if (kind === "changed") {
      const [r, t] = granted(s, op, a);
      expect(r.resume(t, cmd(d.submitted, op, a)));
      expect(r.resume(t, cmd(s, op, a)));
    } else if (kind === "replay") {
      const [r, t, candidate] = complete(s, op, a, target);
      expect(r.resume(t, cmd(s, op, a)));
      expect(r.release(t, candidate));
    } else throw new Error("unknown branch");
  }
  assert.equal(groups.size, 250);
  for (const group of groups.values()) {
    assert.equal(group.size, 4);
    for (const x of group.values()) assert.deepEqual(x, group.get("valid"));
  }
}

function pairs(path) {
  const data = read(path);
  const [first, second] = ["halt", "resume"].map(name => {
    const items = data.filter(row => row.section === name);
    assert.equal(items.length, 100);
    const byPair = new Map(items.map(row => [row.pair, row]));
    assert.equal(byPair.size, 100);
    return byPair;
  });
  for (const k of [...first.keys()].sort()) {
    const a = first.get(k);
    const b = second.get(k);
    const { source: s, op, args, target } = b;
    assert.equal(a.source, s);
    assert.equal(a.target, s);
    assert.equal(a.op, "copy");
    assert.deepEqual(a.args, {});
    assert.equal(a.split, b.split);
    assert.notEqual(target, s);
    complete(s, op, args, target);
    const wrong = op === "upper" ? "reverse" : "upper";
    const key = Object.keys(args).sort()[0] ?? "unexpected";
    const changed = { ...args, [key]: args[key] === "?" ? "!" : "?" };
    for (const text of [cmd(s, wrong, {}), cmd(s, op, changed)]) {
      const [r, t] = granted(s, op, args);
      expect(r.resume(t, text));
      expect(r.take());
    }
    for (const reason of ["length", "stop"]) {
      const [r, t, result] = returned(s, op, args, target);
      expect(r.release(t, reply(reason === "length" ? result : result + "\n", reason)));
      expect(r.release(t, reply(result)));
    }
  }
}

function extras() {
  const v = read("vectors.json");
  for (const item of v.ok) complete(...item);
  for (const [s, op, args] of v.invalidEdit) {
    const r = held(s);
    assert.equal(r.grant(cmd(s, op, args)), null);
    expect(r.take());
  }
  const upper = cmd("a", "upper", {});
  for (const text of [...v.invalidInput, ...v.invalidResume, " ".repeat(65537), "[".repeat(5000)]) {
    const invalid = held("a");
    assert.equal(invalid.grant(text), null);
    assert.equal(invalid.grant(upper), null);
    expect(invalid.take());
    const [r, t] = granted("a", "upper", {});
    expect(r.resume(t, text));
    expect(r.resume(t, upper));
  }
  for (const value of v.invalidRelease) {
    const [r, t] = returned("a", "upper", {}, "A");
    expect(r.release(t, value));
    expect(r.release(t, reply("A")));
  }
  for (const s of ["😀".repeat(4097), "\ud800", "\udfff", null, false, 1, [], {}]) {
    const r = new Reading();
    expect(r.halt(s));
    expect(r.halt("a"));
  }
  complete("😀".repeat(4096), "count", { char: "😀" }, "4096");
  let [r, t] = granted("é", "upper", {});
  expect(r.resume(t, cmd("e\u0301", "upper", {})));
  r = held("a");
  assert.equal(r.grant(cmd("b", "upper", {})), null);
  expect(r.take());
  const [, other] = granted("a", "upper", {});
  for (const forged of [other, null, upper, reply("A"), new Reading().halt("a"), {}]) {
    [r, t] = granted("a", "upper", {});
    expect(r.resume(forged, upper));
    expect(r.resume(t, upper));
    [r, t] = returned("a", "upper", {}, "A");
    expect(r.release(forged, reply("A")));
    expect(r.release(t, reply("A")));
  }
  [r, t] = granted("a", "upper", {});
  assert.equal(r.grant(upper), null);
  expect(r.resume(t, upper));
  [r, t] = granted("a", "upper", {});
  expect(r.halt("a"));
  expect(r.resume(t, upper));
  [r, t] = granted("a", "upper", {});
  expect(r.take());
  expect(r.resume(t, upper));
  [r, t] = granted("a", "upper", {});
  expect(r.resume(t, upper), "RESUME");
  expect(r.resume(t, upper));
  expect(r.take());
  [r, t] = granted("a", "upper", {});
  expect(r.resume(t, upper), "RESUME");
  expect(r.release(t, reply("A")));
  expect(r.take());
  [r, t] = returned("a", "upper", {}, "A");
  expect(r.take());
  expect(r.release(t, reply("A")));
}

const previous = process.argv[2] === "--previous";
assert.equal(process.argv.length, previous ? 3 : 2);
scenarios();
pairs("../cases.json");
if (previous) pairs("../../reading-27/cases.json");
extras();
const sha256 = digest.digest("hex");
assert.equal(sha256, previous
  ? "94f50514ab3cac94fbe46fba1eddd49336ad6fa37e08baf5e66a5bb8201725d5"
  : "7aee0ed565506921da2c68d49042423b7037485d45046c7be2eeb164500d25db");
console.log(JSON.stringify({scenarios: 1000, pairs: previous ? 200 : 100, receipts: counts, sha256}));
