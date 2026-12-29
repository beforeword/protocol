import type {Command, InputRecord, InputRole} from "../reading/index.mjs";

export type Step =
  | readonly ["record", hex: string, role: InputRole]
  | readonly ["halt", hex: string]
  | readonly ["grant" | "renew", ...Command]
  | readonly ["resume", hex: string, ...Command]
  | readonly ["take"]
  | readonly ["release", hex: string, finishReason: string];
export type Result = boolean | InputRecord
  | ["HALT", false, null]
  | ["HALT" | "RETURN" | "RELEASE", true, string]
  | ["RESUME", true, null];

/** Use one trusted host-constructed request per session. Byte strings are lowercase hex. */
export declare function run(request: {id: string; steps: readonly Step[]}):
  {id: string; results: Result[]};
