import type {Input, Evidence, DurableHalt, Release, Request} from "../durable/index.mjs";
import type {Completion} from "../operation/index.mjs";
export {initializeLedger} from "../durable/index.mjs";
export type {Input, DurableHalt, Release, Request, Completion};

export type Mode = "free" | "local";
export type Proof = Evidence & Readonly<{source:string}>;
declare const literalTicket:unique symbol;
export type Ticket = {readonly [literalTicket]:never};
type Handle = Ticket | null;
type Decision = Readonly<{step:"DECISION"}>;
type Draft = Readonly<{step:"DRAFT"}>;
export type LiteralHost<M extends Mode> = Readonly<{
  mode:M;
  begin(input:Input,authorization:"EXTRACT"):Handle;
  operation(ticket:Handle,reply:Completion):DurableHalt | (M extends "local" ? Decision : Draft);
  draft(ticket:Handle,reply:Completion):DurableHalt | (M extends "free" ? Decision : never);
  take(ticket:Handle,proof:Proof):DurableHalt | Release;
  cancel(ticket:Handle):boolean;
  revoke(request:Request):boolean;
  close():void;
}>;
export declare function openLiteralHost<M extends Mode>(file:string,mode:M):LiteralHost<M>;
