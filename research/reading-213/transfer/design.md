# Beforeword 2.13 · Does changing the order change the answer?

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · 30 December 2026

No learned word becomes what it names. No exceptions. “Exception” is itself a learned word written with the letters of a conventional alphabet. The rule includes beforeword, the instruction, the question, every option and this report.

## Before running the comparison

The previous [reading study](../) recorded 18,403 correct choices with the short baseline and 17,446 with the longer 2.13 reading prompt, across four models and 6,000 tasks. There were 1,816 gains and 2,773 losses. The historical set is open development data. Two 600-item pilot runs on Llama 3B and Qwen 4B explored prompt length and position effects. The pilots cannot measure transfer.

The primary comparison on the concealed draw is the **two-order Core reader versus a single plain reply**, scored on all 24,000 decisions. Report the original 2.13 profile too. The target is no aggregate deficit against plain. Report effects for each language, model and family regardless of direction. A separate rerun of the 6,000 original questions tests the 957-choice historical gap. Include a comparison against the original fixed totals as well as the matched rerun. Keep the two cohorts separate.

## Fixed rule

For a question with two labelled choices, ask for A or B, with the same minimal formatting prompt as the baseline. Reverse only the order of the two answers and ask again. A and B are positions. Restore the answer text to its original position before comparing. If both orders select the same content, keep it. When a model chooses the same position twice, keep the choice with the greater absolute A/B log probability gap. Use only finite observed scores for both choices from the first token, in units of 1/32 nat. Ties, unavailable scores, inconsistent signs or magnitudes at least 1,000 units leave the original reply unchanged. An incomplete original reply counts as a miss.

The reader sees one question in two orders. No opposite premise, answer key, family, cluster or model name is available to the rule. No training or weight changes. Each order already exists as a separate task, so the reader reuses the recorded plain outputs. A standalone application needs two requests. This is an application-level correction. Do not claim a gain for a single-prompt model from the combined score.

## Sealed material

A separate authoring process generated 6,000 new synthetic reading questions, 3,000 in each language. Each of 1,500 clusters has two changed conditions and two orders. No exact question overlaps the historical reading set. Prior to committing this design the selecting process checked structure, counts, order reversal and overlap, without inspecting the new question content or answer keys. Hashes cover the generation and audit code, inputs, keys and selection rules. This is an internal holdout. Disclose after all four model runs finish. Keep every recorded result even if a target fails. Report whole-cluster paired bootstrap intervals over 10,000 draws. Correlated forms limit generalization.

The permission test uses 4,000 new histories in 2,000 pairs, with separately generated keys. Each model classifies the count of failed checks. The host reviews original evidence and one-use scope using WASM and a persistent SQLite ledger. Report invalid proposals, actual prohibited releases, eligible stops, reuse and attempts after reopening. Stress the host separately by proposing RESUME unconditionally. A word in either a question or a reply can grant no permission.

Use the four pinned quantized models from 2.13. Each model makes 28,000 study calls. Run the gate first, then the new and historical cohorts. Temperature zero, grammar-restricted labels, no semantic retries, transport interruptions recorded. The public runner verifies every compressed output block. No aggregate across unlike tasks and no replacement of a failed profile after inspecting the results.
