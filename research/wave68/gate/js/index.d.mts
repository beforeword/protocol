export type Receipt<Op> = Readonly<{
  status: "RECORD_ONLY"
  authority: "NONE"
  finalMeaningAllowed: false
  operation: Op
} & ({ decision: "HALT"; invoked: boolean } | { decision: "RETURNED"; invoked: true })>

declare const identity: unique symbol
export type Ticket = { readonly [identity]: true }
export type Completion = {
  status: string
  finish_reason: string
  answer: Uint8Array
}
export type Binding<Op, Args extends unknown[]> = Readonly<{
  request(): Ticket | Receipt<Op>
  run(ticket: Ticket | Receipt<Op>, ...args: Args): Receipt<Op>
  revoke(): void
}>
export function bindFile(
  operation: "INSPECT_SNAPSHOT", absolutePath: string,
  sha256: string, inspect: (bytes: Uint8Array) => void
): Binding<"INSPECT_SNAPSHOT", []>
export function bindReply(
  operation: "RELEASE_EXACT", expected: Uint8Array,
  deliver: (bytes: Uint8Array) => void
): Binding<"RELEASE_EXACT", [Completion]>
