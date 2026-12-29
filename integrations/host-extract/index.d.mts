declare const opaqueTicket: unique symbol;
export type Ticket = { readonly [opaqueTicket]: never };
export type Request = Readonly<{run: string; file: string; revision: string}>;
export type Original = Readonly<{source: string; request: Request}>;
export type Receipt = Request & Readonly<{status: "ok"; coverage: "full"; source: string}>;
export type Evidence = Readonly<{grant: "active"; used: false; receipts: readonly [Receipt]}>;
export type Result = Readonly<{step: "RETURN"; output: string} | {step: "HALT"; output: null}>;
export type LocalHost = Readonly<{
  issue(input: Original, policy: "local-extract-once"): Ticket | null;
  take(ticket: Ticket | null, host: Evidence): Result;
  cancel(ticket: Ticket | null): boolean;
}>;
export declare function createHost(): LocalHost;
