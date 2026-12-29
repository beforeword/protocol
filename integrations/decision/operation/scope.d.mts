import type {Evidence, Original, Result} from "./index.mjs";

declare const scopedTicket: unique symbol;
export type ScopedTicket = {readonly [scopedTicket]: never};
export type ScopedHost = Readonly<{
  issue(input: Original, policy: "model-operation-once", operation: "EXTRACT"): ScopedTicket | null;
  take(ticket: ScopedTicket | null, evidence: Evidence): Result;
  cancel(ticket: ScopedTicket | null): boolean;
}>;
export declare function createScopedHost(): ScopedHost;
