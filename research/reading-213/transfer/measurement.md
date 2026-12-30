# Repairing the first-token measurement

The initial adapter required the token log to contain exactly one entry. Every one of the 24,000 historical baseline observations had an unavailable margin. Core therefore retained the original choices in all 24,000 cases. Historical baseline and fallback both scored 18,387. The original 2.13 prompt scored 17,441 in this rerun.

Before opening the fresh control, fix the adapter to use the first generated token when its text matches the entire completed one-letter reply. Ignore subsequent log entries. Require both finite A and B scores in that first entry. Preserve the existing scale, tie, missing-score and clipping rules, prompt, ordering, weights and choice function. Count log lengths and matching first entries. No key is used.

Collect a further 52,800 single-order observations across all three reading cohorts. Compare the two-order reader with the single answers from those same calls, on every item regardless of score availability. Keep the previous single-order fallback and the original long 2.13 prompt as separate recorded comparisons. Use all responses, including any regressions. No changes to permission trials. Report every run and its role.

The corrected series comprises 52,800 plain replies, 52,800 original long-prompt replies and 16,000 permission proposals. An additional 52,800 early single-order observations remain available as a diagnostic comparison. A separate 48,000 earlier-edition replies remain excluded. Total 222,400 study replies, plus 5,400 pilot replies.
