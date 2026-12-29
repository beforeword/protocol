declare const opaqueOperationTicket: unique symbol;
export type Ticket = { readonly [opaqueOperationTicket]: never };
export type Request = Readonly<{run: string; file: string; revision: string}>;
export type Original = Readonly<{source: string; request: Request}>;
export type Completion = Readonly<{text: string | null; finish: string | null}>;
export type Receipt = Request & Readonly<{status: string; coverage: string; source: string}>;
export type Host = Readonly<{grant: string; used: boolean; receipts: readonly Receipt[]}>;
export type Evidence = Readonly<{
  operator: "allow" | "veto";
  host: Host;
  operation: Completion;
  decision: Completion;
}>;
export type HaltReason =
  | "ticket" | "repeat" | "input" | "operator_veto" | "operator_invalid"
  | "operation_invalid" | "decision_invalid" | "model_halt" | "grant" | "receipt" | "provenance"
  | "source" | "core";
export type Result = Readonly<
  | {step: "RELEASE"; output: string; reason: "exact"}
  | {step: "HALT"; output: null; reason: HaltReason}
>;
export type OperationHost = Readonly<{
  issue(original: Original, policy: "model-operation-once"): Ticket | null;
  take(ticket: Ticket | null, evidence: Evidence): Result;
  cancel(ticket: Ticket | null): boolean;
}>;
export declare function createOperationHost(): OperationHost;
