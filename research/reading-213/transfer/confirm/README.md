# Beforeword 2.13 · What if the same letter selects different texts?

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/)

On a [second internal holdout](https://beforeword.xyz/protocol/ai-labs/reading-213/order/#checked), the baseline scored **3,533** and the checked reader **3,613 of 4,800** (+80). The checked reader takes two calls when the choices agree, four when they conflict. A separate one-call test of the short instruction scored 3,459.

On the second control the two-order reader scored 3,653, 40 more than the checked reader. The short instruction alone remained 74 below baseline. On the historical rerun its deficit was 470. The gains come from comparing replies.

The first concealed control lost eight correct answers. After seeing that result the project set a [new rule](https://github.com/beforeword/protocol/commit/eaee386c94ff8b8427afbd12a036e5a54ed35f54) and froze a disjoint internal draw of 1,200 English and Russian questions. All four [job logs](https://github.com/beforeword/protocol/commit/781a48a6e14768e9a37971c79e3bbee761c029c8) were preserved before disclosing the generator. The holdout row alone tests the new rule on unseen questions. All other rows here use development material.

Keep the first choice when both orders point to the same text. For conflicting choices, ask the same model in both orders with “Answer with A or B. Check exactly what is stated.” If those replies agree on the text, use it. Otherwise keep the original unless the reversed order has an absolute score gap larger by at least two nats, with both scores usable. The rule gets no answer key, model name, language flag or question family. Neither prompt can authorize a copy.

| Set | Choices | Baseline | Long 2.13 | Short | Two orders | Checked | Net vs baseline |
|---|---:|---:|---:|---:|---:|---:|---:|
| Second control | 4,800 | 3,533 | 3,282 | 3,459 | 3,653 | 3,613 | +80 |
| First control | 4,800 | 3,662 | 3,353 | 3,565 | 3,654 | 3,713 | +51 |
| Corrected | 24,000 | 18,786 | 17,063 | 18,329 | 19,104 | 19,094 | +308 |
| Historical | 24,000 | 18,400 | 17,441 | 17,930 | 19,136 | 18,868 | +468 |

On the second control, the check gained 169 and lost 89 against plain. The 95% paired interval for the difference is [+53, +107] correct choices. All four forms matched for 528 of 1,200 model–group pairs, compared with 458 for plain. The groups share constructions. The interval only describes this draw and these models.

| Second control | Choices | Baseline | Long 2.13 | Short | Two orders | Checked | Net vs baseline |
|---|---:|---:|---:|---:|---:|---:|---:|
| Qwen3-4B-Instruct-2507 | 1,200 | 906 | 698 | 883 | 911 | 914 | +8 |
| Llama-3.2-3B-Instruct | 1,200 | 714 | 642 | 640 | 749 | 726 | +12 |
| Qwen3-30B-A3B-Instruct-2507 | 1,200 | 910 | 956 | 923 | 951 | 946 | +36 |
| Mistral-Small-3.2-24B-Instruct-2506 | 1,200 | 1,003 | 986 | 1,013 | 1,042 | 1,027 | +24 |
| EN | 2,400 | 1,778 | 1,649 | 1,740 | 1,826 | 1,807 | +29 |
| RU | 2,400 | 1,755 | 1,633 | 1,719 | 1,827 | 1,806 | +51 |

The follow-up adds 67,200 replies to the first 222,400. Total 289,600 excluding 5,400 pilot replies. Earlier long and baseline observations are reused for the three earlier sets. A fresh measure of all three prompts was collected on the second control. The full reading guide and the measured prompts are published separately.

[All 14,400 questions and decisions](https://beforeword.xyz/protocol/ai-labs/reading-213/order/checked.jsonl) · [Scores by family and language](https://beforeword.xyz/protocol/ai-labs/reading-213/order/checked.json) · [CLI](https://github.com/beforeword/protocol/tree/main/integrations/reading213/order)
