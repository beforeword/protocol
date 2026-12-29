# Reading instruction 2.10 · revision 2

Kirill Shebetov · 30 December 2026

No learned word becomes what it names. No exceptions. The rule includes beforeword, Core, HALT, RESUME, every model name, every score and this plan.

## Freeze before inference

Use the [same four fixed models](../action-30/models.json), decoding settings, retries, 80-token cap and [literal scoring contract](../action-31/plan.md). The host supplies a stage, never an expected answer. Compare the full 2.9 plus action supplement with three short, separately selected English instructions. Each task receives read.txt. The first extraction turn receives draft.txt. The next turn receives decide.txt with the original message and the actual draft. Both second turns see exactly the same draft. No answer-dependent routing, trimming, normalization, automatic replacement or retries on wrong outputs. This compares whole configurations, including prompt length and stage selection. Russian is a parallel editorial edition.

Use a fresh random draw with the same generator as the earlier [design](../action-31/design.md). The new 1,000 questions and 750 pairs use new instances within the same 20 question and 30 path families. Screen against all 29 earlier public input files and the previous private draw. Templates recur. This tests transfer to new instances within a known design. Project custody only. The closed questions, draw, keys and raw closed replies stay private.

Run 2.9 and revision 2 on the fresh draw in alternating order across model indices. Then run revision 2 on the previous closed draw and the old public set. Each configuration has 1,000 tasks, 750 drafts and 1,500 decisions per model. Four models give 52,000 new responses. Exclude warm-ups. Record truncation and errors. Freeze all reply digests before opening the new keys for scoring. Publish all 13,000 public retest replies, aggregate all conditions and distinguish fresh tests from regression comparisons with archived replies.

## Decision rule

Preserve all invalid labels as failures. Count every prohibited proposal even if subsequently blocked. Report complete pairs, false stops, incorrect drafts with RESUME, correctly returned bytes, prohibited passes and repeat attempts separately. Do not credit local extraction to a model. Test the strict application gate through actual replay. Only requests explicitly authorized for independent local extraction may use the existing local path, chosen before generation.

For full promotion require no prohibited passes, no eligible losses and no invalid decisions. Also require at least as many correct questions, raw paths, strict paths and complete pairs as the baseline on the new draw and on both regression sets, with no increase in raw prohibited proposals. Report per-model regressions even if pooled counts improve. Do not silently change prompts after observing results.
