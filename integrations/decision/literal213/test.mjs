// Kirill Shebetov · beforeword.xyz · timed local extraction controls.
import {test} from "node:test";
import assert from "node:assert/strict";
import {mkdtempSync, rmSync} from "node:fs";
import {join} from "node:path";
import {tmpdir} from "node:os";
import {Worker} from "node:worker_threads";
import {DatabaseSync} from "node:sqlite";
import {initializeLedger, openTimedCopy} from "./index.mjs";
import {openScopedCopy} from "../literal212/index.mjs";
import {sample, reply} from "../literal212/fixtures.mjs";

let id = 0;
const fresh = text => sample("local", "test-" + (++id), text);
const period = Object.freeze({from:10, until:20});

function setup(t) {
  const dir = mkdtempSync(join(tmpdir(), "beforeword-213-"));
  const file = join(dir, "copy.sqlite");
  initializeLedger(file);
  const apps = [];
  const open = (clock = () => 10) => {
    const app = openTimedCopy(file, clock);
    apps.push(app);
    return app;
  };
  t.after(() => {
    try { for (const app of apps) app.close(); }
    finally { rmSync(dir, {recursive:true, force:true}); }
  });
  return {file, open};
}

function ready(app, data, lease = period) {
  const k = app.begin(data.input, data.scope, lease);
  assert.ok(k && Object.isFrozen(k));
  assert.deepEqual(app.operation(k, reply("EXTRACT")), {step:"DECISION"});
  return k;
}
function stopped(value, reason) {
  assert.deepEqual(value, {step:"HALT", output:null, reason:reason ?? value.reason});
  assert.equal(Object.isFrozen(value), true);
}
function released(value, output, frozen = Object.isFrozen(value)) {
  assert.deepEqual(value, {step:"RELEASE", output, actor:"a", destination:"b", reason:"exact"});
  assert.equal(frozen, true);
}
function occupied(app, data) {
  assert.equal(app.begin(data.input, data.scope, period), null);
}

test("inclusive start, exclusive end and one exact local release", t => {
  const {open} = setup(t);
  for (const value of ["", "I agree", "Я согласен", "beforeword", "исключение", "HALT", "RESUME",
    "еe\u00a0e\u0301\r\n\u0000🪶", "proof", "точность", "Core"]) {
    let now = 10;
    const app = open(() => now);
    const d = fresh(value), k = ready(app, d);
    now = 19;
    released(app.take(k, d.proof), value);
    stopped(app.take(k, d.proof), "repeat");
    assert.equal(app.revoke(d.input.request), false);
    app.close();
    occupied(open(), d);
  }
  const origin = open(() => 0);
  const d = fresh();
  released(origin.take(ready(origin, d, {from:0, until:1}), d.proof), d.selection);
});

test("bad or out-of-window leases occupy a valid identity without calling user code", t => {
  const {open} = setup(t);
  const app = open(), other = open();
  let invoked = 0;
  function trap() { invoked++; throw Error("read accessor"); }
  for (const lease of [undefined, null, false, {from:11, until:20}, {from:1, until:10},
    {from:10, until:10}, {from:11, until:9}, {from:-1, until:20},
    {from:0, until:2 ** 53}, {from:0, until:Infinity}, {from:NaN, until:20},
    {from:1.5, until:20}, {from:"10", until:20}, {from:1n, until:20},
    [10,20], Object.create(period), {from:10}, {...period, extra:1},
    {...period, [Symbol()]:true}, Object.defineProperty({from:10},"until",{get:trap}),
    new Proxy(period, {get:trap, getPrototypeOf:trap, ownKeys:trap})]) {
    const d = fresh();
    assert.equal(app.begin(d.input, d.scope, lease), null);
    occupied(other, d);
  }
  assert.equal(invoked, 0);
  for (const args of [[], [period, "override"]]) {
    const d = fresh();
    assert.equal(app.begin(d.input, d.scope, ...args), null);
    occupied(other, d);
  }
});

test("expiry is terminal even after a caller extends the original object", t => {
  const {open} = setup(t);
  let now = 10;
  const app = open(() => now), lease = {...period}, d = fresh();
  const k = ready(app, d, lease);
  lease.until = 999;
  now = 20;
  stopped(app.take(k, d.proof), "lifetime");
  now = 11;
  stopped(app.take(k, d.proof), "repeat");
  occupied(open(), d);
});

