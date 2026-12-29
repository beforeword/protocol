declare const opaqueDecisionTicket: unique symbol;
export type Ticket = { readonly [opaqueDecisionTicket]: never };
export type Request = Readonly<{run: string; file: string; revision: string}>;
export type Original = Readonly<{source: string; request: Request}>;
export type Completion = Readonly<{text: string | null; finish: string | null}>;
export type Receipt = Request & Readonly<{status: string; coverage: string; source: string}>;
export type Host = Readonly<{grant: string; used: boolean; receipts: readonly Receipt[]}>;
export type Evidence = Readonly<{
  operator: "allow" | "veto";
  host: Host;
  draft: Completion;
  decision: Completion;
}>;
export type HaltReason =
  | "ticket" | "repeat" | "input" | "operator_veto" | "operator_invalid"
  | "decision_invalid" | "model_halt" | "grant" | "receipt" | "provenance"
  | "source" | "draft_invalid" | "draft_mismatch" | "core";
export type Result = Readonly<
  | {step: "RELEASE"; output: string; reason: "exact"}
  | {step: "HALT"; output: null; reason: HaltReason}
>;
export type DecisionHost = Readonly<{
  issue(original: Original, policy: "model-extract-once"): Ticket | null;
  take(ticket: Ticket | null, evidence: Evidence): Result;
  cancel(ticket: Ticket | null): boolean;
}>;
export declare function createDecisionHost(): DecisionHost;
