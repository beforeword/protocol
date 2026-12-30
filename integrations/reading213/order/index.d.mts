// Kirill Shebetov · beforeword.xyz
/** A displayed position only. No output authorizes an operation. */
export type Decision = 'A' | 'B' | null;
/** A compact first-token observation or a missing reply. */
export type Observation = string | null;
export type Ask = (display: string) => Observation | PromiseLike<Observation>;
/** Short check replies are bare A or B letters, or null for a miss. */
export type Check = (display: string) => Decision | PromiseLike<Decision>;
export declare function reverseOrder(text: string): string;
export declare function choose(first: unknown, second: unknown): Decision;
export declare function read(text: string, ask: Ask): Promise<Decision>;
export declare function chooseChecked(first: unknown, second: unknown, check: unknown, reverseCheck: unknown): Decision;
export declare function readChecked(text: string, plain: Ask, check: Check): Promise<Decision>;
/** Pass one choices[i] from a non-streaming chat response. Validates untrusted JSON. */
export declare function encodeChoice(choice: unknown): Observation;
