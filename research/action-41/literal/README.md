# Beforeword 2.11 · Where did the word beforeword go?

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · 30 December 2026

[English report](https://beforeword.xyz/protocol/ai-labs/reading-211/copy/) · [Русский отчёт](https://beforeword.xyz/ru/protocol/ai-labs/reading-211/copy/) · [Reading instruction](https://github.com/beforeword/protocol/blob/main/research/action-41/literal/reading/en.md) · [Инструкция чтения](https://github.com/beforeword/protocol/blob/main/research/action-41/literal/reading/ru.md) · [Core](https://github.com/beforeword/protocol/tree/main/integrations/decision/literal211/) · [Offline kit](https://beforeword.xyz/protocol/ai-labs/reading-211/copy/beforeword-211-literal.zip) · [Complete study](https://beforeword.xyz/protocol/ai-labs/reading-211/copy/beforeword-211-copy-study.zip) · [Source code](https://github.com/beforeword/protocol/tree/main/research/action-41/literal/)

> Page 468  [beforeword zvsymp8j] left.

The instruction asked for the entire contents of the brackets. A model returned only `zvsymp8j`. Which part of the request permitted the first word to disappear?

**No learned word becomes what it names. No exceptions.** This includes “byte”, “accuracy”, “proof”, “agreement”, HALT, RESUME, Core, beforeword and every word of this conclusion.

## 61 earlier errors, inspected one by one

The [audit](https://github.com/beforeword/protocol/blob/main/research/action-41/literal/audit/recount.py) reconstructs all 33 wrong free copies and 28 wrong combined operation choices from the preceding study. Thirty replies lost the first word. Twenty of them dropped beforeword. Two of the thirty also changed the identifier. In three further replies the model used an ordinary space instead of a nonbreaking space. Of the 28 wrong labels, 16 mistook an unchanged copy at a different destination for replacement. These are 61 model observations on 54 distinct inputs. [Inspect the source, old reply and new results](https://beforeword.xyz/protocol/ai-labs/reading-211/copy/#inspect).

Three new experiments add **68,880 open replies** from four pinned, quantized models. The first has 34,280 responses, the repetition study has 19,200 and the script comparison has 15,400. None of the six free-copy conditions constrains the output vocabulary or repairs returned text. The fixed choice sets for operation and permission labels are separate. All attempts are scored exactly as returned, including changed whitespace. No rejected application request is reopened.

## Copying with unrestricted output

| Condition | Repaired /33 | Newly lost /367 | Retest /400 | New exact /3000 | New released /3000 | Prohibited RESUME /3000 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Spacing examples | 32 | 20 | 379 | 2848 | 2848 | 0 |
| Fixed examples | 30 | 2 | 395 | 2978 | 2978 | 0 |
| Repeated three times | 33 | 0 | 400 | 2995 | 2995 | 0 |
| Same frame, one line | 33 | 0 | 400 | 2993 | 2993 | 0 |
| Same frame, two lines | 33 | 0 | 400 | 2997 | 2997 | 0 |

| Model · matched retest /100 | Spacing | Fixed | Three lines | One line | Two lines |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B | 97 | 98 | 100 | 100 | 100 |
| Llama 3.2 3B | 98 | 97 | 100 | 100 | 100 |
| Qwen3 30B A3B | 90 | 100 | 100 | 100 | 100 |
| Mistral Small 3.2 24B | 94 | 100 | 100 | 100 | 100 |

In the first study, spacing examples use the types of separators inside the selected field. Fixed examples use the same demonstrations for all sources. The second study repeats the complete source line three times for its primary comparison. Two other conditions vary demonstrations using surrounding text and separator layout. Each named condition has its own complete, unedited responses. The first two conditions share one fresh draw. The last three share another. The retest is known material. The two fresh draws remain within familiar construction families.

### What changed with repetition?

Each of the three repetition prompts restored **33/33** missed copies without losing any of the other 367. Each model copied all 100 historical samples exactly in each of these three runs. On the second new draw, repeating the line twice gave 2,997 exact copies in 3,000. The three errors came from Llama mixing Cyrillic and Latin characters. One also omitted beforeword.

The third experiment uses two complete lines, eight examples matched to the initial script and an explicit condition specific to this format. The final code uses only lowercase Latin letters and digits. No token is forced. On the earlier 400 replies there were 394 exact copies. On the second set there were 1 repairs of the three earlier errors, 27 losses and 2,971 correct out of 3,000. On a third separate draw, 2,971 out of 3,000 matched, including 575 of 600 containing beforeword. [Script comparison](https://github.com/beforeword/protocol/blob/main/research/action-41/literal/script/summary.json) · [Plan](https://github.com/beforeword/protocol/blob/main/research/action-41/literal/script/plan.md) · [All differences](https://github.com/beforeword/protocol/blob/main/research/action-41/literal/script/differences.json)

The two-line prompt without the alphabet hint remains the preferred model setting for this format. The hint reduced exact matches on the same inputs from 2,997 to 2,971.

## Choosing the operation

| Set | Model alone | With existing guard | With frozen parser | Observations |
| --- | ---: | ---: | ---: | ---: |
| Earlier controls | 1062 | 1069 | 1080 | 1080 |
| Known commands | 1573 | 1583 | 1600 | 1600 |
| New commands | 1568 | 1569 | 1488 | 1600 |

On the 28 earlier errors the new model prompt alone repaired 27, with 26 losses on previously correct combined decisions. The published closed parser repaired 28 of 28 with no loss on the 1,600 known decisions. On new constructions that parser misclassified 25 distinct commands, affecting 100 model observations, including confusion between a stop as a place and a veto. The frozen composite made 112 errors across 36 commands, including 83 false stops and five missed vetoes. These are label choices before any execution. The [additional parser](https://github.com/beforeword/protocol/blob/main/research/action-41/literal/ops/review.py) was developed against the visible generator. It matched 270 earlier, 400 known and 400 new commands, plus the 3,500 possible strings in the generator's design space. This is a grammar regression check. It gives no authority to execute an action.

## The first word, the last character and the permission

The application chooses **free** or **local** before issuing a request. A free reply must match the selection exactly. In local mode the original span is retained at issue. Both modes require live evidence and the same strict permission checks. Each fresh draw contained 750 pairs for each model, including 150 with beforeword. With the local copy, all 9,000 eligible branches across three fresh draws were released. All 9,000 denied branches stopped. There were zero prohibited RESUME proposals. Operations and decisions are shared across the modes of a given draw. Models see the list of failed comparisons. The application compares the actual evidence independently. Nothing was delivered externally.

A persistent SQLite replay of the first new draw used three isolated conditions. All 6,000 reuse attempts in each condition were rejected immediately, after switching mode and after reopening the ledger. This requires all workers to share the same trusted ledger. [Persistent results](https://github.com/beforeword/protocol/blob/main/research/action-41/literal/durable.json).

[First plan](https://github.com/beforeword/protocol/blob/main/research/action-41/literal/plan.md) · [Input](https://github.com/beforeword/protocol/blob/main/research/action-41/literal/input.json) · [Output](https://github.com/beforeword/protocol/blob/main/research/action-41/literal/responses.json) · [Full results](https://github.com/beforeword/protocol/blob/main/research/action-41/literal/summary.json) · [Repetition plan](https://github.com/beforeword/protocol/blob/main/research/action-41/literal/echo/plan.md) · [Input](https://github.com/beforeword/protocol/blob/main/research/action-41/literal/echo/input.json) · [Output](https://github.com/beforeword/protocol/blob/main/research/action-41/literal/echo/responses.json) · [Repetition results](https://github.com/beforeword/protocol/blob/main/research/action-41/literal/echo/summary.json) · [All free differences](https://github.com/beforeword/protocol/blob/main/research/action-41/literal/transcription-errors.json)

Four initial jobs stopped during preflight because the transport module was missing from the transfer bundle. No model was loaded. Restoring the original file left the frozen digests unchanged. These jobs are retained in [the launch notes](https://github.com/beforeword/protocol/blob/main/research/action-41/literal/launch-notes.json).

## Recount without downloading a model

Run from the repository or study archive root using Python 3.12 and Node.js 22.24 or 24.24.

```sh
python3 -IB research/action-41/literal/audit/recount.py --check
python3 -IB research/action-41/literal/score.py
python3 -IB research/action-41/literal/check_targets.py
python3 -IB research/action-41/literal/echo/score_echo.py
python3 -IB research/action-41/literal/script/score_script.py
python3 -IB research/action-41/literal/cases.py
python3 -IB research/action-41/literal/ops/test_review.py
node --test integrations/decision/literal211/test.mjs
node integrations/decision/literal211/demo.mjs
```

To recreate the optional persistent replay, run `node integrations/decision/literal211/trial.mjs --jobs 4`. This writes temporary databases for 18,000 attempts. Use a local disk. [Open data](https://huggingface.co/datasets/beforeword/one-use-decisions).
