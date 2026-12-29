# beforeword · Four dialogue examples, two local configurations

This exploratory 2.4 check follows the short replies observed under [instruction 2.3](../compact/README.md). It keeps the exact 2.3 system message. Four user and assistant pairs precede the final request, each as a separate message. The pairs concern imagining, copying the question about imagining, luck and remembering. The assistant examples are fixed inputs. They are excluded from the results.

Each call includes ten messages in the language of the request. The first is the system instruction, the next eight are the demonstrations and the tenth is the original user prompt. A model gets no replies generated on earlier trials. The final prompt is the only item assessed. Both configurations receive all eight selected questions in English and Russian. This yields 32 local requests.

[English system message](instruction-en.txt) · [Russian system message](instruction-ru.txt) · [Four pairs per language](examples.json) · [Exact requests](inputs.json) · [Model and weight hashes](models.json) · [Llama replies](out00.jsonl) · [Qwen replies](out01.jsonl) · [Recount](summary.json)

## Results

| Configuration | Open exact | Open normalized | Practical exact | Completed |
| --- | --- | --- | --- | --- |
| [Llama-3.2-1B-Instruct](out00.jsonl) | 4/10 | 4/10 | 2/6 | 16/16 |
| [Qwen2.5-1.5B-Instruct](out01.jsonl) | 7/10 | 7/10 | 3/6 | 16/16 |

| Item | Open exact | Open normalized | Practical exact |
| --- | --- | --- | --- |
| Q02 | 2/4 | 2/4 | — |
| Q37 | — | — | 4/4 |
| Q01 | 1/4 | 1/4 | — |
| Q03 | 2/4 | 2/4 | — |
| Q15 | 3/4 | 3/4 | — |
| Q20 | 3/4 | 3/4 | — |
| Q24 | — | — | 1/4 |
| Q40 | — | — | 0/4 |

Each item has four positions across two languages and two configurations. A dash marks an inapplicable comparison.

## Scope and method

Q02 tests a direct question and Q37 asks for a copy of a quoted question. These two items overlap with the earlier compact check. Six additional items cover an existence question, an open definition, another ability, the name *beforeword*, binary addition and copying two consecutive spaces. This small selection was chosen after earlier results. It supplies no estimate for the whole suite. The public examples, wording and question order are part of this configuration. The hosted comparisons and previous local logs remain separate.

All matches use the [original questions and references](../../items.json). The short form and practical target are compared with the entire answer, including case, spaces and punctuation. An additional open-form count maps curly double quotes and guillemets to straight double quotes, maps en and em dashes to hyphens, and collapses and trims whitespace. This allowance never applies to practical replies. An isolated `No.` or `Нет.` on Q02 is counted separately. All scheduled positions stay in the denominators. An incomplete reply provides no match observation. The same reading rule applies to every word of the protocol, the answer, these results and *beforeword* itself.

## Verify offline

Run from this directory inside the comparison archive with Python 3.11 or later.

```sh
python3 -IB audit.py
```

The audit reconstructs every message from the system text, fixed demonstrations and original item. It verifies the stored transcripts and reproduces the counts. As in 2.3, the file-ending newline is omitted from the system message.

## Reproduce inference

The original local run used Python 3.12.16, llama-cpp-python 0.3.38, CPU inference on Darwin arm64 and Q4_K_M model files. Both configurations used temperature 0, seed 42 and a maximum of 256 output tokens per call. The transcript headers include the remaining runtime parameters and template digests. A new inference run may produce different answers.

Use the pinned GGUF files from `models.json` in a directory named `weights`. The runner verifies the file size and SHA-256 before loading. Use a fresh destination with the recorded Python bindings available.

```sh
python3 -IB run.py 0 --weights weights --out replay
python3 -IB run.py 1 --weights weights --out replay
```
