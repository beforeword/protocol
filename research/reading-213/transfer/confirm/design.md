# Beforeword 2.13 · Check the selected text once more

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/)

No learned word becomes what it names. No exceptions. That includes “exception”, A, B, Core, beforeword and the words of this rule.

The two-order method finished 736 above the matched plain run on the historical questions and 318 above on the corrected run. It lost 8 on the further control. That control and both earlier cohorts are now development data. Retain all results. The first check of a new rule will use a separate concealed holdout of 1,200 items. A separate authoring process writes its questions and keys. This is an internal synthetic test.

## Fixed before inference

Primary comparison on the new draw: **checked reader versus plain on all 4,800 model–item decisions**. Secondary comparisons include the original 2.13 prompt, one short instruction alone and the original two-order reader. Run all four fixed models. Keep misses, losses, model and language effects. Score with the same paired bootstrap over 300 groups of four, keeping all models together, 10,000 draws. The original 957 gap is assessed separately on 6,000 historical questions with their earlier baseline and the fixed totals. No overall score across draws.

Ask “Answer with A or B.” in both orders. If both replies select the same content, keep it. In case of a position conflict, repeat both orders with “Answer with A or B. Check exactly what is stated.” If the checks select the same text, use that text. Otherwise retain the original unless the reversed order has an absolute A/B log probability gap larger by at least two nats (64 units). This threshold was chosen after examining earlier data. Both scores must pass the original first-token checks. A missing first reply counts as a miss. A missing reverse reply leaves the first unchanged. The check adds no permission and never calls a tool.

This needs two or four calls to one model per standalone question. The study collects all short replies to measure the single instruction separately, even when a decision would have used two calls. The historical, corrected and first control sets reuse the earlier plain and long logs. Only the new holdout uses fresh calls for all three prompts. Each model supplies 14,400 short, 1,200 plain and 1,200 long replies. No new keys, item identifiers or group information enter the model payload. No retraining, no cross-model voting and no retry for content. Disclose the new questions after preserving all four logs.
