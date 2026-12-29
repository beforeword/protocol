// Kirill Shebetov · beforeword · host-authorized local extraction only.
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { types } from "node:util";
import { run } from "../wasm/bridge.mjs";

const POLICY = "local-extract-once";
const MAX_ISSUES = 4096;
const MAX_ID_BYTES = 512;
const HALT = Object.freeze({step: "HALT", output: null});
const fields = ["run", "file", "revision"];
const extract = Object.freeze({left: "[", right: "]"});
const digest = "cbee3a8492f9ff14d5589c6f39bc6b0a7ec562c5504f0767c251f69d222e9d2f";

function loadModule() {
  try {
    const binary = readFileSync(new URL("../wasm/beforeword.wasm", import.meta.url));
    if (binary.length !== 2573 || createHash("sha256").update(binary).digest("hex") !== digest) return null;
    const module = new WebAssembly.Module(binary);
    return WebAssembly.Module.imports(module).length === 0 ? module : null;
  } catch {
    return null;
  }
}

const wasm = loadModule();

// Read only own, enumerable data properties. Never invoke caller-provided accessors.
function field(object, key) {
  const d = Object.getOwnPropertyDescriptor(object, key);
  if (!d || !d.enumerable || !Object.hasOwn(d, "value")) throw new TypeError("Expected plain data");
  return d.value;
}

function snapshot(value, keys) {
  if (value === null || typeof value !== "object" || types.isProxy(value) || Array.isArray(value)) {
    throw new TypeError("Expected a plain object");
  }
  const proto = Object.getPrototypeOf(value);
  if ((proto !== null && proto !== Object.prototype) || Reflect.ownKeys(value).length !== keys.length) {
    throw new TypeError("Unexpected shape");
  }
  const copy = Object.create(null);
  for (const key of keys) copy[key] = field(value, key);
  return copy;
}

function singleReceipt(list) {
  if (types.isProxy(list) || !Array.isArray(list) || Object.getPrototypeOf(list) !== Array.prototype ||
      list.length !== 1 || Reflect.ownKeys(list).length !== 2) throw new TypeError("Expected one receipt");
  return snapshot(field(list, "0"), [...fields, "status", "coverage", "source"]);
}

function identifier(text) {
  return typeof text === "string" && text.length > 0 && text.length <= MAX_ID_BYTES &&
    text.isWellFormed() && text.trim().length > 0 && Buffer.byteLength(text, "utf8") <= MAX_ID_BYTES;
}

function original(text) {
  if (typeof text !== "string" || text.length > 8192 || !text.isWellFormed()) return false;
  const left = text.indexOf("["), right = text.indexOf("]");
  if (left < 0 || right <= left || text.lastIndexOf("[") !== left || text.lastIndexOf("]") !== right) return false;
  let count = 0;
  for (const _ of text) if (++count > 4096) return false;
  return true;
}

function matched(held, evidence) {
  const host = snapshot(evidence, ["grant", "used", "receipts"]);
  if (host.grant !== "active" || host.used !== false) return false;
  const receipt = singleReceipt(host.receipts);
  return receipt.status === "ok" && receipt.coverage === "full" &&
    fields.every(key => receipt[key] === held.request[key]) && receipt.source === held.source;
}

function perform(source) {
  const hex = Buffer.from(source, "utf8").toString("hex");
  const {results} = run(wasm, {id: "local", steps: [
    ["halt", hex],
    ["grant", "extract", extract],
    ["resume", hex, "extract", extract],
    ["take"],
  ]});
  const [held, grant, resume, returned] = results;
  if (results.length !== 4 || held[0] !== "HALT" || held[1] !== true || held[2] !== hex ||
      grant !== true || resume[0] !== "RESUME" || resume[1] !== true || resume[2] !== null ||
      returned[0] !== "RETURN" || returned[1] !== true) return HALT;
  const encoded = returned[2];
  if (typeof encoded !== "string" || encoded.length > hex.length || encoded.length % 2 ||
      /[^0-9a-f]/.test(encoded)) return HALT;
  // ignoreBOM preserves a literal leading U+FEFF in the extracted text.
  const output = new TextDecoder("utf-8", {fatal: true, ignoreBOM: true}).decode(Buffer.from(encoded, "hex"));
  return Object.freeze({step: "RETURN", output});
}

/** Host-private, synchronous. No model response, model retry, external release or network action. */
export function createHost() {
  const ready = arguments.length === 0 && wasm !== null;
  const issued = new Set();
  const active = new WeakMap();

  function issue(input, policy) {
    if (!ready || arguments.length !== 2 || policy !== POLICY || issued.size >= MAX_ISSUES) return null;
    try {
      const {source, request} = snapshot(input, ["source", "request"]);
      const bound = snapshot(request, fields);
      if (!original(source) || !fields.every(key => identifier(bound[key]))) return null;
      // The tuple, including its order and boundaries, is unique for this host's lifetime.
      const key = fields.map(field => bound[field].length + ":" + bound[field]).join("");
      if (issued.has(key)) return null;
      const ticket = Object.freeze(Object.create(null));
      issued.add(key);
      active.set(ticket, {source, request: bound});
      return ticket;
    } catch {
      return null;
    }
  }

  function take(ticket, host) {
    const held = active.get(ticket);
    // Spend before reading evidence, including on rejected and malformed attempts.
    if (!held || !active.delete(ticket) || arguments.length !== 2) return HALT;
    try {
      if (!matched(held, host)) return HALT;
      return perform(held.source);
    } catch {
      return HALT;
    }
  }

  function cancel(ticket) {
    const removed = active.delete(ticket);
    return arguments.length === 1 && removed;
  }

  return Object.freeze({issue, take, cancel});
}
