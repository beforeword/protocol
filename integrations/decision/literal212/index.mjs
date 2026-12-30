// Kirill Shebetov · beforeword.xyz · local, one-use EXTRACT with a live scope.
import {types} from "node:util";
import {openLiteralHost} from "../literal211/index.mjs";
export {initializeLedger} from "../literal211/index.mjs";

const freeze = Object.freeze;
const halt = reason => freeze({step:"HALT", output:null, reason});
const original = ["request","source","userRequest","history"];
const audience = ["actor","destination","authorization"];
const fields = [...original,...audience,"mode","operation"];
const identity = ["run","file","revision"];
const same = (a,b,keys) => keys.every(key => a[key] === b[key]);
const text = s => typeof s === "string" && s.isWellFormed();
const id = s => text(s) && s.length <= 512 && s.trim() !== "" &&
                 Buffer.byteLength(s) <= 512 && !/[\u0000-\u001f\u007f]/u.test(s);

function own(value,key) {
  const entry = Object.getOwnPropertyDescriptor(value,key);
  if (!entry?.enumerable || !Object.hasOwn(entry,"value")) throw new TypeError();
  return entry.value;
}

// Copy data fields only. Never call a caller's getters, iterators or coercions.
function record(value,keys) {
  if (!value || typeof value !== "object" || types.isProxy(value) ||
      Array.isArray(value) || ![Object.prototype,null].includes(Object.getPrototypeOf(value)) ||
      Reflect.ownKeys(value).length !== keys.length) throw new TypeError();
  const data = Object.create(null);
  for (const key of keys) data[key] = own(value,key);
  return data;
}

function snapshot(value,keys) {
  const out = record(value,keys);
  out.request = record(out.request,identity);
  const src = out.history;
  if (types.isProxy(src) || !Array.isArray(src) || Object.getPrototypeOf(src) !== Array.prototype ||
      Reflect.ownKeys(src).length !== src.length + 1) throw new TypeError();
  out.history = [];
  for (let i=0;i<src.length;i++) {
    const row = record(own(src,String(i)),["role","content"]);
    if ((row.role !== "user" && row.role !== "assistant") || !text(row.content)) throw new TypeError();
    out.history.push(row);
  }
  return out;
}

function matches(a,b) {
  return same(a,b,["source","userRequest"]) && same(a.request,b.request,identity) &&
    a.history.length === b.history.length &&
    a.history.every((item,i)=>same(item,b.history[i],["role","content"]));
}

/** Scope originates in an authenticated application, never in generated text. */
export function openScopedCopy(file,mode) {
  if (arguments.length !== 2) throw new TypeError("Expected ledger path and mode");
  const app = openLiteralHost(file,mode);
  const spent = new WeakSet();
  let entries = new WeakMap(), closed = false;

  function begin(input,grant) {
    if (closed) return null;
    let held, valid = false;
    try {
      held = snapshot(grant,fields);
      valid = arguments.length === 2 && held.mode === mode && held.operation === "EXTRACT" &&
        audience.every(key=>id(held[key])) && matches(held,snapshot(input,original));
    } catch { /* A parseable request identity must still be occupied on denial. */ }
    // Use the unmodified input so literal211 also enforces all its original checks.
    const ticket = app.begin(input,valid ? "EXTRACT" : null);
    if (!ticket) return null;
    const handle = freeze(Object.create(null));
    entries.set(handle,{ticket,held,stage:"operation"});
    return handle;
  }

  function advance(handle,method,arity,value) {
    const state = entries.get(handle);
    if (!state) return halt(spent.has(handle) ? "repeat" : closed ? "storage" : "ticket");
    entries.delete(handle);
    const {ticket,held} = state;
    try {
      if (arity !== 2) return halt("input");
      if (method !== state.stage) return halt("stage");
      if (method !== "take") {
        const next = app[method](ticket,value);
        if (next.step === "HALT") return next;
        state.stage = next.step === "DRAFT" ? "draft" : "take";
        entries.set(handle,state);
        return next;
      }
      let proof, live;
      try {
        proof = record(value,["scope","operator","host","decision"]);
        live = snapshot(proof.scope,fields);
      } catch { return halt("input"); }
      if (!same(held,live,[...audience,"mode","operation"]) || !matches(held,live))
        return halt("scope");
      // Scope equality is necessary only. The inner host independently checks
      // the actual receipt, selection, operator veto, WASM result and SQL commit.
      const result = app.take(ticket,{
        source:live.source, operator:proof.operator, host:proof.host, decision:proof.decision
      });
      if (result.step !== "RELEASE") return result;
      return freeze({...result,actor:held.actor,destination:held.destination});
    } catch { return halt("storage"); }
    finally {
      if (!entries.has(handle)) {
        spent.add(handle);
        app.cancel(ticket);
      }
    }
  }

  function cancel(handle) {
    const state = entries.get(handle);
    if (!state) return false;
    entries.delete(handle);
    spent.add(handle);
    return app.cancel(state.ticket) && arguments.length === 1;
  }

  function close() {
    closed = true;
    entries = new WeakMap();
    app.close();
  }

  return freeze({
    mode,begin,
    operation(ticket,reply) { return advance(ticket,"operation",arguments.length,reply); },
    draft(ticket,reply) { return advance(ticket,"draft",arguments.length,reply); },
    take(ticket,proof) { return advance(ticket,"take",arguments.length,proof); },
    cancel,revoke:app.revoke,close
  });
}
