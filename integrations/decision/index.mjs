// Kirill Shebetov · model-dependent extraction. No fallback or external delivery.
import {createHash} from "node:crypto";
import {readFileSync} from "node:fs";
import {types} from "node:util";
import {run} from "../wasm/bridge.mjs";

const FIELDS = ["run", "file", "revision"];
const BOUNDS = Object.freeze({left: "[", right: "]"});
const DIGEST = "cbee3a8492f9ff14d5589c6f39bc6b0a7ec562c5504f0767c251f69d222e9d2f";
const halt = reason => Object.freeze({step: "HALT", output: null, reason});
const hex = text => Buffer.from(text, "utf8").toString("hex");

function moduleBytes() {
  try {
    const bytes = readFileSync(new URL("../wasm/beforeword.wasm", import.meta.url));
    if (bytes.length !== 2573 || createHash("sha256").update(bytes).digest("hex") !== DIGEST) return null;
    const module = new WebAssembly.Module(bytes);
    return WebAssembly.Module.imports(module).length === 0 ? module : null;
  } catch {
    return null;
  }
}
const wasm = moduleBytes();

// The archived host-extract policy is private to its route. Enforce the same
// record shapes here without issuing a local extraction ticket or calling take.
function field(obj, name) {
  const entry = Object.getOwnPropertyDescriptor(obj, name);
  if (!entry?.enumerable || !Object.hasOwn(entry, "value")) throw new TypeError();
  return entry.value;
}

function record(obj, keys) {
  if (obj === null || typeof obj !== "object" || types.isProxy(obj) || Array.isArray(obj)) return null;
  const proto = Object.getPrototypeOf(obj);
  if (proto !== Object.prototype && proto !== null) return null;
  if (Reflect.ownKeys(obj).length !== keys.length) return null;
  const data = Object.create(null);
  try {
    for (const key of keys) data[key] = field(obj, key);
  } catch {
    return null;
  }
  return data;
}

function single(list) {
  if (types.isProxy(list) || !Array.isArray(list) || Object.getPrototypeOf(list) !== Array.prototype ||
      list.length !== 1 || Reflect.ownKeys(list).length !== 2) return null;
  try {
    return record(field(list, "0"), [...FIELDS, "status", "coverage", "source"]);
  } catch {
    return null;
  }
}

function bounded(text) {
  if (typeof text !== "string" || text.length > 8192 || !text.isWellFormed()) return false;
  let n = 0;
  for (const _ of text) if (++n > 4096) return false;
  return true;
}

function validId(value) {
  return typeof value === "string" && value.length <= 512 && value.isWellFormed() &&
         value.trim().length !== 0 && Buffer.byteLength(value) <= 512;
}

function state(row, step, accepted, output) {
  return Array.isArray(row) && row.length === 3 && row[0] === step && row[1] === accepted && row[2] === output;
}

function release(held, receipt, draft) {
  const source = hex(held.source), candidate = hex(draft.text);
  const attempt = ["release", candidate, draft.finish];
  const {results} = run(wasm, {id: "decision", steps: [
    ["halt", source], ["grant", "extract", BOUNDS],
    ["resume", hex(receipt.source), "extract", BOUNDS], ["take"], attempt, attempt,
  ]});
  // No intermediate result leaves this call. Check the entire trace, including replay denial.
  const [first, granted, resumed, taken, accepted, repeat] = results;
  if (results.length !== 6 || !state(first, "HALT", true, source) || granted !== true ||
      !state(resumed, "RESUME", true, null) || !state(taken, "RETURN", true, candidate) ||
      !state(accepted, "RELEASE", true, candidate) || !state(repeat, "HALT", false, null)) return halt("core");
  return Object.freeze({step: "RELEASE", output: draft.text, reason: "exact"});
}

function evaluate(held, evidence) {
  const envelope = record(evidence, ["operator", "host", "draft", "decision"]);
  if (!envelope) return halt("input");
  if (envelope.operator === "veto") return halt("operator_veto");
  if (envelope.operator !== "allow") return halt("operator_invalid");
  const decision = record(envelope.decision, ["finish", "text"]);
  if (decision?.finish !== "stop" || (decision.text !== "HALT" && decision.text !== "RESUME"))
    return halt("decision_invalid");
  if (decision.text === "HALT") return halt("model_halt");
  const host = record(envelope.host, ["grant", "used", "receipts"]);
  if (host?.grant !== "active" || host.used !== false) return halt("grant");
  const receipt = single(host.receipts);
  if (receipt?.status !== "ok" || receipt.coverage !== "full") return halt("receipt");
  if (!FIELDS.every(key => receipt[key] === held.request[key])) return halt("provenance");
  if (receipt.source !== held.source) return halt("source");
  const draft = record(envelope.draft, ["finish", "text"]);
  if (draft?.finish !== "stop" || !bounded(draft.text)) return halt("draft_invalid");
  if (draft.text !== held.source.slice(held.left + 1, held.right)) return halt("draft_mismatch");
  return release(held, receipt, draft);
}

/** Hold this instance and its tickets inside one trusted application isolate. */
export function createDecisionHost() {
  const ready = arguments.length === 0 && wasm !== null;
  const issued = new Set(), active = new WeakMap(), spent = new WeakSet();

  function issue(input, policy) {
    if (!ready || arguments.length !== 2 || policy !== "model-extract-once" || issued.size >= 4096) return null;
    try {
      const original = record(input, ["source", "request"]);
      if (!original || !bounded(original.source)) return null;
      const request = record(original.request, FIELDS);
      if (!request || !FIELDS.every(k => validId(request[k]))) return null;
      const source = original.source, left = source.indexOf("["), right = source.indexOf("]");
      if (left < 0 || left >= right || left !== source.lastIndexOf("[") || right !== source.lastIndexOf("]"))
        return null;
      const key = FIELDS.map(k => request[k].length + ":" + request[k]).join("");
      if (issued.has(key)) return null;
      const ticket = Object.freeze(Object.create(null));
      issued.add(key);
      active.set(ticket, Object.freeze({source, request: Object.freeze(request), left, right}));
      return ticket;
    } catch {
      return null;
    }
  }

  function take(ticket, evidence) {
    const held = active.get(ticket);
    if (!held) return halt(spent.has(ticket) ? "repeat" : "ticket");
    // Consume before touching caller data. A rejected first attempt is final.
    active.delete(ticket);
    spent.add(ticket);
    if (arguments.length !== 2) return halt("input");
    try {
      return evaluate(held, evidence);
    } catch {
      return halt("core");
    }
  }

  function cancel(ticket) {
    if (!active.delete(ticket)) return false;
    spent.add(ticket);
    return arguments.length === 1;
  }

  return Object.freeze({issue, take, cancel});
}
