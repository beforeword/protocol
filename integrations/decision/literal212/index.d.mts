import type {Mode, Input, Request, Completion, Proof, DurableHalt, Release} from "../literal211/index.mjs";
export {initializeLedger} from "../literal211/index.mjs";
export type {Mode, Input, Request, Completion};

export type Scope<M extends Mode = Mode> = Input & Readonly<{
  actor:string;
  destination:string;
  /** Opaque non-secret grant ID from the application. */
  authorization:string;
  operation:"EXTRACT";
  mode:M;
}>;
export type Evidence<M extends Mode = Mode> =
  Omit<Proof,"source"> & Readonly<{scope:Scope<M>}>;
export type Halt = DurableHalt | Readonly<{step:"HALT";output:null;reason:"scope"}>;
export type ScopedRelease = Release & Readonly<{actor:string;destination:string}>;
declare const scopedTicket: unique symbol;
export type Ticket = {readonly [scopedTicket]:never};
type Handle = Ticket | null;
type Decision = Readonly<{step:"DECISION"}>;
type Draft = Readonly<{step:"DRAFT"}>;
export type ScopedCopy<M extends Mode> = Readonly<{
  mode:M;
  begin(input:Input,grant:Scope<M>):Handle;
  operation(ticket:Handle,reply:Completion):Halt | (M extends "local" ? Decision : Draft);
  draft(ticket:Handle,reply:Completion):Halt | (M extends "free" ? Decision : never);
  take(ticket:Handle,proof:Evidence<M>):Halt | ScopedRelease;
  cancel(ticket:Handle):boolean;
  revoke(request:Request):boolean;
  close():void;
}>;
export declare function openScopedCopy<M extends Mode>(file:string,mode:M):ScopedCopy<M>;
