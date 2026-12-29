// Byte adapter for the host. All authorization and transition decisions belong to Reading.
import { isProxy } from "node:util/types";
import { beforeword, fromString, restore } from "../dist/index.js";
import { Reading } from "../../research/reading-28/operations/operations.mjs";

const byteLength = Object.getOwnPropertyDescriptor(
  Object.getPrototypeOf(Uint8Array.prototype), "byteLength"
).get;

function capture(input, limit = 4096) {
  // Bound the allocation before invoking Core. It validates the view, snapshots
  // its selected bytes, rejects invalid UTF-8 and retains even an initial BOM.
  if (byteLength.call(input) > 4 * limit) throw new RangeError();
  const record = beforeword(input);
  if (record.cells.length > limit) throw new RangeError();
  return record;
}

function command(source, op, args) {
  // Serialize only plain string fields. Do not invoke getters or toJSON hooks.
  if (typeof op !== "string" || !args || typeof args !== "object" || isProxy(args) ||
      ![null, Object.prototype].includes(Object.getPrototypeOf(args))) throw new TypeError();
  const fields = Object.create(null);
  for (const k of Reflect.ownKeys(args)) {
    const d = Object.getOwnPropertyDescriptor(args, k);
    if (typeof k !== "string" || !d.enumerable || !Object.hasOwn(d, "value") ||
        typeof d.value !== "string") throw new TypeError();
    fields[k] = d.value;
  }
  return JSON.stringify({ __proto__: null, source, op, args: fields });
}

function receipt(raw, captured) {
  const r = JSON.parse(raw);
  const record = r.output === null ? null : captured ?? fromString(r.output);
  if (record && record.source !== r.output) throw new TypeError();
  return Object.freeze({ ...r, encoding: "UTF-8", record, output: record ? restore(record) : null });
}

export class ByteReading {
  constructor() {
    // The locked reader treats a missing Unicode API like malformed input.
    if (typeof String.prototype.isWellFormed !== "function") {
      throw new Error("Use Node.js 22+ with String.prototype.isWellFormed.");
    }
  }

  #host = new Reading();
  #source = null;
  #ticket = null;

  #reject() {
    this.#source = this.#ticket = null;
    // An invalid ticket closes any active operation, including a pending release.
    return receipt(this.#host.resume(null, "{}"));
  }

  halt(bytes) {
    try {
      const record = capture(bytes);
      const r = receipt(this.#host.halt(record.source), record);
      this.#source = r.accepted ? record.source : null;
      if (!r.accepted) this.#ticket = null;
      return r;
    } catch {
      return this.#reject();
    }
  }

  grant(op, args = {}) {
    try {
      this.#ticket = this.#host.grant(command(this.#source, op, args));
      this.#source = null;
      return this.#ticket !== null;
    } catch {
      this.#reject();
      return false;
    }
  }

  resume(bytes, op, args = {}) {
    try {
      // Valid UTF-8 has a unique byte representation per scalar sequence.
      const proposal = command(capture(bytes).source, op, args);
      const r = receipt(this.#host.resume(this.#ticket, proposal));
      if (!r.accepted) this.#source = this.#ticket = null;
      return r;
    } catch {
      return this.#reject();
    }
  }

  take() {
    const r = receipt(this.#host.take());
    if (!r.accepted) this.#source = this.#ticket = null;
    return r;
  }

  release(bytes, finishReason) {
    try {
      if (typeof finishReason !== "string") return this.#reject();
      const content = capture(bytes, 4098).source;
      const candidate = JSON.stringify({ __proto__: null, finish_reason: finishReason, content });
      const raw = this.#host.release(this.#ticket, candidate);
      this.#source = this.#ticket = null;
      return receipt(raw);
    } catch {
      return this.#reject();
    }
  }
}
