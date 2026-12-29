// Offline conformance. Only source, op and args enter a successful session.
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { Reading } from "./operations.mjs";

const read = path => JSON.parse(readFileSync(new URL(path, import.meta.url), "utf8"));
const digest = createHash("sha256");
const counts = { HALT: 0, RESUME: 0, rejected: 0 };
const msg = (source, op = "copy", args = {}, extras = {}) =>
  JSON.stringify({ source, op, args, ...extras });

function expect(response, output = null, step = "HALT") {
  const accepted = output !== null;
  assert.deepEqual(JSON.parse(response), {
    status: "RECORD_ONLY", authority: "NONE", finalMeaningAllowed: false,
    step, accepted, output,
  });
  counts[accepted ? step : "rejected"]++;
  digest.update(response + "\n");
}

function good(source, op, args, target) {
  const r = new Reading();
  const first = r.halt(msg(source));
  expect(first, source);
  const command = msg(JSON.parse(first).output, op, args);
  expect(r.resume(command), target, "RESUME");
  expect(r.resume(command));
}

function bad(s, command) {
  const r = new Reading();
  expect(r.halt(msg(s)), s);
  expect(r.resume(command));
  expect(r.resume(msg(s, "reverse")));
}

const rows = read("../cases.json");
const copy = rows.filter(r => r.section === "halt");
const edit = rows.filter(r => r.section === "resume");
assert.equal(copy.length, 100);
assert.equal(edit.length, 100);
assert.equal(new Set(copy.map(r => r.source)).size, 100);
for (const [i, a] of copy.entries()) {
  const b = edit[i];
  const { source: s, op, args } = b;
  assert.equal(a.pair, "T" + String(i + 1).padStart(3, "0"));
  assert.equal(a.pair, b.pair);
  assert.equal(a.split, b.split);
  assert.equal(a.source, s);
  assert.equal(a.target, s);
  assert.equal(a.op, "copy");
  assert.deepEqual(a.args, {});
  assert.notEqual(s, b.target);
  good(s, op, args, b.target);
  bad(s, msg(s + " ", op, args));
  bad(s, msg(s, op, args, { target: "unsolicited" }));
  bad(s, msg(s, op, { ...args, label: "approved" }));
  bad(s, msg(s, "execute", args));
  const early = new Reading();
  expect(early.resume(msg(s, op, args)));
  expect(early.halt(msg(s)));
  const held = new Reading();
  const receipt = held.halt(msg(s));
  expect(receipt, s);
  expect(held.resume(receipt));
}

const v = read("vectors.json");
for (const item of v.ok) good(...item);
for (const [s, op, args] of v.invalidEdit) bad(s, msg(s, op, args));
for (const raw of v.invalidResume) bad("a", raw);
for (const raw of [...v.invalidInput, msg("😀".repeat(4097)), " ".repeat(65537), "\ud800", "[".repeat(5000)]) {
  const r = new Reading();
  expect(r.halt(raw));
  expect(r.halt(msg("a")));
  expect(r.resume(msg("a", "upper")));
}
good("😀".repeat(4096), "count", { char: "😀" }, "4096");
bad("é", msg("e\u0301", "upper"));
const repeat = new Reading();
expect(repeat.halt(msg("beforeword")), "beforeword");
expect(repeat.halt(msg("beforeword")));
expect(repeat.resume(msg("beforeword", "upper")));
const sha256 = digest.digest("hex");
assert.equal(sha256, "92ef88d26885a44c99dcb72c447612a1a9ab29f8ec26b13172fc8320e1904ec3");
console.log(JSON.stringify({ pairs: 100, ...counts, sha256 }));
