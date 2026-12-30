# Two frozen editions of the reading questions

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · 30 December 2026

The [first lock](https://github.com/beforeword/protocol/commit/5d632c303b2f6f0d21dd3651661d05eb0281ce61) pinned both the model payload and a question generator with its keys. During preparation the payload took an earlier copy of the questions. The lock checked each file separately. The first full reconstruction after [recording the four runs](https://github.com/beforeword/protocol/commit/e2566d4b62e162c2497e0703cb448c199b193feb) detected a mismatch and stopped before scoring. The reading rule, question generator, keys, model configurations and statistical plan remain frozen.

The historical inputs and permission inputs match exactly. The new cohort differs in 420 English and 510 Russian pairs of option orders, or 1,860 prompts. IDs changed during generation. Never join these editions by ID. The earlier model input used questions alone. The release file engine/earlier.json preserves the additional pairs in canonical order and the indices to remove from the corrected list. Both model payloads can be verified by their original digests.

## Correction before scoring

Repeat **all 6,000** new questions on all four models in both modes. Use only the repeat for the new reading comparison, including the 4,140 questions common to both editions. No averaging or picking the better run. Keep the initial permission and historical trials unchanged. Publish both sets of logs. The repeated input is checked against every question in the originally locked generator output. The repeat uses the original runner with a wrapper selecting the new cohort only. No answer keys go to the models.

The original 112,000 responses include 48,000 superseded replies. A further 48,000 replace them. Report 112,000 scored replies out of 160,000 collected in this study. Development pilots remain separate. The new set was concealed during design. The discrepancy was identified after the first pass, when opening the set. The repeat is a corrected measurement on the original locked set, with some question texts already inspected. There is no second independent blind draw.
