// beforeword · Kirill Shebetov · beforeword.xyz · MIT
import { fromString, isRecordMap, type RecordMap } from "../dist/record.js";

export const GUARD = "beforeword/guard/1.0" as const;
export type Operation = "RECORD_ONLY" | "OBJECT" | "TRUTH" | "FINAL_CONCLUSION" | "AUTHORITY";
export interface Request {
  readonly operation: Operation;
  readonly record: RecordMap;
}
export type Reason = "INVALID_REQUEST" | "INVALID_RECORD" | "DISALLOWED_OPERATION";
export interface Halt {
  readonly status: "HALT";
  readonly reason: Reason;
}
export type Response = RecordMap | Halt;

// No input text, positions, fragments or caller-supplied fields in any halt.
function halt(reason: Reason): Halt {
  return Object.freeze({status: "HALT", reason});
}

/** Decoded data only. No text scanning, coercion, inferred operation or default permission. */
export function gate(request: unknown): Response {
  try {
    if (typeof request !== "object" || request === null || Array.isArray(request) ||
        Reflect.ownKeys(request).length !== 2) return halt("INVALID_REQUEST");
    const op = Object.getOwnPropertyDescriptor(request, "operation");
    const map = Object.getOwnPropertyDescriptor(request, "record");
    if (!op?.enumerable || !map?.enumerable || !Object.hasOwn(op, "value") ||
        !Object.hasOwn(map, "value")) return halt("INVALID_REQUEST");
    switch (op.value) {
      case "OBJECT":
      case "TRUTH":
      case "FINAL_CONCLUSION":
      case "AUTHORITY":
        return halt("DISALLOWED_OPERATION");
      case "RECORD_ONLY": {
        const record: unknown = map.value;
        if (!isRecordMap(record)) return halt("INVALID_RECORD");
        // Return only immutable objects created by the core, even for a mutable JSON input.
        return fromString(record.source);
      }
      default:
        return halt("INVALID_REQUEST");
    }
  } catch {
    // Non-data inputs such as revoked proxies must never authorize a result.
    return halt("INVALID_REQUEST");
  }
}
