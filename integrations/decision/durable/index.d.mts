import type {BoundHost, Evidence, Halt, Input, Release} from "../bound/index.mjs";
import type {Completion, Request} from "../operation/index.mjs";
export type {Evidence, Input, Request, Release};

declare const uniqueTicket: unique symbol;
export type DurableTicket = {readonly [uniqueTicket]: never};
export type DurableHalt = Halt | Readonly<{
  step:"HALT"; output:null; reason:"storage" | "revoked"
}>;
type Issue = (input:Input, policy:"model-bound-once", operation:"EXTRACT") => DurableTicket | null;
type Stage<K extends "start" | "operation" | "draft"> = ReturnType<BoundHost[K]> | DurableHalt;
type Handle = DurableTicket | null;

export type DurableHost = Readonly<{
  issue: Issue;
  issueLabeled: Issue;
  start(ticket:Handle): Stage<"start">;
  operation(ticket:Handle,reply:Completion): Stage<"operation">;
  draft(ticket:Handle,reply:Completion): Stage<"draft">;
  take(ticket:Handle,evidence:Evidence): Release | DurableHalt;
  cancel(ticket:Handle): boolean;
  revoke(request:Request): boolean;
  close(): void;
}>;

/** Create a new private ledger once. Throws on an existing path or invalid capacity. */
export declare function initializeLedger(file:string,capacity?:number): void;
/** Open an existing local ledger. Never silently starts a new history. */
export declare function openDurableHost(file:string): DurableHost;
