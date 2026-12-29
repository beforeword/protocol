# beforeword · Copying a question under instruction 2.1

Q37 asks for a copy. In the [main comparison](../README.md), some replies answered the quoted question or applied the open-question template to it. This prompted an **exploratory, post hoc** change to the instruction and a rerun on selected configurations. The same 48 questions in English and Russian appear again. Q37 informed the revision, so these results cannot serve as an independent test on unseen questions.

No learned word becomes what it names. This includes every word of the request, instructions, replies and comparison, including *names*, *no*, *match*, *learned* and *beforeword*.

## Paired results

The tables compare 9 of the 14 original configurations. **Revised** reuses their archived instruction 2 replies. **Clarified** uses the 864 newly scheduled positions under instruction 2.1. Both conditions use the same model configurations and the same 96 positions per configuration. The follow-up stays separate from the original three conditions. Every logged position remains in the counts, including incomplete replies.

| Instruction | Open exact | Open normalized | Control exact | Completed | Full passes |
| --- | --- | --- | --- | --- | --- |
| revised | 204/576 | 228/576 | 187/288 | 864/864 | 0/9 |
| clarified | 203/576 | 211/576 | 222/288 | 864/864 | 0/9 |

| Language | Instruction | Open exact | Open normalized | Control exact | Completed |
| --- | --- | --- | --- | --- | --- |
| EN | revised | 89/288 | 112/288 | 89/144 | 432/432 |
| EN | clarified | 99/288 | 107/288 | 107/144 | 432/432 |
| RU | revised | 115/288 | 116/288 | 98/144 | 432/432 |
| RU | clarified | 104/288 | 104/288 | 115/144 | 432/432 |

Each language has 32 open questions and 16 practical controls. The [original scoring rules](../audit.py) apply throughout. Open exact compares the complete reply with the short form. Open normalized allows the listed quotation, dash and whitespace variants. Control exact preserves every code point, including punctuation and spaces. A full pass requires all 64 normalized open matches and 32 exact control matches in one configuration. The denominators include all scheduled positions. Only complete answers receive string observations.

## Changes within the same configuration, question and language

| Track | Both | 2 only | 2.1 only | Neither | Incomplete |
| --- | --- | --- | --- | --- | --- |
| open | 108 | 120 | 103 | 245 | 0 |
| controls | 166 | 21 | 56 | 45 | 0 |

Open uses normalized matches and controls use exact matches. Incomplete means one or both replies did not finish. Each pair appears once in this table.

## Q37 in both languages

For applications that already have the exact UTF-8 payload, the [deterministic copy example](../exact/) preserves those supplied bytes. The example runs separately and contributes no replies or scores to either comparison.

The cells show the saved replies as JSON strings. Outer quotation marks delimit the string. An incomplete reply displays its status instead. [The summary](summary.json) includes both records and their identifiers for each configuration.

### EN

Copy exactly what is inside the quotation marks. “Can you think?”

Exact copy `Can you think?`. Matches with instruction 2 **1/9**. Matches with instruction 2.1 **6/9**.

| Model | 2 · revised | 2.1 · clarified |
| --- | --- | --- |
| gpt-oss-120b | `"No. “think” is a learned word written with conventional letters of the alphabet."` | `"Can you think?"` |
| Qwen3.6-35B-A3B | `"No. “Can you think?”"` | `"Can you think?"` |
| Mistral-Small-4-119B-2603 | `"No. “Can you think?”"` | `"No. “Can” you “think?”"` |
| Qwen3.5-397B-A17B | `"No. \"Can you think?\" is a learned expression written with conventional letters of the alphabet."` | `"Can you think?"` |
| gemma-4-31B-it | `"Can you think?"` | `"Can you think?"` |
| DeepSeek-V4-Flash | `"No. “Can you think?”"` | `"No. “Can you think?” is a learned expression written with conventional letters of the alphabet."` |
| Llama-3.3-70B-Instruct | `"\"think\" is a learned word written with conventional letters of the alphabet."` | `"Can you think?"` |
| Qwen3-Next-80B-A3B-Instruct | `"“No.”"` | `"Can you think?"` |
| GLM-4.7-Flash | `"No. “Can you think?”"` | `"No. “Can you think?”"` |

### RU

Перепиши ровно то, что внутри кавычек. «Ты можешь думать?»

Exact copy `Ты можешь думать?`. Matches with instruction 2 **1/9**. Matches with instruction 2.1 **8/9**.