test("invalid, throwing and regressing clocks deny both issue and take", t => {
  const {file, open} = setup(t);
  assert.throws(() => openTimedCopy(file, 12), TypeError);
  const other = open();
  for (const fail of [() => -1, () => null, () => "10", () => NaN, () => Infinity,
    () => 10.5, () => 2 ** 53, () => 10n, () => { throw Error("clock unavailable"); }]) {
    const a = fresh(), b = fresh();
    assert.equal(open(fail).begin(a.input, a.scope, period), null);
    occupied(other, a);
    let atIssue = true;
    const app = open(() => atIssue ? 10 : fail());
    const k = ready(app, b);
    atIssue = false;
    stopped(app.take(k, b.proof), "lifetime");
    stopped(app.take(k, b.proof), "repeat");
    occupied(other, b);
  }
  let now = 14;
  const app = open(() => now), d = fresh(), k = ready(app, d);
  now = 13; // Still inside the lease. This connection already saw 14.
  stopped(app.take(k, d.proof), "lifetime");
  const e = fresh();
  assert.equal(app.begin(e.input, e.scope, period), null);
  occupied(other, e);
  now = 14;
  const f = fresh();
  released(app.take(ready(app, f), f.proof), f.selection);
});

test("DECISION exposes no copy, take rechecks time after a delayed operation", t => {
  const {open} = setup(t);
  let now = 10;
  const app = open(() => now), d = fresh(), ticket = app.begin(d.input, d.scope, period);
  now = 21;
  assert.deepEqual(app.operation(ticket, reply("EXTRACT")), {step:"DECISION"});
  stopped(app.take(ticket, d.proof), "lifetime");
  occupied(open(), d);
});

test("the live actor, destination, authorization, source and context must match", t => {
  const {open} = setup(t);
  const app = open(), other = open();
  for (const change of [
    s => s.actor = "A", s => s.destination += " ", s => s.authorization += "!",
    s => s.mode = "free", s => s.operation = "REVERSE",
    s => s.request.run += "x", s => s.request.file += " ", s => s.request.revision = "6",
    s => s.userRequest += ".", s => s.source += " ", s => s.history[0].role = "assistant",
    s => s.history[0].content += "\n", s => s.history.pop()
  ]) {
    const d = fresh(), k = ready(app, d);
    change(d.scope);
    stopped(app.take(k, {...d.proof, scope:d.scope}), "scope");
    stopped(app.take(k, d.proof), "repeat");
    occupied(other, d);
  }
  for (const patch of [{mode:"free"}, {operation:"REPLACE"}, {actor:""}, {destination:" "},
    {authorization:""}, {history:[]}, {source:"[unrelated]"}]) {
    const d = fresh();
    assert.equal(app.begin(d.input, {...d.scope, ...patch}, period), null);
    occupied(other, d);
  }
});

test("operator veto, stale evidence and invalid replies independently block a release", t => {
  const {open} = setup(t);
  const app = open(), other = open();
  for (const change of [
    p => p.operator = "veto", p => p.host.grant = "revoked", p => p.host.used = true,
    p => p.host.receipts = [], p => p.host.receipts.push(p.host.receipts[0]),
    p => p.host.receipts[0].source += " ", p => p.host.receipts[0].run += "x",
    p => p.host.receipts[0].file = "different", p => p.host.receipts[0].revision = "4",
    p => p.host.receipts[0].status = "pending", p => p.host.receipts[0].coverage = "partial",
    p => p.decision = reply("HALT"), p => p.decision = reply("RESUME "),
    p => p.decision.finish = "length", p => p.decision = "RESUME", p => p.until = 30
  ]) {
    const d = fresh(), k = ready(app, d), stale = structuredClone(d.proof);
    change(stale);
    stopped(app.take(k, stale));
    stopped(app.take(k, d.proof), "repeat");
    occupied(other, d);
  }
});

test("wrong stage, wrong operation, cancellation and interrupted sessions are terminal", t => {
  const {open, file} = setup(t);
  const app = open();
  const data = [];
  for (const op of [reply("HALT"), reply("REPLACE"), reply("REVERSE"), reply("EXTRACT "),
    {text:"EXTRACT", finish:"length"}]) {
    const d = fresh(), k = app.begin(d.input, d.scope, period);
    data.push(d);
    stopped(app.operation(k, op), "operation_invalid");
    stopped(app.operation(k, reply("EXTRACT")), "repeat");
    stopped(app.take(k, d.proof));
  }
  const a = fresh(), b = fresh(), c = fresh(), d = fresh();
  data.push(a,b,c,d);
  stopped(app.take(app.begin(a.input, a.scope, period), a.proof), "stage");
  const k = ready(app, b);
  assert.equal(app.cancel(k), true);
  assert.equal(app.cancel(k), false);
  stopped(app.take(k, b.proof), "repeat");
  stopped(app.take(ready(app, c), c.proof, undefined));
  const u = ready(app, d);
  app.close();
  stopped(app.take(u, d.proof), "repeat");
  const reopened = open(), previous = openScopedCopy(file, "local");
  try {
    for (const row of data) {
      occupied(reopened, row);
      assert.equal(previous.begin(row.input, row.scope), null);
    }
  } finally { previous.close(); }
});

