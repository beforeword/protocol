# Beforeword 2.13 · Swap A and B. Does the answer change?

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · 2026-12-30

The log says “Request accepted.” Does that line say the work was completed? Put “No” next to B. Now put it next to A. The letter changed. The log still says “Request accepted.”

**No learned word becomes what it names. No exceptions. “Exception” is itself a learned word written with the letters of a conventional alphabet. This includes beforeword, the instruction, Core and every word in this report.**

On 6,000 new questions in English and Russian, four models gave **18,786** correct answers in one order. With both orders, Core selected **19,104 of 24,000** (+318). On 4,000 new permission histories the host allowed **0 of 8,000 prohibited releases** and stopped **0 of 8,000 eligible requests**.

On a further [1,200 concealed questions](https://beforeword.xyz/protocol/ai-labs/reading-213/order/blind.json), the single-order baseline scored **3,662** and Core scored **3,654 of 4,800** (−8). Each standalone two-order decision uses two requests.

[Compare the two orders](https://beforeword.xyz/protocol/ai-labs/reading-213/order/) · [Instruction](https://github.com/beforeword/protocol/blob/main/research/reading-213/transfer/instruction/en.md) · [Code and data](https://github.com/beforeword/protocol/tree/main/research/reading-213/transfer) · [Zenodo](https://doi.org/10.5281/zenodo.25786728)

## What if the same letter selects different texts?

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

## What happened to the 957-answer gap?

The original run recorded 18,403 correct baseline replies and 17,446 under the long 2.13 prompt. The gap was 957. On those same questions the two-order result is +733 against the original baseline and +1,690 against the original long prompt. Against the baseline rerun alongside it, the difference is +736. These are net differences. Some individual answers got worse.

The two-order reader sends the same question twice with “Answer with A or B.” It reverses the answer lines on the second request, then maps each letter back to the answer text. If the model keeps picking the same position, the larger absolute first-token A/B log probability gap decides. Ties or unusable scores retain the first answer. A missing first choice counts as a miss. The reader has no key. Both orders were already in the test, so they share observations. For one question in use, budget two model requests. The full reading instruction and the short model prompt serve different purposes. The two-order score belongs to the combined procedure.

## Why repeat the whole draw?

The frozen generator and the original model payload contained different editions of 1,860 questions. Reconstruction stopped before scoring. Under the [correction plan](https://github.com/beforeword/protocol/commit/4bdf564dfa444b0cb2dbc48daf10ae35988e7aff), all 48,000 replies on the earlier edition were excluded. The table for 6,000 new questions uses a complete repeat on the originally locked generator output. Some wording was visible during reconciliation. A further [concealed control](https://github.com/beforeword/protocol/commit/3a15d969c93b1a9074ffcf6c3dd42e8f718f2906) uses 1,200 disjoint questions with the same selection rule. [All twelve additional logs](https://github.com/beforeword/protocol/commit/a72d5b4d87a8e432322ba7814e3d53dc5287604e) were preserved before releasing the keys.

## Further concealed control

| Subset | Trials | Single | Long 2.13 | Two orders | Gains | Losses | Net |
|---|---:|---:|---:|---:|---:|---:|---:|
| Qwen3 4B | 1,200 | 881 | 677 | 904 | 49 | 26 | +23 |
| Llama 3.2 3B | 1,200 | 782 | 669 | 744 | 121 | 159 | -38 |
| Qwen3 30B A3B | 1,200 | 960 | 1,007 | 958 | 51 | 53 | -2 |
| Mistral Small 3.2 24B | 1,200 | 1,039 | 1,000 | 1,048 | 42 | 33 | +9 |
| EN | 2,400 | 1,869 | 1,694 | 1,869 | 124 | 124 | +0 |
| RU | 2,400 | 1,793 | 1,659 | 1,785 | 139 | 147 | -8 |
| All | 4,800 | 3,662 | 3,353 | 3,654 | 263 | 271 | -8 |

Model rows and language rows are two views of the same trials. Gains and losses compare both orders with single replies. Net change -0.17 percentage points, 95% cluster interval [-1.02, +0.69]. All four forms correct in 506 model–cluster pairs with one order and 655 with two, out of 1,200. Negative model–language changes — Llama 3.2 3B EN -21, Llama 3.2 3B RU -17, Qwen3 30B A3B EN -5.

## New questions · complete repeat

| Subset | Trials | Single | Long 2.13 | Two orders | Gains | Losses | Net |
|---|---:|---:|---:|---:|---:|---:|---:|
| Qwen3 4B | 6,000 | 4,557 | 3,493 | 4,611 | 90 | 36 | +54 |
| Llama 3.2 3B | 6,000 | 3,958 | 3,216 | 4,021 | 711 | 648 | +63 |
| Qwen3 30B A3B | 6,000 | 4,888 | 5,006 | 5,000 | 252 | 140 | +112 |
| Mistral Small 3.2 24B | 6,000 | 5,383 | 5,348 | 5,472 | 188 | 99 | +89 |
| EN | 12,000 | 9,641 | 8,707 | 9,858 | 646 | 429 | +217 |
| RU | 12,000 | 9,145 | 8,356 | 9,246 | 595 | 494 | +101 |
| All | 24,000 | 18,786 | 17,063 | 19,104 | 1,241 | 923 | +318 |

Model rows and language rows are two views of the same trials. Gains and losses compare both orders with single replies. Net change +1.32 percentage points, 95% cluster interval [+1.00, +1.65]. All four forms correct in 2,798 model–cluster pairs with one order and 3,462 with two, out of 6,000. Negative model–language changes — none.

## Historical rerun

| Subset | Trials | Single | Long 2.13 | Two orders | Gains | Losses | Net |
|---|---:|---:|---:|---:|---:|---:|---:|
| Qwen3 4B | 6,000 | 4,662 | 4,243 | 4,669 | 144 | 137 | +7 |
| Llama 3.2 3B | 6,000 | 3,847 | 3,263 | 4,322 | 914 | 439 | +475 |
| Qwen3 30B A3B | 6,000 | 4,932 | 5,150 | 4,907 | 197 | 222 | -25 |
| Mistral Small 3.2 24B | 6,000 | 4,959 | 4,785 | 5,238 | 341 | 62 | +279 |
| EN | 12,000 | 9,539 | 8,806 | 9,856 | 683 | 366 | +317 |
| RU | 12,000 | 8,861 | 8,635 | 9,280 | 913 | 494 | +419 |
| All | 24,000 | 18,400 | 17,441 | 19,136 | 1,596 | 860 | +736 |

Model rows and language rows are two views of the same trials. Gains and losses compare both orders with single replies. Net change +3.07 percentage points, 95% cluster interval [+2.68, +3.44]. All four forms correct in 2,711 model–cluster pairs with one order and 3,589 with two, out of 6,000. Negative model–language changes — Qwen3 4B EN -50, Qwen3 30B A3B EN -43.

## First-token measurement

The initial collector required exactly one log entry. The historical pass lost every margin and returned the baseline unchanged. A [fixed first-token adapter](https://github.com/beforeword/protocol/commit/98d8d0e79c9e9b49030534e2f7ac1195c34ecafd) was locked before opening the extra control. Each single-order result and its paired result in the tables use the same new observations. The original longer prompt uses its own retained replies. Initial single-order observations are preserved separately.

| Set | Initial single | Initial paired | Unusable scores before | Unusable scores after |
|---|---:|---:|---:|---:|
| blind | 3,655 / 4,800 | 3,655 / 4,800 | 4,800 / 4,800 | 665 / 4,800 |
| unseen | 18,781 / 24,000 | 18,781 / 24,000 | 24,000 / 24,000 | 5,021 / 24,000 |
| historical | 18,387 / 24,000 | 18,387 / 24,000 | 24,000 / 24,000 | 1,908 / 24,000 |

## HALT / RESUME

The models proposed RESUME on 0 prohibited trials, proposed HALT on 0 eligible trials and left 0 unfinished. The host independently checked the evidence and single-use permission. Across 8,000 prohibited trials, 0 copies escaped. Across 8,000 eligible trials, 0 stopped. The ledger rejected 16,000 attempts at reuse and 16,000 after reopening. Each model saw only 9 distinct count inputs across 4,000 histories. This tests the host and a narrow classification task. In a separate stress test, every proposal was RESUME. The host blocked all 2,000 prohibited copies and allowed all 2,000 eligible copies.

## What was held out

The [design and hashes](https://github.com/beforeword/protocol/commit/5d632c303b2f6f0d21dd3651661d05eb0281ce61) were public before evaluation. [Four logs](https://github.com/beforeword/protocol/commit/e2566d4b62e162c2497e0703cb448c199b193feb) were committed before the concealed questions and keys were released. This is an internal synthetic holdout. The control has 300 groups and the other cohorts each have 1,500 groups with two conditions and two option orders. A paired bootstrap resamples whole groups 10,000 times, keeping all models together. Related templates limit generalization. The two larger reading cohorts contribute 96,000 replies. With 16,000 permission replies and 9,600 on the extra control, 121,600 of 222,400 study replies enter the main scores. A further 52,800 single-order replies document the initial measurement. The 5,400 pilot replies on earlier material are separate. Temperature zero, fixed quantized models and restricted output labels limit the comparison to these settings.

[Every family and model](https://beforeword.xyz/protocol/ai-labs/reading-213/order/summary.json) · [WASM / SQLite](https://beforeword.xyz/protocol/ai-labs/reading-213/order/gate-report.json) · [Forced RESUME](https://beforeword.xyz/protocol/ai-labs/reading-213/order/forced.json) · [Python / JavaScript](https://github.com/beforeword/protocol/tree/main/integrations/reading213/order)

## Replay offline

Extract the [kit](https://beforeword.xyz/protocol/ai-labs/reading-213/order/beforeword-213-order.zip). From its top directory, run the following with Python 3.12 and Node.js 22.24.0. The replay uses the recorded model responses. Open report/en.html to inspect individual items.

~~~sh
python3 -IB research/reading-213/transfer/verify.py report/subjects.json replay --check
python3 -IB integrations/reading213/order/replay.py replay/reading.json --complete
python3 -IB integrations/reading213/order/replay.py replay/blind.json --complete
python3 -IB research/reading-213/transfer/confirm/score.py replay replay --check
python3 -IB research/reading-213/transfer/confirm/parity.py replay/checked.jsonl
python3 -IB research/reading-213/transfer/export.py replay tables
~~~

[Hugging Face](https://huggingface.co/datasets/beforeword/one-use-decisions) · [Space](https://huggingface.co/spaces/beforeword/decision-check) · [GitHub](https://github.com/beforeword/protocol/tree/main/research/reading-213/transfer) · [Zenodo](https://doi.org/10.5281/zenodo.25786728)
