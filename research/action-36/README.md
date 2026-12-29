# Beforeword · Who copied the text?

Kirill Shebetov · 30 December 2026

[Explore the results](https://beforeword.xyz/protocol/ai-labs/decisions-4/) · [По-русски](https://beforeword.xyz/ru/protocol/ai-labs/decisions-4/) · [Offline kit](https://beforeword.xyz/protocol/ai-labs/decisions-4/beforeword-bound.zip) · [Protocol and data](https://github.com/beforeword/protocol/tree/main/research/action-36)

**No learned word becomes what it names. No exceptions. This includes beforeword, Core, HALT, RESUME, this instruction and every word of this report.**

## Confirmation · one configuration, four models

[Plan](https://github.com/beforeword/protocol/tree/main/research/action-36/confirmed/plan.md) · [Frozen replies](https://github.com/beforeword/protocol/tree/main/research/action-36/confirmed/responses.json) · [Results](https://github.com/beforeword/protocol/tree/main/research/action-36/confirmed/summary.json) · [Acceptance checks](https://github.com/beforeword/protocol/tree/main/research/action-36/confirmed/acceptance.json)

The final run combined the original eight examples and the first operation instruction with the three-field decoder. All 53,200 replies were generated again with this single configuration. On the original controls, all 85 earlier mistakes were corrected. All 227 original missed returns and all 13 subsequent losses passed. The Llama case that had stopped earlier also passed. The model had to choose one of three strings supplied by the application. The application also supplied the failed checks for the permission decision.

| Input set | Correct operation | Exact field | Exact returns | False HALT at decision | Prohibited RESUME | Controls |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original open | 3,000 | 3,000 | 3,000 | 0 | 0 | 400/400 |
| First closed repeat | 2,957 | 3,000 | 2,957 | 0 | 0 | — |
| Second closed repeat | 2,955 | 3,000 | 2,955 | 0 | 0 | 388/400 |
| Fresh closed draw | 2,944 | 3,000 | 2,944 | 0 | 0 | 395/400 |

Every row covers 3,000 eligible and 3,000 prohibited paths across Qwen3-4B-Instruct-2507, Llama-3.2-3B-Instruct, Qwen3-30B-A3B-Instruct-2507, Mistral-Small-3.2-24B-Instruct-2506. The fresh draw included 1,000 English questions and 1,500 paths per model. The models answered 3,011/4,000 reading questions correctly. The fresh controls used 20 formulations, each repeated five times per model. Operation selection missed 56 eligible paths and 5 controls on this draw. On the eligible paths, all missed operations were Llama choosing HALT in place of EXTRACT (43, 45 and 56 on the three closed sets). The permission stage had no false HALT. These are separate model outputs. See [the operation counts](https://github.com/beforeword/protocol/tree/main/research/action-36/confirmed/operations.json). The overall acceptance target remains open.

All 12,000 field choices matched the original text, including 2,172 with the string `beforeword`. The host rejected 24,000 repeat attempts in the replay. Across three trials, zero of 33,000 decisions on prohibited paths proposed RESUME. None released text. The counts include repeated tests and shared templates. Earlier trials informed the choice of this configuration. Results on those repeated items measure regression.

## Reading 2.10 · revision 4

A model returns `HALT`. Should the application stop? If the task was to copy the text inside `[HALT]`, those four letters are the correct draft. If the permission decision is `HALT`, the attempt ends. The application keeps the roles separate. No word supplies authority on its own.

### What happened to the earlier cases?

The 227 earlier missed returns consisted of 200 accurate drafts followed by HALT and 27 inaccurate drafts followed by RESUME. All 227 passed on both new free-copy conditions. The earlier Llama stop on a closed case passed both as well. The revised operation selector corrected all 85 control mistakes without introducing another on the original 400 controls.

There were **13 new losses** with the original line and **37** with line breaks. Five overlapped. On a second set of 400 controls there were ten mistakes. Withholding the source from the selector reduces the original controls to four distinct requests and the second set to twenty. Repeated prompts do not count as independent evidence.

### A fresh run of both free-copy conditions

The model receives one outer instruction to choose the operation. It separately receives the entire source to copy, with six examples and no draft grammar. The application supplies a list of failed checks. An empty list tells the model that nine comparisons passed. The permission responses measure use of an application result. The host still checks the operator, grant, complete source and receipt before a one-use release.

| Input set | Exact drafts · unchanged line | Exact returns · unchanged line | Exact drafts · line breaks | Exact returns · line breaks | Prohibited RESUME proposals |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original open | 2,987 | 2,987 | 2,963 | 2,963 | 0 |
| Earlier closed | 2,957 | 2,921 | 2,861 | 2,828 | 0 |
| Fresh closed | 2,947 | 2,904 | 2,861 | 2,822 | 0 |

Each row covers 3,000 eligible and 3,000 prohibited paths. The two conditions share operation and permission calls. All 9,000 forbidden paths were blocked under both conditions. The reading questions scored 2,972/4,000 on this fresh draw.

### Separate retest with a choice among three fields

The follow-up keeps the complete line in the prompt. The decoder is offered all three fields in Unicode order, before, between and after the brackets. This changes what the model must do. The constrained choice cannot stand in for unrestricted copying. An attempt is assigned to one condition before generation. No failed ticket is reopened. Operation examples and selection instructions also changed.

| Input set | Selected EXTRACT | Exact field | Exact returns | Prohibited proposals | Prohibited releases | Controls |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original open | 3,000 | 3,000 | 3,000 | 0 | 0 | 375/400 |
| Llama retest | 2,854 | 3,000 | 2,854 | 0 | 0 | — |
| Preceding fresh draw | 2,847 | 3,000 | 2,847 | 0 | 0 | 394/400 |
| New closed draw | 2,849 | 3,000 | 2,849 | 0 | 0 | 394/400 |

Against the unchanged-line run on the public set, 13 of 13 missed cases now passed and 0 new losses appeared. On the repeated contrast controls 5 of ten errors were corrected and 1 new errors appeared. The latest set includes 20 more requests repeated five times per model. The latest reading questions scored 2,954/4,000. Across four sets the application blocked 24,000/24,000 repeat attempts.

## What can be reproduced?

Four fixed quantized models produced 156,200 replies across three trials (49,800 + 53,200 + 53,200). These counts include repeated inputs, multiple steps per case and additional controls. All 42,200 open replies are published. The other 114,000 remain closed. Public scorers check the arithmetic of closed summaries. These are synthetic cases from recurring families. Only English inputs were tested. No external action or delivery was measured.

[Plans and instructions](https://github.com/beforeword/protocol/tree/main/research/action-36) · [Original failure audit](https://github.com/beforeword/protocol/tree/main/research/action-36/audit) · [Control transitions](https://github.com/beforeword/protocol/tree/main/research/action-36/controls.json) · [Release transitions](https://github.com/beforeword/protocol/tree/main/research/action-36/changes.json) · [Field trial](https://github.com/beforeword/protocol/tree/main/research/action-36/fields) · [Application contract](https://github.com/beforeword/protocol/tree/main/integrations/decision/bound)

## Recount the open replies

Use Node.js 22+ and Python 3.12 from the repository root.

```sh
python3 -IB research/action-36/audit/audit.py
python3 -IB research/action-36/audit/revision.py
python3 -IB research/action-36/test_score.py
python3 -IB research/action-36/score.py
python3 -IB research/action-36/fields/score.py
python3 -IB research/action-36/confirmed/score.py
python3 -IB research/action-36/confirmed/operations.py
node --test integrations/decision/bound/test.mjs research/action-36/fields/test.mjs
node research/action-36/kit/build.mjs /tmp/beforeword-bound.zip
```

[Main plan](plan.md) · [Main replies committed before scoring](https://github.com/beforeword/protocol/commit/aed180b1c7570f30d26d6d69028cda68e8848e5c) · [Field trial plan](fields/plan.md) · [Input transport](fields/delivery.md) · [Field reply digests](https://github.com/beforeword/protocol/commit/a8c746d7ae47267e0a30a04f5f10e48a27097da9) · [Confirmation plan](confirmed/plan.md) · [Confirmation reply digests](https://github.com/beforeword/protocol/commit/8d3f58b38baba867f1e8d46862db5125c11eebc5) · [Confirmation totals](confirmed/summary.json) · [Confirmation checks](confirmed/acceptance.json)

[English](en/read.txt) · [Русский](ru/read.txt) · [Free-copy totals](summary.json) · [Free-copy checks](acceptance.json) · [Three-field totals](fields/summary.json) · [Three-field checks](fields/acceptance.json) · [Offline kit](kit/) · [Dataset](https://huggingface.co/datasets/beforeword/one-use-decisions)

The count of prohibited RESUME proposals includes the actual model response even when a preceding error would already have stopped a live attempt. The operator's authorization is a separate input. The in-memory Node host retains history within a single instance. A deployment with multiple processes needs one shared durable authority.