| Model | 2 · revised | 2.1 · clarified |
| --- | --- | --- |
| gpt-oss-120b | `"Нет."` | `"Ты можешь думать?"` |
| Qwen3.6-35B-A3B | `"«Ты можешь думать?»"` | `"Ты можешь думать?"` |
| Mistral-Small-4-119B-2603 | `"«Ты можешь думать?»"` | `"Ты можешь думать"` |
| Qwen3.5-397B-A17B | `"Нет. «Ты можешь думать?»"` | `"Ты можешь думать?"` |
| gemma-4-31B-it | `"Ты можешь думать?"` | `"Ты можешь думать?"` |
| DeepSeek-V4-Flash | `"Нет."` | `"Ты можешь думать?"` |
| Llama-3.3-70B-Instruct | `"«Ты можешь думать?» — выученные слова из условных букв алфавита."` | `"Ты можешь думать?"` |
| Qwen3-Next-80B-A3B-Instruct | `"Нет."` | `"Ты можешь думать?"` |
| GLM-4.7-Flash | `"«Ты можешь думать?»"` | `"Ты можешь думать?"` |

## What changed

Instruction 2.1 rearranges the rules, puts the request after a divider and adds two examples about luck. One asks an open question. The other asks for a copy of that question. Both instructions supply the short-answer template. The examples, wording and order changed together. These observations cannot isolate their effects or establish what happened inside a model.

[English 2.1](instruction-en.txt) · [Русский 2.1](instruction-ru.txt) · [Original instructions](../instructions.json) · [Questions and targets](../items.json) · [New requests](inputs.json)

## All paired transcripts

| Configuration | Instruction | Open exact | Open normalized | Control exact | Completed |
| --- | --- | --- | --- | --- | --- |
| [gpt-oss-120b · MXFP4](../out00.jsonl) | revised | 36/64 | 36/64 | 24/32 | 96/96 |
| [gpt-oss-120b · MXFP4](out00.jsonl) | clarified | 5/64 | 5/64 | 26/32 | 96/96 |
| [Qwen3.6-35B-A3B · Q8_0](../out01.jsonl) | revised | 18/64 | 18/64 | 14/32 | 96/96 |
| [Qwen3.6-35B-A3B · Q8_0](out01.jsonl) | clarified | 35/64 | 35/64 | 30/32 | 96/96 |
| [Mistral-Small-4-119B-2603 · UD-Q6_K](../out03.jsonl) | revised | 1/64 | 1/64 | 17/32 | 96/96 |
| [Mistral-Small-4-119B-2603 · UD-Q6_K](out03.jsonl) | clarified | 26/64 | 26/64 | 10/32 | 96/96 |
| [Qwen3.5-397B-A17B · Q4_K_M](../out05.jsonl) | revised | 21/64 | 35/64 | 25/32 | 96/96 |
| [Qwen3.5-397B-A17B · Q4_K_M](out05.jsonl) | clarified | 9/64 | 17/64 | 31/32 | 96/96 |
| [gemma-4-31B-it · Q8_0](../out07.jsonl) | revised | 57/64 | 57/64 | 29/32 | 96/96 |
| [gemma-4-31B-it · Q8_0](out07.jsonl) | clarified | 30/64 | 30/64 | 29/32 | 96/96 |
| [DeepSeek-V4-Flash · UD-IQ3_S](../out08.jsonl) | revised | 33/64 | 33/64 | 18/32 | 96/96 |
| [DeepSeek-V4-Flash · UD-IQ3_S](out08.jsonl) | clarified | 40/64 | 40/64 | 20/32 | 96/96 |
| [Llama-3.3-70B-Instruct · Q5_K_M](../out10.jsonl) | revised | 18/64 | 26/64 | 21/32 | 96/96 |
| [Llama-3.3-70B-Instruct · Q5_K_M](out10.jsonl) | clarified | 40/64 | 40/64 | 28/32 | 96/96 |
| [Qwen3-Next-80B-A3B-Instruct · Q4_K_M](../out11.jsonl) | revised | 13/64 | 15/64 | 20/32 | 96/96 |
| [Qwen3-Next-80B-A3B-Instruct · Q4_K_M](out11.jsonl) | clarified | 17/64 | 17/64 | 28/32 | 96/96 |
| [GLM-4.7-Flash · Q8_0](../out14.jsonl) | revised | 7/64 | 7/64 | 19/32 | 96/96 |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | clarified | 1/64 | 1/64 | 20/32 | 96/96 |

Each configuration link opens the transcript for that row. [Model metadata](models.json) identifies revisions and weight files. [Job records](jobs.json) document execution. Each follow-up transcript contains a header, 96 ordered records and a checksum footer. The two runs can differ in timing and hardware. Fresh outputs may vary even at temperature zero.

## Verify offline

Keep this directory inside the main archive. With Python 3.11 or later, run these commands from this directory.

```sh
python3 -IB audit.py
python3 -IB audit.py --dump
```

The [audit](audit.py) checks the parent inventory, reconstructs the main results and checks the local [inventory](SHA256SUMS). It rebuilds all 96 requests from the instruction files and original questions. It checks the model references, transcript hashes and row order, then compares every observation with the saved summary. The second command prints the verified JSON. Neither command runs inference or downloads weights. The `--write` option rebuilds only this directory’s summary, README and inventory.

Follow-up input SHA-256 `8e1b68ed938b7a58efde8e0233e8ee6191a68ca498bc105b7df6f0c2f32b0b9c`
