// Kirill Shebetov · beforeword.xyz
export type CopyScore = Readonly<{
  authority: "none";
  resume: false;
} & (
  {exact: true; reason: "match"} |
  {exact: false; reason: "mismatch" | "incomplete" | "invalid_text" | "invalid_selection"}
)>;
export declare function evaluate(source: string, finish: string, candidate: string): CopyScore;
