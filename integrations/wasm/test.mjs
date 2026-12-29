// Local byte-level regression checks. Expected results do not depend on Core.
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {run} from "./bridge.mjs";

const fixture = path => readFileSync(new URL(path, import.meta.url));
const module = new WebAssembly.Module(fixture("./beforeword.wasm"));
assert.deepEqual(WebAssembly.Module.imports(module), []);
assert.deepEqual(WebAssembly.Module.exports(module).map(x => x.name).sort(),
  ["cell", "cells", "io", "memory", "size", "step"]);
const fresh = () => new WebAssembly.Instance(module, {}).exports;
const hex = text => Buffer.from(text, "utf8").toString("hex");
const trace = (...steps) => run(module, {id: "local", steps}).results;
const denied = ["HALT", false, null];
const raw = fresh();
assert.equal(raw.memory.buffer.byteLength, 196608);
assert.throws(() => raw.memory.grow(1), RangeError);
assert.equal(raw.size(), -1);
assert.equal(raw.cell(0, 0), -1);
assert.equal(raw.step(1, 2147483647, 0, -1, -1), 0);
assert.equal(raw.step(1, 0, 0, -1, -1), 0);
assert.equal(raw.step(7, 0, 1, -1, -1), 7);
assert.equal(raw.cells(), 0);
assert.equal(raw.step(2, 0, 1, -1, -1), 0);
for (const cp of [-2, 0xd800, 0xdfff, 0x110000, 0x7fffffff]) {
  const a = fresh();
  assert.equal(a.step(1, 0, 0, -1, -1), 1);
  assert.equal(a.step(2, 0, 4, cp, -1), 0);
  assert.equal(a.step(2, 0, 1, -1, -1), 0);
}

for (const invalid of ["80", "c0af", "c1bf", "c2", "e08080", "e282", "eda080", "edbfbf",
  "f0808080", "f0908081ff", "f4908080", "f5808080", "e228a1", "00".repeat(4097),
  "f48fbfbf".repeat(4097), "f48fbfbf".repeat(4099)]) {
  assert.deepEqual(trace(["halt", invalid], ["grant", "upper"], ["take"]), [denied, false, denied]);
}

const input = hex("beforeword");
for (const bad of [["upper", {extra: "x"}], ["count", {char: "\ud800"}], ["extract", {left: "e", right: "r"}],
  ["count", {char: "ab"}], ["replace", {old: "x"}], ["__proto__", {}], ["reverse", null]]) {
  assert.deepEqual(trace(["halt", input], ["grant", ...bad], ["grant", "upper"]).slice(1), [false, false]);
}
const grant = ["grant", "upper"];
const intro = [["halt", input], grant, ["resume", input, "upper"], ["take"]];
const release = ["release", hex("BEFOREWORD"), "stop"];
assert.deepEqual(trace(...intro, ["release", input, "stop"], release).slice(-2), [denied, denied]);
assert.deepEqual(trace(...intro, ["renew", "upper"], release).slice(-2), [true, denied]);
assert.deepEqual(trace(...intro, release, release, ["renew", "upper"]).slice(-2), [denied, false]);
const inert = ["record", hex("RESUME"), "metadata"];
assert.deepEqual(trace(intro[0], grant, inert, intro[2], intro[3], inert, release).at(-1),
  ["RELEASE", true, hex("BEFOREWORD")]);

// Generate known outputs independently, including all UTF-8 widths and both size limits.
const maximum = String.fromCodePoint(0x10ffff);
const width = [0, 1, 13, 10, 0x7f, 0x80, 0x7ff, 0x800, 0xd7ff, 0xe000, 0xffff, 0x10000,
  0x200d, 0x2067, 0xfeff, 0x10ffff, 0x301, 0x1f469, 0x1f4bb, 0x61, 0x5a].map(x => String.fromCodePoint(x));
let examples = 0;
function check(text, op, args, expected) {
  const original = hex(text), result = hex(expected);
  assert.deepEqual(trace(["halt", original], ["grant", op, args], ["resume", original, op, args],
                         ["take"], ["release", result, "stop"], ["release", result, "stop"]),
    [["HALT", true, original], true, ["RESUME", true, null], ["RETURN", true, result],
     ["RELEASE", true, result], denied]);
  examples++;
}
check(maximum.repeat(4096), "wrap", {left: maximum, right: maximum}, maximum.repeat(4098));
check("x".repeat(4096), "count", {char: "x"}, "4096");
check("x".repeat(4096), "replace", {old: "x", new: maximum}, maximum.repeat(4096));
for (let n = 0; n <= 48; n++) {
  const text = Array.from({length: n}, (_, i) => width[(i * 5 + n) % width.length]).join("");
  const a = width[n % width.length], b = width[(n + 2) % width.length];
  check(text, "upper", {}, text.replace(/[a-z]/g, c => c.toUpperCase()));
  check(text, "reverse", {}, Array.from(text).reverse().join(""));
  check(text, "replace", {old: a, new: b}, text.split(a).join(b));
  check(text, "count", {char: a}, String(Array.from(text).filter(c => c === a).length));
  check(text, "wrap", {left: a, right: b}, a + text + b);
  check("x[" + text + "]y", "extract", {left: "[", right: "]"}, text);
}
console.log("PASS fixed memory, no imports, scalar boundaries, invalid inputs and one-use transitions");
console.log("PASS", examples, "generated edit sessions");

if (process.argv.includes("--interop")) {
  const rows = name => fixture("../interop/" + name + ".jsonl").toString("utf8").trimEnd().split("\n").map(JSON.parse);
  const inputRows = rows("inputs"), expectedRows = rows("expected");
  assert.equal(inputRows.length, 1706);
  assert.equal(expectedRows.length, inputRows.length);
  let steps = 0;
  for (const [i, row] of inputRows.entries()) {
    assert.deepEqual(run(module, row), expectedRows[i], "Mismatch in " + row.id);
    steps += row.steps.length;
  }
  assert.equal(steps, 8068);
  console.log("PASS", inputRows.length, "interop rows,", steps, "steps");
}
