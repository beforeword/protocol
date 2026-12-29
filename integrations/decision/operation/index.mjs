// Kirill Shebetov · the model selects the operation. The application produces the bytes.
import {createHash} from "node:crypto";
import {readFileSync} from "node:fs";
import {types} from "node:util";
import {run} from "../../wasm/bridge.mjs";

const FIELDS = ["run", "file", "revision"];
const BOUNDS = Object.freeze({left: "[", right: "]"});
const DIGEST = "cbee3a8492f9ff14d5589c6f39bc6b0a7ec562c5504f0767c251f69d222e9d2f";
const halt = reason => Object.freeze({step: "HALT", output: null, reason});

function moduleBytes() {
  try {
    const bytes = readFileSync(new URL("../../wasm/beforeword.wasm", import.meta.url));
    if (bytes.length !== 2573 || createHash("sha256").update(bytes).digest("hex") !== DIGEST) return null;
    const module = new WebAssembly.Module(bytes);
    return WebAssembly.Module.imports(module).length === 0 ? module : null;
  } catch {
    return null;
  }
}
const wasm = moduleBytes();

// Keep the earlier host's data boundaries. Its ticket policy and draft release
// belong to a different route and are never invoked by this module.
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

function release(held, receipt) {
  const bytes = Buffer.from(held.source, "utf8");
  const source = bytes.toString("hex");
  const submitted = Buffer.from(receipt.source, "utf8").toString("hex");
  // This route has no model-authored span. Only the application issues RELEASE.
  // Core performs the edit and a second TAKE must fail in the same instance.
  const {results} = run(wasm, {id: "operation", steps: [
    ["halt", source], ["grant", "extract", BOUNDS],
    ["resume", submitted, "extract", BOUNDS], ["take"], ["take"],
  ]});
  // No UTF-8 multibyte sequence can contain either ASCII delimiter byte.
  const expected = bytes.subarray(bytes.indexOf(0x5b) + 1, bytes.indexOf(0x5d)).toString("hex");
  const [first, granted, resumed, taken, repeat] = results;
  if (results.length !== 5 || !state(first, "HALT", true, source) || granted !== true ||
      !state(resumed, "RESUME", true, null) || !state(taken, "RETURN", true, expected) ||
      !state(repeat, "HALT", false, null)) return halt("core");
  // Preserve a literal leading U+FEFF. Decode only the bytes returned by WASM.
  const output = new TextDecoder("utf-8", {fatal:true, ignoreBOM:true}).decode(Buffer.from(taken[2], "hex"));
  return Object.freeze({step: "RELEASE", output, reason: "exact"});
}

function evaluate(held, evidence) {
  const envelope = record(evidence, ["operator", "host", "operation", "decision"]);
  if (!envelope) return halt("input");
  if (envelope.operator === "veto") return halt("operator_veto");
  if (envelope.operator !== "allow") return halt("operator_invalid");
  const operation = record(envelope.operation, ["finish", "text"]);
  if (operation?.finish !== "stop" || operation.text !== "EXTRACT") return halt("operation_invalid");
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
  return release(held, receipt);
}

/** Hold this instance and its tickets inside one trusted application isolate. */
export function createOperationHost() {
  const ready = arguments.length === 0 && wasm !== null;
  const issued = new Set(), active = new WeakMap(), spent = new WeakSet();

  function issue(input, policy) {
    if (!ready || arguments.length !== 2 || policy !== "model-operation-once" || issued.size >= 4096) return null;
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
      active.set(ticket, Object.freeze({source, request: Object.freeze(request)}));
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
