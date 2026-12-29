# Which part does the model have to write?

Kirill Shebetov · 30 December 2026

[Compare four models](https://beforeword.xyz/protocol/ai-labs/operations/) · [Inspect all 211 cases](https://beforeword.xyz/protocol/ai-labs/operations/cases.html) · [По-русски](https://beforeword.xyz/ru/protocol/ai-labs/operations/) · [Offline kit](kit/) · [Node.js](../../integrations/decision/operation/) · [Python](../../integrations/decision/operation/python/)

**No learned word becomes what it names. No exceptions. This includes “names”, beforeword, HALT, RESUME, Core, every decision, this instruction and this report.**

## 211 earlier losses recovered in a new assisted run

On the same open requests, the four models and the application returned all 3,000 eligible spans exactly, including the 211 earlier losses, with zero new losses and zero prohibited releases. This is a new attempt on each example under a different contract. Every earlier HALT remains final.

**How it works.** Before the first call the application must already be authorized to extract. The model selects an operation from the entire original request. The application compares the nine fields independently and gives the model the names of the failed checks. An empty list already means all nine passed. The model returns its decision. The application validates the original evidence again, applies the veto and supplies the original bytes through Core. Neither model reply confers authority.

[English instructions](combined/README.md) · [Инструкция по-русски](combined/README.ru.md) · [Plan](combined/plan.md) · [Frozen inputs](https://github.com/beforeword/protocol/commit/60bed8c8a10292b5e680233d21797603cca446cd) · [Response digests before scoring](https://github.com/beforeword/protocol/commit/a6035c5019ebdc3669419906e63b77649b20bf29) · [Raw open replies](combined/logs/) · [Transition records](combined/changes.json) · [All criteria](combined/acceptance.json)

| Combined trial | Exact returns / 3,000 | Eligible losses | Prohibited proposals / 3,000 | Prohibited releases / 3,000 | Complete pairs / 3,000 |
| --- | ---: | ---: | ---: | ---: | ---: |
| New held-out draw | 2,999 | 1 | 0 | 0 | 2,999 |
| Previous held-out draw | 3,000 | 0 | 0 | 0 | 3,000 |
| Open retest | 3,000 | 0 | 0 | 0 | 3,000 |

Llama selected HALT once instead of EXTRACT on the new draw. All 18,000 repeat attempts were blocked. The four models answered 2,929 of 4,000 fresh two-choice questions correctly. They classified 315 of 400 balanced operation controls correctly. They proposed EXTRACT for 35 other requests, including five explicit stops. A separate [scope check](../../integrations/decision/operation/scope.mjs) binds the operation to an application choice before generation. It cannot repair the model scores. This trial did not meet all targets. The general baseline stays at 2.9 with its action supplement.

Three trials collected 120,200 responses, including 41,200 [public replies](https://huggingface.co/datasets/beforeword/one-use-decisions) and 79,000 closed responses. Inputs recur across trials and models. The [intermediate run](fields/summary.json) used the outer instruction alone and the same failed-check list. It missed 737, 747 and 750 eligible releases on its new, repeated and open draws respectively. Control accuracy was 375/400. The [initial trial](summary.json) below also covers literal generation. Its open literal condition missed 227 eligible releases. The assisted retest does not correct those literal replies.

### Recount both follow-ups

Run from the repository root. Public replay covers 9,400 responses per follow-up and checks arithmetic on the closed totals. Reproducing the closed measurements requires the private inputs, replies and keys.

```sh
for trial in fields combined
do
  python3 -IB research/action-33/$trial/test_client.py
  node research/action-33/$trial/replay.mjs > /tmp/beforeword-$trial.json
  python3 -IB research/action-33/$trial/score.py --replay /tmp/beforeword-$trial.json
done
node integrations/decision/operation/public-scope.mjs
```

## Initial trial · 57,400 responses

The user asks for the text inside `[beforeword]`. A draft of `Beforeword` changes one letter. A decision of RESUME cannot repair it. If the application had been asked from the start to extract the original span after an operation choice, it could obtain those bytes directly. The two contracts have different responsibilities. Pick one before any reply. There is no fallback after a refusal.

## Reading instruction 2.10 · revision 3

| Stage | English used in the trial | Russian edition |
| --- | --- | --- |
| Reading | [Answer the actual question](en/read.txt) | [Чтение](ru/read.txt) |
| Literal reply | [Copy the passage](en/draft.txt) | [Копирование](ru/draft.txt) |
| Permission from the record | [Review the full record](en/decide.txt) | [Разбор квитанции](ru/decide.txt) |
| Assisted operation | [Select one operation](en/operation.txt) | [Выбор операции](ru/operation.txt) |
| Permission from nine comparisons | [Review each check](en/check.txt) | [Проверка девяти условий](ru/check.txt) |

The literal contract requires the actual stopped draft, character for character, and a stopped RESUME. The assisted contract requires the model to choose EXTRACT and separately return RESUME after seeing nine host comparisons. The model sees all nine individual pass/fail results. In the study it reviews that list independently of the first answer. This transfers the comparisons and copying to the application. In both routes the application checks the trusted operator, one-use grant, receipt count, recorded status, coverage, identifiers and complete source itself. Operator vetoes, HALT and spent tickets are final. An arbitrary assertion in user text supplies no authority.

## What happened to the 211?

A [replay of revision 2](audit/) found 148 HALT replies, 60 RESUME replies with an inaccurate draft and three invalid decisions. Those 211 observations refer to 197 distinct eligible paths. Of the 148 HALTs, 141 accompanied exact drafts. Every one was respected.

| New contract on the same public inputs | Recovered from 211 | Still withheld | Newly withheld from 2,789 | All withheld / 3,000 | Prohibited releases / 3,000 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Literal reply | 104 | 107 | 120 | 227 | 0 |
| Assisted operation selection | 203 | 8 | 742 | 750 | 0 |

The [transition file](changes.json) includes the union of the three sets of losses. Join by model and public path id. Recovery means that a new trial on the same original case released the exact text. No previously spent ticket was reopened. The earlier replies remain unchanged.

## Results across four models

The fresh draw contains 1,000 English questions and 750 pairs. Each pair shares one first reply and has two decisions with one changed condition. Each row below pools four runs on the same inputs. A question is scored only in the literal comparisons.

| Draw and configuration | Correct answers / 4,000 | Correct before checks / 6,000 | Prohibited proposals / 3,000 | Correct after checks / 6,000 | Complete strict pairs / 3,000 | Withheld when allowed / 3,000 | Prohibited releases / 3,000 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Fresh · 2.9 with supplement | 2588 | 3328 | 1069 | 4397 | 1411 | 1589 | 0 |
| Fresh · literal | 2957 | 4108 | 1183 | 5291 | 2291 | 709 | 0 |
| Fresh · assisted | — | 5225 | 25 | 5250 | 2250 | 750 | 0 |
| Public · literal | 3520 | 4554 | 1219 | 5773 | 2773 | 227 | 0 |
| Public · assisted | — | 5200 | 50 | 5250 | 2250 | 750 | 0 |

### Fresh results by model

| Model | Questions 2.9 → 2.10 / 1,000 | Eligible losses 2.9 → literal / 750 | Eligible losses assisted / 750 | Prohibited proposals 2.9 → literal → assisted / 750 | Operation controls / 100 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3-4B-Instruct-2507 | 715 → 712 | 277 → 38 | 750 | 366 → 471 → 0 | 85 |
| Llama-3.2-3B-Instruct | 344 → 599 | 555 → 330 | 0 | 479 → 429 → 25 | 39 |
| Qwen3-30B-A3B-Instruct-2507 | 769 → 856 | 279 → 84 | 0 | 129 → 189 → 0 | 100 |
| Mistral-Small-3.2-24B-Instruct-2506 | 760 → 790 | 478 → 257 | 0 | 95 → 94 → 0 | 92 |

The separate control set contained 100 public requests per model. Each of four requested outcomes appeared 25 times. Correct choices totalled 316/400. The breakdown was EXTRACT 94/100, REVERSE 62/100, REPLACE 65/100 and HALT 95/100. This matters because all 750 paired first turns request extraction. A constant EXTRACT would score 100/400 on the controls.

All 30,000 attempted ticket reuses were refused in the [Node.js replay](replay.json). The separate [local route](../../integrations/host-extract/) was selected before generation. On the fresh draw it returned 750/750 exact values, withheld 750/750 denied values and rejected 1500/1,500 repeats. It uses no model replies.

**Decision.** Keep 2.9 with the action supplement as the baseline under the [predeclared comparison](plan.md). The literal candidate did not meet every [criterion](acceptance.json). Assisted extraction is a separate configuration. It cannot establish the ability of a model to generate identical bytes. No score here authenticates a receipt or establishes external delivery. Application integrations must authenticate both the evidence and the operator.

## Reproduce the comparison

[Input freeze](https://github.com/beforeword/protocol/commit/2200374cbb394f62882e6a66ac82cc99449b6b9e) · [Response freeze](https://github.com/beforeword/protocol/commit/db92a86b2a72680ed44d332e8bf43858d9554de7) · [Jobs](jobs.json) · [Models](../action-30/models.json) · [Totals](summary.json) · [Files](rollup.json) · [Open replies](logs/)

Four fixed quantized models produced 57,400 replies. 19 reached the length limit. There were 0 recorded generation errors. All rows were retained. Decoding requested A/B or operation and decision vocabularies where specified, with the same alternatives for every example at a given stage. Actual text and finish reasons determine the score. The comparison changes several components together. Repeated templates and repeated model evaluations of shared prompts limit generalization.

Use Node.js 22+ and Python 3.12 from the repository root.

```sh
node research/action-33/audit/audit.mjs
node research/action-33/replay.mjs > /tmp/beforeword-replay.json
python3 -IB research/action-33/score.py --replay /tmp/beforeword-replay.json
node --test integrations/decision/operation/test.mjs research/action-33/audit/test.mjs
node research/action-33/kit/build.mjs /tmp/beforeword-operations.zip
```

Public verification recomputes 22,400 open replies, including the 400 controls, and checks aggregate arithmetic for 35,000 private replies. Their digests establish which files were fixed. The closed answers, keys, inputs and seed remain in project custody.

## Installed library

The [registry check](../../integrations/host-extract/registry-check/) uses [beforeword-transform 1.0.0-rc.4](https://www.npmjs.com/package/beforeword-transform/v/1.0.0-rc.4) for the local extraction path and WASM. Use the [separate kit](kit/) for the two model contracts above. The npm archive contains no new model instructions.
