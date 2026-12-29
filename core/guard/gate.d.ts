import { type RecordMap } from "../dist/record.js";
export declare const GUARD: "beforeword/guard/1.0";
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
/** Decoded data only. No text scanning, coercion, inferred operation or default permission. */
export declare function gate(request: unknown): Response;
