import type {Completion, HaltReason, Host, Original} from "../operation/index.mjs";

declare const boundTicket: unique symbol;
export type Ticket = {readonly [boundTicket]: never};
export type Message = Readonly<{role:"user" | "assistant"; content:string}>;
export type Context = Readonly<{source:string; userRequest:string; history:readonly Message[]}>;
export type Input = Original & Context;
export type Evidence = Readonly<{operator:"allow" | "veto"; host:Host; decision:Completion}>;
export type Halt = Readonly<{
  step:"HALT"; output:null; reason:HaltReason | "stage" | "draft_invalid" | "draft_mismatch"
}>;
export type Release = Readonly<{step:"RELEASE"; output:string; reason:"exact"}>;
type Next<S,C> = Readonly<{step:S; context:Readonly<C>}> | Halt;
type Operation = Readonly<{text:"EXTRACT"; finish:"stop"}>;
type Draft = Readonly<{text:string; finish:"stop"}>;
type Issue = (input:Input, policy:"model-bound-once", operation:"EXTRACT") => Ticket | null;
export type BoundHost = Readonly<{
  issue: Issue;
  issueLabeled: Issue;
  start(ticket:Ticket | null): Next<"OPERATION",Context & {authorizedOperation?:"EXTRACT"}>;
  operation(ticket:Ticket | null,reply:Completion): Next<"DRAFT",Context & {operation:Operation}>;
  draft(ticket:Ticket | null,reply:Completion): Next<"DECISION",Context & {operation:Operation; draft:Draft}>;
  take(ticket:Ticket | null,evidence:Evidence): Release | Halt;
  cancel(ticket:Ticket | null): boolean;
}>;
export declare function createBoundHost(): BoundHost;
