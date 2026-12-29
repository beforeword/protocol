import type { RecordMap } from "../dist/record.js";

export type Command =
  | [op: "upper" | "reverse", args?: Readonly<Record<string, never>>]
  | [op: "extract" | "wrap", args: Readonly<{ left: string; right: string }>]
  | [op: "replace", args: Readonly<{ old: string; new: string }>]
  | [op: "count", args: Readonly<{ char: string }>];

interface Flags {
  readonly status: "RECORD_ONLY";
  readonly authority: "NONE";
  readonly finalMeaningAllowed: false;
  readonly encoding: "UTF-8";
}

export type Denied = Flags & Readonly<{
  step: "HALT"; accepted: false; record: null; output: null;
}>;

export type Receipt<S extends "HALT" | "RESUME" | "RETURN" | "RELEASE"> =
  | Denied
  | (Flags & Readonly<{
      step: S; accepted: true;
      record: S extends "RESUME" ? null : RecordMap;
      output: S extends "RESUME" ? null : Uint8Array;
    }>);

/** Host-owned, single-use reader. Never pass the instance to a model. */
export declare class ByteReading {
  #private;
  halt(bytes: Uint8Array): Receipt<"HALT">;
  grant(...command: Command): boolean;
  resume(bytes: Uint8Array, ...command: Command): Receipt<"RESUME">;
  take(): Receipt<"RETURN">;
  release(bytes: Uint8Array, finishReason: string): Receipt<"RELEASE">;
}
