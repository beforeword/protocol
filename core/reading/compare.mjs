// Exercise package exports. This runner also works when copied into an empty consumer.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { isRecordMap, restore } from "beforeword-transform/record";
import { openText } from "beforeword-transform";
import { ByteReading, recordInput } from "beforeword-transform/reading";

const bytes = text => new TextEncoder().encode(text);
const unpack = value => typeof value === "string" ? Uint8Array.from(Buffer.from(value, "hex")) : value;
assert.equal(openText("beforeword").record.source, "beforeword");
const input = JSON.parse(readFileSync(0, "utf8"));
function checkFlags(value) {
  assert(Object.isFrozen(value));
  assert.equal(value.status, "RECORD_ONLY");
  assert.equal(value.authority, "NONE");
  assert.equal(value.finalMeaningAllowed, false);
  assert.equal(value.encoding, "UTF-8");
}

function trial(steps) {
  const reader = new ByteReading();
  return steps.map(([method, ...args]) => {
    if (["halt", "resume", "release", "record"].includes(method) && args.length) args[0] = unpack(args[0]);
    if (method === "record") {
      const value = recordInput(...args);
      checkFlags(value);
      assert(isRecordMap(value.record));
      assert.deepEqual(restore(value.record), args[0]);
      return value;
    }
    const out = reader[method](...args);
    if (method === "grant" || method === "renew") {
      assert.equal(typeof out, "boolean");
      return out;
    }
    checkFlags(out);
    if (out.output === null) assert.equal(out.record, null);
    else {
      assert(isRecordMap(out.record));
      assert(Object.isFrozen(out.record));
      assert.deepEqual(restore(out.record), out.output);
    }
    return [out.step, out.accepted, out.output === null ? null : Buffer.from(out.output).toString("hex")];
  });
}

assert.throws(() => recordInput(bytes("beforeword"), "grant"));
assert.throws(() => recordInput(Uint8Array.of(0xff)));
const s = bytes("[beforeword]"), args = { left: "[", right: "]" };
const other = new ByteReading();
const authorized = new ByteReading();
const original = authorized.halt(s);
other.halt(s);
s.fill(0);
original.output.fill(0);
assert(authorized.grant("extract", args));
args.right = "!";
const proposal = { right: "]", left: "[" };
assert(!other.resume(bytes("[beforeword]"), "extract", proposal).accepted);
assert(authorized.resume(bytes("[beforeword]"), "extract", proposal).accepted);
assert.equal(authorized.take().record.source, "beforeword");
assert(authorized.renew("count", { char: "[" }));
assert(authorized.resume(bytes("[beforeword]"), "count", { char: "[" }).accepted);
assert.equal(authorized.take().record.source, "1");
assert(!authorized.release(bytes("beforeword"), "stop").accepted);
assert(!authorized.release(bytes("1"), "stop").accepted);

// Calls on one JavaScript instance are synchronous. Schedule competing clients
// in one event loop. This is distinct from the Python thread test.
for (const method of ["resume", "take", "release"]) {
  const r = new ByteReading();
  assert(r.halt(bytes("a")).accepted);
  assert(r.grant("upper"));
  if (method !== "resume") assert(r.resume(bytes("a"), "upper").accepted);
  if (method === "release") assert(r.take().accepted);
  const call = () => method === "resume" ? r.resume(bytes("a"), "upper") :
    method === "take" ? r.take() : r.release(bytes("A"), "stop");
  const receipts = await Promise.all(Array.from({length: 64}, () => Promise.resolve().then(call)));
  assert.equal(receipts.filter(x => x.accepted).length, 1);
}
process.stdout.write(JSON.stringify(input.map(trial)));
