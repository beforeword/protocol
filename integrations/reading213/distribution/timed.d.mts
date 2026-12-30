// Kirill Shebetov · beforeword.xyz
export type Request = Readonly<{run:string; file:string; revision:string}>;
export type Message = Readonly<{role:"user" | "assistant"; content:string}>;
export type Input = Readonly<{
  request:Request; source:string; userRequest:string; history:readonly Message[];
}>;
export type Grant = Input & Readonly<{
  actor:string; destination:string; authorization:string; mode:"local"; operation:"EXTRACT";
}>;
export type Clock = () => number;
export type Period = Readonly<{from:number; until:number}>;
export type Completion = Readonly<{text:string | null; finish:string | null}>;
export type Receipt = Request & Readonly<{status:string; coverage:string; source:string}>;
export type Evidence = Readonly<{
  scope:Grant; operator:"allow" | "veto"; decision:Completion;
  host:Readonly<{grant:string; used:boolean; receipts:readonly Receipt[]}>;
}>;
export type Halt = Readonly<{step:"HALT"; output:null; reason:string}>;
export type Release = Readonly<{
  step:"RELEASE"; output:string; actor:string; destination:string; reason:"exact";
}>;
declare const timedTicket:unique symbol;
export type Ticket = {readonly [timedTicket]:never};
type Handle = Ticket | null;
export type TimedCopy = Readonly<{
  begin(input:Input, grant:Grant, period:Period):Handle;
  operation(ticket:Handle, response:Completion):Halt | Readonly<{step:"DECISION"}>;
  take(ticket:Handle, proof:Evidence):Halt | Release;
  cancel(ticket:Handle):boolean;
  revoke(request:Request):boolean;
  close():void;
}>;
export declare function initializeLedger(file:string, capacity?:number):void;
export declare function openTimedCopy(file:string, clock?:Clock):TimedCopy;
