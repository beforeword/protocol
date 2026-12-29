// The host owns this object. A model may propose an edit, never grant it.
import { isProxy } from "node:util/types";
import { beforeword, fromString, restore } from "../dist/index.js";

const byteLength = Object.getOwnPropertyDescriptor(
  Object.getPrototypeOf(Uint8Array.prototype), "byteLength"
).get;
const roles = ["source", "quote", "request", "metadata"];
const flags = {
  status: "RECORD_ONLY", authority: "NONE", finalMeaningAllowed: false, encoding: "UTF-8",
};
const fields = {
  upper: [], reverse: [], replace: ["old", "new"],
  wrap: ["left", "right"], extract: ["left", "right"], count: ["char"],
};

function capture(input, limit = 4096) {
  // Use the view's intrinsic byte length before allocating. Core rejects shared
  // buffers and malformed UTF-8, and preserves an initial BOM as a scalar.
  if (byteLength.call(input) > 4 * limit) throw new RangeError();
  const record = beforeword(input);
  if (record.cells.length > limit) throw new RangeError();
  return record;
}

export function recordInput(bytes, role = "source") {
  if (!roles.includes(role)) throw new TypeError("Unknown input role");
  return Object.freeze({ step: "RECORD", role, record: capture(bytes), ...flags });
}

function command(source, op, args) {
  if (typeof op !== "string" || !Object.hasOwn(fields, op) ||
      !args || typeof args !== "object" || isProxy(args) ||
      ![null, Object.prototype].includes(Object.getPrototypeOf(args)) ||
      Reflect.ownKeys(args).length !== fields[op].length) throw new TypeError();
  // Capture scalar values in a fixed order. Never invoke getters or toJSON.
  const values = fields[op].map(key => {
    const d = Object.getOwnPropertyDescriptor(args, key);
    if (!d?.enumerable || !Object.hasOwn(d, "value") ||
        typeof d.value !== "string" || d.value.length > 2 ||
        !d.value.isWellFormed() || [...d.value].length !== 1) throw new TypeError();
    return d.value;
  });
  if (op === "extract") {
    const [left, right] = values;
    const i = source.indexOf(left), j = source.indexOf(right);
    if (i < 0 || i >= j || i !== source.lastIndexOf(left) ||
        j !== source.lastIndexOf(right)) throw new TypeError();
  }
  return [op, ...values];
}

function apply(source, [op, a, b]) {
  switch (op) {
    case "upper": return source.replace(/[a-z]/g, c => c.toUpperCase());
    case "reverse": return [...source].reverse().join("");
    case "replace": return source.split(a).join(b);
    case "wrap": return a + source + b;
    case "count": return String([...source].filter(c => c === a).length);
    case "extract": return source.slice(source.indexOf(a) + a.length, source.indexOf(b));
    default: throw new Error("Unexpected operation");
  }
}

function receipt(step, record = null, accepted = true) {
  return Object.freeze({ ...flags, step, accepted, record, output: record ? restore(record) : null });
}

export class ByteReading {
  #state = "new";
  #source = null;
  #grant = null;
  #result = null;

  constructor() {
    if (typeof String.prototype.isWellFormed !== "function") {
      throw new Error("Use Node.js 22+ with String.prototype.isWellFormed.");
    }
  }

  #reject() {
    this.#state = "closed";
    this.#source = this.#grant = this.#result = null;
    return receipt("HALT", null, false);
  }

  halt(bytes) {
    if (this.#state !== "new") return this.#reject();
    let record;
    try {
      record = capture(bytes);
    } catch {
      return this.#reject();
    }
    this.#source = record.source;
    this.#state = "held";
    return receipt("HALT", record);
  }

  #authorize(allowed, op, args) {
    try {
      if (!allowed) throw new TypeError();
      this.#grant = command(this.#source, op, args);
    } catch {
      this.#reject();
      return false;
    }
    this.#result = null;
    this.#state = "granted";
    return true;
  }

  grant(op, args = {}) {
    return this.#authorize(this.#state === "held", op, args);
  }

  renew(op, args = {}) {
    // A fresh, independent grant replaces any pending external comparison.
    return this.#authorize(this.#state === "returned" || this.#state === "released", op, args);
  }

  resume(bytes, op, args = {}) {
    if (this.#state !== "granted") return this.#reject();
    try {
      // Strict UTF-8 has exactly one byte representation per scalar sequence.
      if (capture(bytes).source !== this.#source) return this.#reject();
      const proposed = command(this.#source, op, args);
      if (!this.#grant.every((value, i) => proposed[i] === value)) return this.#reject();
    } catch {
      return this.#reject();
    }
    this.#state = "resumed";
    return receipt("RESUME");
  }

  take() {
    if (this.#state !== "resumed") return this.#reject();
    this.#result = apply(this.#source, this.#grant);
    this.#grant = null;
    this.#state = "returned";
    return receipt("RETURN", fromString(this.#result));
  }

  release(bytes, finishReason) {
    if (this.#state !== "returned" || finishReason !== "stop") return this.#reject();
    let candidate;
    try {
      candidate = capture(bytes, 4098);
    } catch {
      return this.#reject();
    }
    if (candidate.source !== this.#result) return this.#reject();
    this.#result = null;
    this.#state = "released";
    return receipt("RELEASE", candidate);
  }
}