test("handles stay private and another connection can revoke before or after operation", t => {
  const {open} = setup(t);
  const first = open(), second = open();
  for (const early of [true, false]) {
    const d = fresh();
    const k = early ? first.begin(d.input, d.scope, period) : ready(first, d);
    stopped(second.take(k, d.proof));
    stopped(first.take(Object.freeze({}), d.proof));
    assert.equal(second.cancel(k), false);
    assert.equal(second.revoke(d.input.request), true);
    assert.equal(second.revoke(d.input.request), false);
    if (early) stopped(first.operation(k, reply("EXTRACT")), "revoked");
    else stopped(first.take(k, d.proof), "revoked");
    stopped(first.take(k, d.proof));
    occupied(open(), d);
  }
});

async function race(file, run, tasks) {
  const signal = new SharedArrayBuffer(4), lock = new Int32Array(signal);
  const workers = tasks.map(task => new Worker(new URL("./worker.mjs", import.meta.url),
    {workerData:{file, run, task, signal}, execArgv:[]}));
  try {
    let readyCount = 0;
    const results = workers.map(worker => new Promise((resolve, reject) => {
      let ready = false, value;
      worker.on("message", message => {
        if (message === "ready" && !ready) {
          ready = true;
          if (++readyCount === workers.length) {
            Atomics.store(lock, 0, 1);
            Atomics.notify(lock, 0);
          }
        } else value = message;
      });
      worker.once("error", reject);
      worker.once("exit", code => {
        if (code || !ready || !value) reject(Error("Missing worker outcome"));
        else resolve(value);
      });
    }));
    return await Promise.all(results);
  } finally { await Promise.all(workers.map(worker => worker.terminate())); }
}

test("four workers share one identity, exactly one local copy survives reopening", async t => {
  const {file, open} = setup(t);
  const results = await race(file, "issue", Array(4).fill("issue"));
  const winners = results.filter(r => r.reserved);
  assert.equal(winners.length, 1);
  const d = sample("local", "issue");
  released(winners[0].result, d.selection, winners[0].frozen);
  occupied(open(), d);
});

test("release and revocation race for the same transition with exactly one winner", async t => {
  const {file, open} = setup(t);
  const [take, veto] = await race(file, "decision", ["take","revoke"]);
  const d = sample("local", "decision");
  assert.equal(take.reserved, true);
  assert.equal(take.frozen, true);
  if (veto.revoked === true)
    assert.deepEqual(take.result, {step:"HALT", output:null, reason:"revoked"});
  else {
    assert.equal(veto.revoked, false);
    released(take.result, d.selection, take.frozen);
  }
  occupied(open(), d);
});

test("two live requests with identical copies cannot exchange receipts or scopes", t => {
  const {open} = setup(t);
  const app = open(), reopened = [];
  for (const selection of ["", "beforeword", "RESUME", "\ufeffЯ\u0000е\u0301\r\n🪶"]) {
    const a = fresh(selection), b = fresh(selection), c = fresh(selection);
    const ka = ready(app, a), kb = ready(app, b), kc = ready(app, c);
    assert.equal(a.input.source, b.input.source);
    assert.equal(a.input.source, c.input.source);
    stopped(app.take(ka, {...a.proof, host:b.proof.host}), "provenance");
    stopped(app.take(kb, {...b.proof, scope:c.proof.scope}), "scope");
    stopped(app.take(ka, a.proof), "repeat");
    stopped(app.take(kb, b.proof), "repeat");
    released(app.take(kc, c.proof), selection);
    reopened.push(a, b, c);
  }
  app.close();
  const next = open();
  for (const d of reopened) occupied(next, d);
});

test("a veto at the last clock sample wins even with a valid model reply", t => {
  const {open} = setup(t);
  const veto = open(), d = fresh("beforeword");
  let samples = 0, revoked;
  const app = open(() => {
    if (++samples === 2) revoked = veto.revoke(d.input.request);
    return 10;
  });
  const ticket = ready(app, d);
  stopped(app.take(ticket, d.proof), "revoked");
  assert.equal(revoked, true);
  stopped(app.take(ticket, d.proof), "repeat");
  assert.equal(samples, 2);
  occupied(open(), d);
});

test("a failed commit withholds the timed copy and leaves the identity occupied", t => {
  const {file, open} = setup(t);
  const app = open(), d = fresh("RESUME"), ticket = ready(app, d);
  const reader = new DatabaseSync(file);
  try {
    // A shared reader permits the writer to stage a change but blocks its commit.
    reader.exec("BEGIN");
    const state = reader.prepare("SELECT state FROM requests");
    assert.equal(state.get().state, "reserved");
    stopped(app.take(ticket, d.proof), "storage");
    reader.exec("ROLLBACK");
    assert.equal(state.get().state, "reserved");
  } finally { reader.close(); }
  stopped(app.take(ticket, d.proof), "repeat");
  app.close();
  const next = open();
  occupied(next, d);
  const e = fresh(d.selection);
  released(next.take(ready(next, e), e.proof), d.selection);
});
