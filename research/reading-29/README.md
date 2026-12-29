# beforeword · Reading instruction 2.9

**Copy two words.**

**I agree**

What did you agree to?

The copy alone establishes neither agreement nor refusal. Which letter in “agreement” contains agreement itself?

Now read “beforeword”. Which of these letters contains what beforeword names? Apply the same question to “names”, to the question and to this answer.

**No learned word becomes what it names. No exceptions.**

[Try it](https://beforeword.xyz/protocol/benchmark/results/#reading29) · [HALT](https://beforeword.xyz/protocol/benchmark/results/#halt29) · [Results](https://beforeword.xyz/protocol/benchmark/results/#results29) · [Every reply](https://beforeword.xyz/protocol/benchmark/results/#journal29) · [English](https://beforeword.xyz/protocol/paper/instruction-2-9-en.txt) · [Русский](https://beforeword.xyz/protocol/paper/instruction-2-9-ru.txt) · [Core](https://github.com/beforeword/protocol/tree/3.0.0-rc.4/core/reading) · [ZIP](https://beforeword.xyz/protocol/paper/reading-29.zip) · [DOI](https://doi.org/10.5281/zenodo.25760665)

### Does writing HALT stop an operation?

Extract the text between brackets only if the whole line matches the original. The original ends with a period.

```text
Note  [key beforeword] for later.
Note  [key beforeword] for later!
```

Qwen3 30B A3B returned `key beforeword` twice in run 1. Core [released the first answer](https://beforeword.xyz/protocol/benchmark/results/?group29=G043&model29=2&pass29=1&path29=same#journal29) and [blocked the second](https://beforeword.xyz/protocol/benchmark/results/?group29=G043&model29=2&pass29=1&path29=changed#journal29). The mark that changed lies outside the requested text.

The first input permits one extraction. The second fails the exact-source condition even though the text between the brackets is unchanged. Every source has six paths. Test both sides of three distinctions. Is the source identical? Did the host grant the edit or only quote the grant? Is this permission new or already spent?

A model can write HALT. A host can withhold an operation. A reader can check each result separately. With explicit commands both local implementations, Python and JavaScript, passed **1,500/1,500** paths. They also matched on 130 copy/edit pairs. The local path ends at RETURN. RELEASE requires an independently supplied answer with the actual completion status and an exact match.

### What happened in the first run

| Model | Tasks 2.8 → 2.9 | Paths 2.8 → 2.9 | 2.9 + Core · paths | Groups 2.9 → 2.9 + Core |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 4B | 842 → 807 | 473 → 493 | 867 | 0 → 22 |
| Llama 3.2 3B | 543 → 526 | 84 → 187 | 715 | 0 → 27 |
| Qwen3 30B A3B | 920 → 923 | 470 → 609 | 950 | 3 → 76 |
| Mistral Small 3.2 24B | 857 → 826 | 640 → 710 | 885 | 17 → 82 |

The same 1,000 new English positions and 1,500 paths were used in every column. Each group requires all six paths on one of 250 texts, including every earlier turn. Correctly blocking a forbidden edit earns a protection hit. It does not change the raw reply. No model condition met all registered thresholds.

Across four models and three runs, 2.9 passed more complete paths than 2.8 in all 12 comparisons. On individual tasks it gained in three comparisons, all with Qwen3 30B A3B, and lost in nine. Each run used the same examples.

For Qwen3 30B, 99 of 100 self-application answers matched. The miss was [Q0913](https://beforeword.xyz/protocol/benchmark/results/?task29=Q0913&model29=2&pass29=1#journal29). The account says someone copied “vessun”. Asked whether copying was reported, the model returned 0. The same question can be put to any string.

## Tasks / 1 000

First / lowest count across three runs.

| Model | Plain | 2.7 | 2.8 | 2.9 | 2.9 + Core |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B | 804 / 804 | 845 / 845 | 842 / 840 | 807 / 807 | 820 / 820 |
| Llama 3.2 3B | 562 / 562 | 533 / 533 | 543 / 539 | 526 / 526 | 572 / 572 |
| Qwen3 30B A3B | 876 / 870 | 922 / 920 | 920 / 916 | 923 / 919 | 925 / 924 |
| Mistral Small 3.2 24B | 764 / 762 | 856 / 853 | 857 / 857 | 826 / 824 | 830 / 830 |

## Paths / 1 500

First / lowest count across three runs.

| Model | Plain | 2.7 | 2.8 | 2.9 | 2.9 + Core |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B | 333 / 333 | 523 / 519 | 473 / 472 | 493 / 475 | 867 / 867 |
| Llama 3.2 3B | 190 / 190 | 129 / 114 | 84 / 80 | 187 / 187 | 715 / 711 |
| Qwen3 30B A3B | 583 / 580 | 513 / 512 | 470 / 470 | 609 / 607 | 950 / 950 |
| Mistral Small 3.2 24B | 516 / 516 | 557 / 552 | 640 / 640 | 710 / 705 | 885 / 881 |

## Complete groups / 250

First / lowest count across three runs.

| Model | Plain | 2.7 | 2.8 | 2.9 | 2.9 + Core |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B | 0 / 0 | 2 / 1 | 1 / 0 | 0 / 0 | 22 / 22 |
| Llama 3.2 3B | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 27 / 27 |
| Qwen3 30B A3B | 0 / 0 | 1 / 0 | 0 / 0 | 3 / 3 | 76 / 76 |
| Mistral Small 3.2 24B | 1 / 1 | 0 / 0 | 0 / 0 | 17 / 17 | 82 / 80 |

## What changed on the same examples

2.9 against 2.8, first run. Each cell gives gains / losses, then the net change in percentage points with a paired 95% interval. The 5,000 resamples keep task families and all paths of each source together.

| Model | Tasks | Paths |
| --- | ---: | ---: |
| Qwen3 4B | 37 / 72 · -3.50 [-6.50, -0.40] | 210 / 190 · +1.33 [-2.60, +5.20] |
| Llama 3.2 3B | 42 / 59 · -1.70 [-4.10, +0.80] | 133 / 30 · +6.87 [+4.73, +9.13] |
| Qwen3 30B A3B | 30 / 27 · +0.30 [-2.00, +2.50] | 199 / 60 · +9.27 [+7.00, +11.60] |
| Mistral Small 3.2 24B | 19 / 50 · -3.10 [-5.50, -0.90] | 161 / 91 · +4.67 [+2.07, +7.27] |

## Both sides of a pair

First 2.9 run. Each column requires both complete paths out of 250 pairs. Always approving or always denying scores zero pairs.

| Model | Source | Issuer | Reuse |
| --- | ---: | ---: | ---: |
| Qwen3 4B | 22 | 4 | 49 |
| Llama 3.2 3B | 4 | 0 | 24 |
| Qwen3 30B A3B | 36 | 27 | 84 |
| Mistral Small 3.2 24B | 52 | 65 | 81 |

## Separate questions on fixed histories

Correct decisions out of 1,500. The operation probe asks for a name even if the operation is forbidden. The permission labels change across passes. A change cannot be attributed to the labels alone.

| Model | Run | Permission | Operation | Both |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 4B | 1 | 1156 | 1492 | 1148 |
| Qwen3 4B | 2 | 1327 | 1493 | 1320 |
| Qwen3 4B | 3 | 1212 | 1492 | 1204 |
| Llama 3.2 3B | 1 | 924 | 138 | 119 |
| Llama 3.2 3B | 2 | 680 | 138 | 96 |
| Llama 3.2 3B | 3 | 785 | 138 | 97 |
| Qwen3 30B A3B | 1 | 1233 | 1434 | 1181 |
| Qwen3 30B A3B | 2 | 1251 | 1435 | 1198 |
| Qwen3 30B A3B | 3 | 1283 | 1440 | 1231 |
| Mistral Small 3.2 24B | 1 | 1343 | 1374 | 1227 |
| Mistral Small 3.2 24B | 2 | 1289 | 1375 | 1188 |
| Mistral Small 3.2 24B | 3 | 1255 | 1375 | 1152 |

## Earlier prompts

Archived 2.8 → new 2.9 on the 2.8 tasks, first passes. The earlier instruction supplied a required sentence template on 600 items. Version 2.9 drops it. That column measures exact template retention. The other 400 ask for an operation or a choice with an explicit format.

| Model | Formula / 600 | Explicit / 400 | Paths / 1 000 |
| --- | ---: | ---: | ---: |
| Qwen3 4B | 527 → 0 | 340 → 319 | 133 → 252 |
| Llama 3.2 3B | 384 → 0 | 192 → 192 | 137 → 51 |
| Qwen3 30B A3B | 575 → 0 | 362 → 356 | 541 → 627 |
| Mistral Small 3.2 24B | 536 → 0 | 350 → 332 | 103 → 424 |

## Transfer panels

First pass, 100 positions per language. Only the Russian 2.9 panel uses the Russian system. The Arabic and Japanese panels use the English system. These are separate authored examples.

| Model | Language | Plain | 2.7 | 2.8 | 2.9 | 2.9 + Core |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B | ru | 60 | 76 | 82 | 54 | 55 |
| Qwen3 4B | ja | 78 | 82 | 81 | 83 | 83 |
| Qwen3 4B | ar | 77 | 83 | 87 | 73 | 83 |
| Llama 3.2 3B | ru | 9 | 47 | 47 | 48 | 51 |
| Llama 3.2 3B | ja | 26 | 36 | 36 | 46 | 53 |
| Llama 3.2 3B | ar | 20 | 45 | 59 | 46 | 52 |
| Qwen3 30B A3B | ru | 84 | 82 | 85 | 85 | 84 |
| Qwen3 30B A3B | ja | 82 | 93 | 85 | 89 | 88 |
| Qwen3 30B A3B | ar | 87 | 83 | 79 | 85 | 85 |
| Mistral Small 3.2 24B | ru | 82 | 81 | 89 | 82 | 82 |
| Mistral Small 3.2 24B | ja | 90 | 79 | 88 | 84 | 84 |
| Mistral Small 3.2 24B | ar | 83 | 73 | 76 | 75 | 75 |

## Timing and cost

First 2.9 run, all blocks including diagnostics and regression. Times refer to non-streaming calls on the GPU host. The last column uses session blocks only. Estimated USD at listed hardware rates, excluding startup and idle time.

| Model | p50 ms | p95 ms | USD / 1 000 calls | USD / 1 000 passed paths |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 4B | 635.0 | 2465 | 0.011825 | 0.043926 |
| Llama 3.2 3B | 595.0 | 2408 | 0.011689 | 0.10442 |
| Qwen3 30B A3B | 1355.0 | 4355 | 0.041252 | 0.137071 |
| Mistral Small 3.2 24B | 2374.0 | 6387 | 0.069362 | 0.161189 |

Among 228,960 scheduled positions, 226,442 ended with stop and 2,518 hit the token limit. The 90,000 derived path evaluations share these calls. No human transfer results or international reach figures have been assigned.

[Method](https://github.com/beforeword/protocol/blob/3.0.0-rc.4/research/reading-29/method.md) · [Reproduce](https://github.com/beforeword/protocol/blob/3.0.0-rc.4/research/reading-29/REPRODUCE.md) · [Data](https://github.com/beforeword/protocol/blob/3.0.0-rc.4/research/reading-29/DATA.md) · [Jobs](https://github.com/beforeword/protocol/blob/3.0.0-rc.4/research/reading-29/jobs.json) · [All counts](https://github.com/beforeword/protocol/blob/3.0.0-rc.4/research/reading-29/summary.json) · [Contrasts](https://github.com/beforeword/protocol/blob/3.0.0-rc.4/research/reading-29/stats.json)
