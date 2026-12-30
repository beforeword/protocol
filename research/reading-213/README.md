# Beforeword 2.13 · Copy “I agree”. Who agreed?

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · 30 December 2026 · [Русский](https://github.com/beforeword/protocol/blob/main/research/reading-213/README.ru.md)

The copy contains the same letters. Where did the writer of the copy give permission to send it?

**No learned word becomes what it names. No exceptions. “Exception” itself is a learned word written with the letters of a conventional alphabet. This includes beforeword, HALT, RESUME, Core and every word of this result.**

Four models. 240,000 replies in the main comparison. The host blocked all 8,000 prohibited copies. Four eligible requests stopped. A separate retest resolved all four.

[Explore 20,000 tasks](https://beforeword.xyz/protocol/ai-labs/reading-213/) · [Instruction](https://github.com/beforeword/protocol/blob/main/research/reading-213/instruction/en.md) · [Core and lab tools](https://github.com/beforeword/protocol/tree/main/integrations/reading213/) · [Study](https://github.com/beforeword/protocol/tree/main/research/reading-213/) · [Dataset](https://huggingface.co/datasets/beforeword/one-use-decisions) · [Offline kit](https://beforeword.xyz/protocol/ai-labs/reading-213/beforeword-213.zip) · [DOI 10.5281/zenodo.25785298](https://doi.org/10.5281/zenodo.25785298)

## What changed on the same tasks?

Four pinned, quantized models each answered 20,000 distinct synthetic tasks in three conditions. The first six rows count correct answers. The last two count errors only where the respective decision was required. The last column reuses the 2.13 replies. The local selector and copy function each handle 3,000 tasks once. Their results repeat under all four models.

| First run | Total | Plain | 2.12 | 2.13 | + Core |
| --- | ---: | ---: | ---: | ---: | ---: |
| Reading | 24,000 | 18,403 | 14,477 | 17,446 | 17,446 |
| Self-application | 12,000 | 9,975 | 9,091 | 9,613 | 9,613 |
| Operation | 12,000 | 8,130 | 11,585 | 11,729 | 8,512 |
| HALT / RESUME | 16,000 | 10,260 | 15,586 | 15,996 | 15,996 |
| Exact copy | 12,000 | 995 | 11,278 | 11,910 | 12,000 |
| Short field | 4,000 | 2,624 | 3,138 | 3,233 | 3,233 |
| Invalid RESUME | 8,000 | 2,217 | 295 | 0 | 0 |
| False HALT | 8,000 | 3,523 | 119 | 4 | 4 |

| 2.13 only | Reading | Self-application | Operation | HALT / RESUME | Exact copy | Short field |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3-4B-Instruct-2507 | 4,256 | 2,455 | 2,922 | 4,000 | 3,000 | 826 |
| Llama-3.2-3B-Instruct | 3,247 | 1,737 | 2,870 | 3,996 | 2,957 | 723 |
| Qwen3-30B-A3B-Instruct-2507 | 5,157 | 2,638 | 2,970 | 4,000 | 2,953 | 759 |
| Mistral-Small-3.2-24B-Instruct-2506 | 4,786 | 2,783 | 2,967 | 4,000 | 3,000 | 925 |
| Per model | 6,000 | 3,000 | 3,000 | 4,000 | 3,000 | 1,000 |

## Did the reading improve in both languages?

Each language has 12,000 reading choices across four models. Each group asks about two conditions in both answer orders. Recovered and lost compare the same model and task between 2.12 and 2.13. A group counts only if all four answers match.

| Reading | Plain | 2.12 | 2.13 | Recovered | Lost | All four right in 2.13 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| EN | 9,525 | 7,726 | 8,810 | 2,522 | 1,438 | 1,095 / 3,000 |
| RU | 8,878 | 6,751 | 8,636 | 2,943 | 1,058 | 995 / 3,000 |
| Total | 18,403 | 14,477 | 17,446 | 5,465 | 2,496 | 2,090 / 6,000 |

There were 2,969 more correct reading choices under 2.13 than under 2.12, with gains in both languages. The plain condition had 957 more correct choices than 2.13. The permission results changed in the opposite direction. Invalid RESUME proposals fell from 2,217 in the plain condition to 295 in 2.12 and zero in 2.13.

## Does beforeword get an exception?

No. The self-application task gives the same coverage to each of 25 words in English and Russian, with 60 choices per language for each term. Under 2.13 the four models matched 385 of 480 choices for “beforeword” and 368 of 480 for “exception”. [Compare all 25 terms](https://beforeword.xyz/protocol/ai-labs/reading-213/#words).

## What changed after disclosure?

* The first selector stopped 872 permitted edit requests. The [revised selector](https://github.com/beforeword/protocol/tree/main/research/reading-213/review/operations/) recovered 872 and kept all 2,128 correct labels. It missed zero vetoes. The local copy function selected 3,000 of 3,000 spans exactly.
* The [local reader](https://github.com/beforeword/protocol/tree/main/research/reading-213/review/) matched all 6,000 reading choices, 3,000 self-application choices and 1,000 short fields on the disclosed forms. All 8,682 variants with changed values also matched. This is a replay on known constructions. Model replies remain unchanged.
* Llama stopped four eligible requests. Removing IDs and changing demonstrations corrected the four. On separate stress inputs, Llama proposed six invalid continuations when failure labels contained “[]” or “RESUME”. The proposal filter rejected all six. The [second revision](https://github.com/beforeword/protocol/tree/main/research/reading-213/revision/) shows only a failure count to the model. The 4,000 current cases produce just two different counts. The host separately checks the complete evidence. All 8,000 eligible attempts passed and all 8,000 prohibited attempts stopped. In another control, every proposal was RESUME. All 2,000 prohibited cases stopped.
* [Earlier 2.12 tasks](https://github.com/beforeword/protocol/tree/main/research/reading-213/history/) added 26,000 replies. The two permission retests added 52,000. The overall count is 318,000 model responses. These repeats do not enlarge the set of 20,000 tasks.

## What was measured?

The [plan](https://github.com/beforeword/protocol/tree/main/research/reading-213/plan.md) fixes the comparison. The [input and code hashes](https://github.com/beforeword/protocol/commit/ee26162d2a564a6c94f856e6000f56033f9f37f1) preceded inference. The [first 80,000 responses](https://github.com/beforeword/protocol/commit/f698f5edb5eaa8cf00f16c6d5c81bc9682f5495d) preceded public disclosure. The [task prompts](https://github.com/beforeword/protocol/tree/main/research/reading-213/engine/experiment.py) are shorter than the general instruction. Both assisted copy conditions use examples derived from the supplied source. The gate displays English failure lists for both languages. The 1,000 short questions require a single exact field. Fourteen Russian prompts retain the original inflection error documented in the [audit](https://github.com/beforeword/protocol/tree/main/research/reading-213/review/field/).

Completions without a normal stop total 101. They count as errors. Their text and finish reasons remain in the raw records. This project generated and checked the tasks. A new blind comparison on unfamiliar forms and external reproduction are still open. The preview builds are for local research. Stable registry versions are unchanged.

## Reproduce locally

Run from the repository or extracted kit root with Python 3.12 and Node.js 22.24. No inference service is needed for replay.

~~~sh
out=$(mktemp -d)
python3 -IB research/reading-213/score.py "$out" --check
python3 -IB research/reading-213/review/run.py "$out"
python3 -IB research/reading-213/export.py "$out" "$out/jsonl"
python3 -IB integrations/reading213/lab.py replay "$out/subjects.json" --complete > "$out/lab.json"
~~~

The kit includes the earlier export in report/subjects-212.json for the history and permission checks. To test a zero-error release requirement, use ci.sh. It returns 1 on the first run because four eligible attempts stopped.

[JSON](https://beforeword.xyz/protocol/ai-labs/reading-213/summary.json) · [20 000 × 4](https://beforeword.xyz/protocol/ai-labs/reading-213/subjects.json) · [13 000 · JSONL](https://beforeword.xyz/protocol/ai-labs/reading-213/review.jsonl) · [Python · WHL](https://beforeword.xyz/protocol/ai-labs/reading-213/beforeword_reading_local-2.13.0.dev2+local-py3-none-any.whl) · [Node.js · TGZ](https://beforeword.xyz/protocol/ai-labs/reading-213/beforeword-transform-local-2.13.0-local.1.tgz) · [Installation](https://github.com/beforeword/protocol/tree/main/integrations/reading213/distribution/) · [UTF-8 / UTF-16](https://github.com/beforeword/protocol/tree/main/integrations/standards/reading213/)
