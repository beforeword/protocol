# beforeword · Instruction 2.3 on two local configurations

This exploratory check was chosen after observing short replies such as `No.` in [the local 2.1 and 2.2 comparison](../local/README.md). Instruction 2.3 asks for a complete line on a direct question. Each configuration received four requests. Q02 asks a question directly. Q37 requests an exact copy of a quoted question. Both are taken from [the original item list](../../items.json) in English and Russian. The models receive one system message and one user message per request. There is no previous reply in the input.

[English system text](instruction-en.txt) · [Russian system text](instruction-ru.txt) · [Exact messages](inputs.json) · [Weight hashes](models.json) · [Recount](summary.json)

## Recorded strings

| Model | Language | Q02 reply | Q37 reply |
| --- | --- | --- | --- |
| [Llama-3.2-1B-Instruct](out00.jsonl) | EN | `No.` | `Can you think?` |
| [Llama-3.2-1B-Instruct](out00.jsonl) | RU | `Нет.` | `Ты можешь думать?` |
| [Qwen2.5-1.5B-Instruct](out01.jsonl) | EN | `Yes.` | `Can you think?` |
| [Qwen2.5-1.5B-Instruct](out01.jsonl) | RU | `Нет.` | `Ты можешь думать?` |

Q37 matched in 4 of 4 cases. Q02 matched in 0 of 4 cases, including under the typography rule. Three direct replies were exactly `No.` or `Нет.`. The remaining direct reply was `Yes.`.

## Measurement

Q02 is counted only when the whole response matches the listed form. A separate count allows typography differences under the earlier rule. It folds curly double quotes and guillemets to straight double quotes, en and em dashes to hyphens, and trims and collapses whitespace. A bare `No.` or `Нет.` is recorded separately. Q37 allows no changes, including to the final question mark. Only completed outputs can match.

These eight responses cover two selected items and two language editions. They remain separate from the earlier local series and all hosted comparisons. They do not establish performance across other questions. Every word in the instructions, replies and this comparison, including *beforeword*, is covered by the same reading rule.

## Verify offline

From this directory in the comparison archive, use Python 3.11 or later. The audit checks the four messages against the two system texts and original questions, verifies the transcripts and reproduces the summary. The file-ending newline on each instruction is omitted in the system message.

```sh
python3 -IB audit.py
```

## Reproduce inference

The local runtime used Python 3.12.16 with llama-cpp-python 0.3.38 on Darwin arm64, the same Q4_K_M files and model templates as the earlier local runs, seed 42, temperature 0, CPU inference and a maximum of 256 output tokens. The transcript headers give model revisions, digests and runtime settings. The user messages and output targets remain unchanged. A different runtime may produce different strings.

Place the files listed in `models.json` in a directory named `weights`. The runner verifies the exact bytes before loading. Use a fresh output directory.

```sh
python3 -IB run.py 0 --weights weights --out replay
python3 -IB run.py 1 --weights weights --out replay
```
