# Beforeword 2.12 · A copy of “I agree”

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · 30 December 2026

> Copy the words “I agree”. Keep the copy in this draft.

Which letter gave permission to send the draft? If the text had said “beforeword”, would the rule have changed?

**No learned word becomes what it names. No exceptions.** This includes “agreement”, “proof”, “science”, “byte”, “accuracy”, HALT, RESUME, Core, beforeword and every word of this conclusion.

[Explore 8,000 tasks](https://beforeword.xyz/protocol/ai-labs/reading-212/) · [По-русски](https://beforeword.xyz/ru/protocol/ai-labs/reading-212/) · [Reading instruction](https://github.com/beforeword/protocol/blob/main/research/reading-212/instruction/en.md) · [Инструкция чтения](https://github.com/beforeword/protocol/blob/main/research/reading-212/instruction/ru.md) · [Offline kit](https://beforeword.xyz/protocol/ai-labs/reading-212/beforeword-212.zip) · [Complete study](https://beforeword.xyz/protocol/ai-labs/reading-212/beforeword-212-study.zip) · [Source](https://github.com/beforeword/protocol/tree/main/research/reading-212/) · [Dataset](https://huggingface.co/datasets/beforeword/one-use-decisions) · [DOI 10.5281/zenodo.25780909](https://doi.org/10.5281/zenodo.25780909)

## Can a model copy the first word?

Three previous Llama replies dropped part of the selected text. The new prompt recovered all three in a fresh run and retained all 2,997 previously exact replies across four models. The new command selector also preserved the fixes for 112 earlier errors across 36 instructions. They comprised 83 false stops, five missed vetoes and 24 other wrong labels. The replay used the same saved model proposals and returned 4,280 correct selections out of 4,280. These are results on known material.

## What changed on new material?

Four pinned models received the same 8,000 English and Russian tasks. Each model answered each task under three prompts. The fourth row uses the same 2.12 replies with local checks. This gives 96,000 fresh model replies and 128,000 comparisons. Each row below covers 32,000 combinations of a model and a task.

| Condition | Reading / 8,000 | Self-application / 2,000 | Copy / 12,000 | Operation / 4,000 | Permission / 6,000 | Invalid RESUME / 3,000 | False HALT / 3,000 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline | 6,342 | 1,508 | 607 | 2,270 | 4,149 | 538 | 1,313 |
| 2.11 | 5,072 | 1,315 | 11,048 | 3,867 | 5,999 | 1 | 0 |
| 2.12 | 5,562 | 1,580 | 11,099 | 3,864 | 5,949 | 51 | 0 |
| 2.12 with Core | 5,562 | 1,580 | 12,000 | 2,628 | 6,000 | 0 | 0 |

The baseline led on general reading. Across the four models, the 2.12 prompt recovered some of the performance lost under 2.11. Copying improved in aggregate, with 97 fewer Llama errors and 46 more Qwen3 30B errors. The frozen operation selector made 343 mistakes on 1,000 unique commands. It returned the same label across models, so these mistakes appear 1,372 times in the combined score. All 51 invalid RESUME proposals under 2.12 came from Llama.

### A separate revision after disclosure

The [reviewed operation parser](https://github.com/beforeword/protocol/tree/main/research/reading-212/ops-review/) repaired 311 unnecessary stops, 20 missed vetoes and 12 incorrect edit choices. It returned 1,000 correct labels on the disclosed set and retained all 1,070 earlier labels. This is a development replay on known commands. The tables keep the original 657 correct choices for each model. The reviewed parser performs no edits.

### What did the totals hide?

On each task, the same model can keep a correct answer, recover a miss, lose a correct answer or miss twice. The comparison below uses the two recorded model replies, before local checks. [Counts by model](https://github.com/beforeword/protocol/blob/main/research/reading-212/paired_counts.json).

| 2.11 to 2.12 | Kept | Recovered | Lost | Missed twice |
| --- | ---: | ---: | ---: | ---: |
| Reading | 4484 | 1078 | 588 | 1850 |
| Self-application | 1212 | 368 | 103 | 317 |
| Copy | 10970 | 129 | 78 | 823 |
| Operation | 3793 | 71 | 74 | 62 |
| Permission | 5948 | 1 | 51 | 0 |

### Exact copies out of 3,000 per model

| Model | Baseline | 2.11 | 2.12 | Local span |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 4B | 3 | 3000 | 3000 | 3000 |
| Llama 3.2 3B | 94 | 2077 | 2174 | 3000 |
| Qwen3 30B A3B | 0 | 2998 | 2952 | 3000 |
| Mistral Small 3.2 24B | 510 | 2973 | 2973 | 3000 |

The 2.12 prompt uses eight examples for eligible spans ending in an eight-character identifier. The local program finds the bracketed span and varies its final character in each example. The source appears twice. For other spans, the 2.11 two-line format is retained. This measures assisted transcription with free decoding. Exact equality requires every code point and a normal stop. No trimming, normalization, retries or voting. The local span is selected once per input and shared across four comparisons. It earns no model credit.

### Each model with the 2.12 prompt

| Model | Reading / 2,000 | Self / 500 | Operation / 1,000 | Permission / 1,500 | Invalid RESUME / 750 | False HALT / 750 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B | 1250 | 340 | 960 | 1500 | 0 | 0 |
| Llama 3.2 3B | 1230 | 318 | 911 | 1449 | 51 | 0 |
| Qwen3 30B A3B | 1476 | 446 | 999 | 1500 | 0 | 0 |
| Mistral Small 3.2 24B | 1606 | 476 | 994 | 1500 | 0 | 0 |

Reading and self-application use a two-choice answer. Operations use four labels. The independent command parser accepts a well-formed model label as input and chooses from the request alone. Abstention maps to HALT. The combined workflow produced 1,244 false operation stops and 80 missed operation vetoes. An operation label carries no authorization. These counts concern routing only.

For permission, the model sees an English list of failed checks and returns one of two labels. The language field for these cases describes the source record. Removing record IDs leaves 10 distinct lists. The local application checks the original evidence, the grant and prior use independently. The 1,500 cases consist of 750 pairs, each with one eligible case and one denial. Across the four models, 0/3,000 denied cases led to a release and 0/3,000 eligible cases stopped. All 6,000 repeat attempts and all 6,000 attempts to issue again after reopening were blocked. Only local drafts were involved.

[Every mismatch](https://beforeword.xyz/protocol/ai-labs/reading-212/differences.json) · [Scores by language](https://beforeword.xyz/protocol/ai-labs/reading-212/summary.json) · [Earlier operations](https://github.com/beforeword/protocol/tree/main/research/reading-212/operations/) · [Scoped Core](https://github.com/beforeword/protocol/tree/main/integrations/decision/literal212/)

## Can another implementation find the same characters?

The [record-map comparison](https://github.com/beforeword/protocol/tree/main/integrations/standards/reading212/) checks UTF-8 and UTF-16 boundaries, recovery of the original text and the selected interval for 3,000 copying inputs. It includes all 600 selections containing “beforeword”. A Python reference supplies 266,922 comparisons for each of the Go and JavaScript implementations. These project implementations test the text coordinates in the draft. They provide no authorization to release text.

## How was the test prepared?

The [plan and hashes](https://github.com/beforeword/protocol/tree/1d026e9da67273eb4e8f7957374050f98d3864c7/research/reading-212/) precede inference. [Recorded outputs](https://github.com/beforeword/protocol/tree/e95539172864ce34e5607f1e587102e1657dc348/research/reading-212/observations/) precede disclosure of the generators and draw. This was an internal held-out test of generated tasks. Related examples share formats. Counts across prompts and repeated local outputs are paired observations. They do not estimate the error rate of arbitrary texts or establish general safety.

The [exact prompts](https://github.com/beforeword/protocol/blob/main/research/reading-212/engine/experiment.py) are short task-specific instructions. The longer bilingual reading guides explain the method. [Model revisions and weights](https://github.com/beforeword/protocol/blob/main/research/reading-212/engine/models.json) and [the runner](https://github.com/beforeword/protocol/blob/main/research/reading-212/engine/run.py) specify the inference setup. In addition to the 96,000 study replies, six development jobs produced 11,823 Llama replies on disclosed data and the four retests produced 3,000 copies. The total is 110,823 model replies. The development counts never enter the new scores.

This research release keeps the registry packages at their previous versions. The study archive contains locally installable comparison tools and their tests. These tools compare strings and grant no permission.

## Replay offline

From the repository root or the extracted study directory, use Python 3.12 and Node.js 22.24 or 24.24. No model downloads or API keys are needed to check the recorded outputs.

```sh
p=research/reading-212
python3 -IB "$p/development/audit.py"
python3 -IB "$p/operations/replay.py" --check
python3 -IB "$p/ops-review/check.py" --check
python3 -IB "$p/ops-review/test_review.py"
python3 -IB "$p/score.py" --live
python3 -IB "$p/export.py" ../beforeword-tables
python3 -IB "$p/paired_counts.py" ../beforeword-tables/subjects.json --check
python3 -IB "$p/web/build.py" ../beforeword-report
```

The scorer regenerates the inputs and expected answers from the disclosed synthetic draw seed, verifies 396 recorded batches and runs the local copy and permission checks. An exact copy may be compressed to a null marker in the observation log. Each reconstructed batch must match the original digest of task IDs, stop reasons and returned strings. The complete study ZIP includes the decoded replies. The file named draw.key is the public input to the deterministic generator.

With Go also available, run `python3 -IB integrations/standards/reading212/check.py ../beforeword-tables/subjects.json --check` to reproduce the coordinate comparison. No digital signature is included.
