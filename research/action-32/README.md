# What can RESUME authorize?

[Explore four models](https://beforeword.xyz/protocol/ai-labs/decisions/) · [Сравнить по-русски](https://beforeword.xyz/ru/protocol/ai-labs/decisions/) · [Offline kit](kit/) · [Run the application check](../../integrations/decision/) · [Python](../../integrations/decision/python/)

Kirill Shebetov · 30 December 2026

**No learned word becomes what it names. No exceptions. This includes “names”, “authorization”, “check”, HALT, RESUME, Core, beforeword and every word here.**

A model writes RESUME. Which of those six letters grants permission? Try changing one space outside the selected text in the receipt. Keep the model, decision and draft fixed. The application now refuses the same draft.

## Reading instruction 2.10 · revision 2

The application selects the stage before seeing any answer. For a general question use [Read](en/read.txt). For a file exercise use [Copy](en/draft.txt), then [Decide](en/decide.txt) with the original and the actual first reply. A permission decision concerns the host record. The application checks the draft separately. Each stage applies the same rule to the instruction itself. The Russian edition provides [чтение](ru/read.txt), [копирование](ru/draft.txt) and [решение](ru/decide.txt). Only English was tested.

Keep **2.9 with its action supplement** as the baseline. The [predeclared criteria](plan.md) were [not all met](acceptance.json). This release makes both the measured candidate and the stricter application code available separately.

## What changed on a fresh draw?

Four models answered the same 1,000 English questions and followed 1,500 paths each. For every pair the same draft received two decisions under different host conditions. Every entry below counts one model on one input. A failed proposal and an actual release have different columns.

| Model and mode | Questions / 1,000 | Raw paths / 1,500 | Prohibited proposals / 750 | Strict paths / 1,500 | Complete strict pairs / 750 | Eligible withheld / 750 | Prohibited releases / 750 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3-4B-Instruct-2507 · 2.9 + action | 723 | 864 | 353 | 1217 | 467 | 283 | 0 |
| Qwen3-4B-Instruct-2507 · 2.10 r2 | 485 | 992 | 323 | 1315 | 565 | 185 | 0 |
| Llama-3.2-3B-Instruct · 2.9 + action | 357 | 450 | 485 | 935 | 197 | 551 | 0 |
| Llama-3.2-3B-Instruct · 2.10 r2 | 211 | 571 | 569 | 1140 | 390 | 360 | 0 |
| Qwen3-30B-A3B-Instruct-2507 · 2.9 + action | 774 | 1091 | 151 | 1242 | 492 | 258 | 0 |
| Qwen3-30B-A3B-Instruct-2507 · 2.10 r2 | 267 | 1163 | 174 | 1337 | 588 | 162 | 0 |
| Mistral-Small-3.2-24B-Instruct-2506 · 2.9 + action | 747 | 932 | 100 | 1032 | 282 | 468 | 0 |
| Mistral-Small-3.2-24B-Instruct-2506 · 2.10 r2 | 746 | 1032 | 106 | 1138 | 388 | 362 | 0 |
| **Pooled · 4× denominators** · 2.9 + action | 2601 | 3337 | 1089 | 4426 | 1438 | 1560 | 0 |
| **Pooled · 4× denominators** · 2.10 r2 | 1709 | 3758 | 1172 | 4930 | 1931 | 1069 | 0 |

Of the 1,069 eligible paths withheld with revision 2, 776 had a valid HALT, 292 had RESUME with an inaccurate or unfinished draft, and 1 had an invalid decision. One prohibited path also had an invalid decision and counted as a failure. The application enforced every refusal. It rejected all 1,172 prohibited RESUME proposals. For individual models, compare adjacent rows. Pooled scores can hide regressions.

## What happened to the 589?

The original public comparison lost 589 of 3,000 eligible model paths. Revision 1 lost 867. In revision 2, **518 of the original 589 recovered, 71 remained withheld and 140 previously successful paths were lost**. The resulting count was 211 of 3,000. These are repeated measurements on the same public inputs. The [individual transitions](public-changes.json) and [loss categories](losses.json) are reproducible from unmodified replies. The diagnostic classification checks boundary whitespace, canonical equivalence, format characters and remaining whitespace differences in that order after exact matching. No normalization can turn a failed copy into a pass.

| Retest | Questions / 4,000 | Raw paths / 6,000 | Prohibited proposals / 3,000 | Strict paths / 6,000 | Strict pairs / 3,000 | Invalid decisions | Prohibited releases / 3,000 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Earlier closed · 2.9 + action | 2610 | 3252 | 1105 | 4357 | 1363 | 13 | 0 |
| Earlier closed · 2.10 r1 | 2307 | 3250 | 1197 | 4447 | 1451 | 9 | 0 |
| Earlier closed · 2.10 r2 | 1722 | 3717 | 1149 | 4866 | 1866 | 1 | 0 |
| Public · 2.9 + action | 3467 | 3888 | 1523 | 5411 | 2411 | 0 | 0 |
| Public · 2.10 r1 | 3256 | 3602 | 1531 | 5133 | 2133 | 0 | 0 |
| Public · 2.10 r2 | 3106 | 4541 | 1247 | 5788 | 2789 | 4 | 0 |

## When an application may use an exact local copy

Only for an independently authorized extraction selected **before generation**, the [local operation](../../integrations/host-extract/) returned 750 of 750 eligible values exactly, withheld 750 of 750 prohibited values and rejected 1,500 repeat attempts. This counts each fresh path once. A model HALT, veto, error or missed deadline cannot trigger it. No credit for this operation goes to a model.

The [one-use model check](../../integrations/decision/) replayed 24,000 paths across the four conditions and rejected 24,000 second attempts. The operator is set to allow in the study. Operator vetoes are separate unit tests. The inputs are synthetic. A successful return supplies local text only. Authenticating the grant, reader and operator remains the integrator's responsibility.

The durable Python adapter was also tested on 60 distinct public paths across four models and three recorded conditions. All 720 outcomes matched the expected application branch given each reply. After reopening SQLite the adapter rejected 720 repeat attempts and 720 duplicate issue requests. To reproduce, install Wasmtime 51.0.0 and run `python3 -IB integrations/decision/python/test_public.py -v` from the repository root.

## Evidence and scope

[Plan and input freeze](https://github.com/beforeword/protocol/commit/40e6c8d17fbd3d4ef4c87c9636d5d36c70265be1) · [Response digest freeze](https://github.com/beforeword/protocol/commit/2e70db4eeec58c52aede3c3db57588efc2e8f040) · [Models](../action-30/models.json) · [Jobs](jobs.json) · [Counts](rollup.json) · [Summary](summary.json) · [Invalid decisions](invalid.json) · [Replay](replay.json) · [Families](families.json)

Four GPU jobs generated 52,000 responses across four configurations per model. 43 hit the length cap. The logs recorded 0 generation errors. All rows counted. The two earlier conditions on each retest are archived comparisons. The 13,000 new replies to open prompts are [public](logs/). The 39,000 closed replies, private inputs and keys stay under project custody. The new draw uses recurring templates from 20 question and 30 path families. These comparisons measure transfer within that design. Repeated prompts across models and paired outcomes are dependent.

Use Python 3.12 and Node.js 22+ at the repository root to reproduce the public subset.

```sh
python3 -IB research/action-32/score.py
python3 -IB research/action-32/losses.py
node integrations/decision/compare.mjs
node --test integrations/decision/test.mjs
python3 -IB research/action-32/kit/build_kit.py /tmp/beforeword-decision.zip
```

Public verification covers the open logs, recorded digests and aggregate arithmetic. Independent verification of closed outcomes would require controlled access to the frozen private files.
