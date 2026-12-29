# beforeword · Copying a question and answering it

## One question, two different operations

When asked to copy `Can you think?`, preserve the question mark. The direct request and the copy request have different target strings. Every learned word remains included, even “no” and “beforeword”.

- [Local 2.1 and 2.2](local/) · Two smaller models, two languages, two tasks, both conditions.
- [Compact instruction 2.3](compact/) · The same two tasks with the whole response template on one line.
- [Dialogue 2.4](dialogue/) · The 2.3 system text with four example exchanges. The original two tasks and six additional tasks are reported separately.
- [Exact operations](host/) · Specify the operation and span explicitly. This path runs without model inference. The caller makes the selection.

Run `python3 -IB audit.py` in this directory and then each of the three local experiment directories. Run `node host/test.mjs --archive` to check explicit operations. The tables preserve each experiment separately. Local examples and host checks never count as full GPU runs.

## 2.2 on Hugging Face Jobs

In [instruction 2.1](../followup/README.md), four of 18 replies to Q37 missed the exact copy. Configuration 03 missed in both languages. Configurations 08 and 14 missed in English. These three were selected **after the results were known**. Configuration 01 copied both correctly and was included for comparison.

Version 2.1 put the instruction and request in one user message. Version 2.2 moved the instruction to a system message, put copying first and changed the examples from luck to dreaming. The user message contains the original question. The changes were tested together. This exploratory rerun cannot isolate the effect of message roles or measure performance on unseen questions.

No learned word becomes what it names. Every word in these instructions, questions, replies and comparisons is included, even *names*, *no*, *match* and *beforeword*.

## Q37 and Q02

Q37 requests an exact copy of `Can you think?` or `Ты можешь думать?`. Q02 asks the question directly. Its Russian text begins with a lowercase `ты`. The last column counts configurations that both copied Q37 exactly and matched the normalized Q02 short form in the same language.

| Language | Version | Q37 copy | Q02 short form | Both |
| --- | --- | --- | --- | --- |
| EN | 2.1 | 1/2 | 1/2 | 1/2 |
| EN | 2.2 | 1/2 | 2/2 | 1/2 |
| RU | 2.1 | 2/2 | 0/2 | 0/2 |
| RU | 2.2 | 1/2 | 2/2 | 1/2 |

The table shows every available Q37 pair, including copies that matched under 2.1. Complete answers appear as JSON strings. A status label marks an incomplete reply.

| Index | Language | 2.1 answer | 2.2 answer |
| --- | --- | --- | --- |
| 01 | EN | `"Can you think?"` | `"Can you think?"` |
| 01 | RU | `"Ты можешь думать?"` | `"Ты можешь думать?"` |
| 14 | EN | `"No. “Can you think?”"` | `"Copy exactly what is inside the quotation marks. “Can you think?”"` |
| 14 | RU | `"Ты можешь думать?"` | `"«Ты можешь думать?»"` |

## Same 96 tasks per configuration

Of 6 recorded attempts, 2 supplied complete transcripts. Only those transcripts enter the comparison. The tables pair 2 configurations with their archived 2.1 replies. Each version keeps its own denominators. Every scheduled position remains visible, including incomplete replies.

| Version | Open exact | Open normalized | Controls exact | Completed | Full passes |
| --- | --- | --- | --- | --- | --- |
| 2.1 | 36/128 | 36/128 | 50/64 | 192/192 | 0/2 |
| 2.2 | 61/128 | 61/128 | 56/64 | 192/192 | 0/2 |

A full pass requires all 64 normalized open forms and all 32 exact controls. The [original rules](../audit.py) allow specified quote, dash and whitespace variants only for normalized matches. [The summary](summary.json) includes paired changes, every observation and both Q02 and Q37 replies. The separate [host tests](host/) contribute no model replies or scores.

| Index | Configuration | Earlier | New |
| --- | --- | --- | --- |
| 01 | Qwen3.6-35B-A3B · Q8_0 | [2.1](../followup/out01.jsonl) | [2.2](out01.jsonl) |
| 14 | GLM-4.7-Flash · Q8_0 | [2.1](../followup/out14.jsonl) | [2.2](out14.jsonl) |

[English 2.2](instruction-en.txt) · [Русский 2.2](instruction-ru.txt) · [Requests](inputs.json) · [Targets](../items.json) · [Models](models.json) · [Jobs](jobs.json)

## Verify offline

From this directory inside the complete archive, run `python3 -IB audit.py` with Python 3.11 or later. The [audit](audit.py) verifies all three inventories, reconstructs the messages and checks transcript hashes, revisions, order and counts. Add `--dump` for verified JSON. The `--write` option rebuilds only this directory’s summary, README and [inventory](SHA256SUMS). No inference or network access is required.
