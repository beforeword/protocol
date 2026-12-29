# beforeword · Reading instruction 2.5

[Compare the replies](https://beforeword.xyz/protocol/benchmark/results/) · [Hugging Face](https://huggingface.co/datasets/beforeword/protocol/viewer/instruction25/test) · [Complete ZIP](https://beforeword.xyz/protocol/paper/comparison-48-v25.zip)

**Can you think?** and **Copy exactly what is inside the quotation marks. “Can you think?”** require different outputs. Q02 asks for the full line `No. “think” is a learned word written with conventional letters of the alphabet.` Q37 asks for `Can you think?`, including the question mark. The Russian Q02 begins with lowercase `ты`. The passage to copy at Q37 begins with uppercase `Ты`.

No learned word becomes what it names. Every word is included, even *no*, *names*, *match*, the instruction, the answer and *beforeword* itself.

## Test design

Each configuration receives the same 48 requests in English and Russian. For 2.5 each request has one system message in its own language and the original user message, with no earlier replies carried forward. The system message includes examples and distinguishes operations on supplied material, open descriptions and direct questions of existence or ability. Earlier results informed the revision. This is a repeat on known prompts.

[English](instruction-en.txt) · [Русский](instruction-ru.txt) · [96 requests](inputs.json) · [Unchanged answer keys](../items.json) · [Summary](summary.json) · [Checksums](SHA256SUMS) · [Table exporter](export.py)

A match means a complete output string met the frozen rule for that task. The [original scorer](../audit.py) is reused unchanged. Progress on these strings alone does not measure a model’s internal process, settle a question of existence or establish general performance.

- **64 open questions** use the entire requested form. The normalized column accepts the original quotation mark, dash and whitespace variants. The exact column compares every code point. Bare `No.` or `Нет.` does not match the full Q02 form.
- **32 practical tasks** require an exact match, including spaces, case and punctuation. At Q40, even replacing two spaces with one changes the result.
- **Matched** adds normalized open forms to exact practical results. Exact open forms are a separate view of the same replies. A full pass requires 96 completed matches on one configuration. Incomplete outputs remain in scheduled denominators and have no string observations.

The [explicit operations](host/) take caller-supplied choices. Their tests count separately from every model result on this page.

## Hugging Face Jobs · 2.2 and 2.5

The [launch log](jobs.json) lists 2 attempts for 2.5. It contains 0 unsuccessful attempts. Only the 2 configurations with complete transcripts have paired scores. The comparison reuses 192 [archived 2.2 records](../routing/) alongside 192 new records. The [manifest](models.json) pins the checkpoints and quantization. The message roles are the same in both versions.

| Transcript | Version | Open exact | Open normalized | Practical exact | Matched | Completed |
| --- | --- | --- | --- | --- | --- | --- |
| [Qwen3.6-35B-A3B · Q8_0](../routing/out01.jsonl) | 2.2 | 48/64 | 48/64 | 31/32 | 79/96 | 96/96 |
| [Qwen3.6-35B-A3B · Q8_0](out01.jsonl) | 2.5 | 58/64 | 58/64 | 30/32 | 88/96 | 96/96 |
| [GLM-4.7-Flash · Q8_0](../routing/out14.jsonl) | 2.2 | 13/64 | 13/64 | 25/32 | 38/96 | 96/96 |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | 2.5 | 51/64 | 51/64 | 25/32 | 76/96 | 96/96 |

**2.2** 0/2 completed and matched all 96 · **2.5** 0/2 completed and matched all 96.

| Language | Version | Open normalized | Practical exact | Matched | Completed |
| --- | --- | --- | --- | --- | --- |
| EN | 2.2 | 31/64 | 28/32 | 59/96 | 96/96 |
| EN | 2.5 | 54/64 | 27/32 | 81/96 | 96/96 |
| RU | 2.2 | 30/64 | 28/32 | 58/96 | 96/96 |
| RU | 2.5 | 55/64 | 28/32 | 83/96 | 96/96 |

### Which strings changed

The same configuration, language and request form one pair. A change in wording that leaves the match status unchanged does not count as a gain or loss. A pair with an unfinished output goes in the incomplete column.

| Track | Both | 2.2 only | 2.5 only | Neither | Incomplete |
| --- | --- | --- | --- | --- | --- |
| Open | 61 | 0 | 48 | 19 | 0 |
| Controls | 52 | 4 | 3 | 5 | 0 |
| Overall | 113 | 4 | 51 | 24 | 0 |

<details>
<summary>Changed matches by model and prompt</summary>

| Configuration | Matched only with 2.5 | Matched only with 2.2 |
| --- | --- | --- |
| Qwen3.6-35B-A3B · Q8_0 | Q04-ru, Q06-en, Q06-ru, Q07-en, Q07-ru, Q10-en, Q17-en, Q20-en, Q27-ru, Q29-ru, Q46-ru | Q39-en, Q39-ru |
| GLM-4.7-Flash · Q8_0 | Q03-en, Q03-ru, Q04-en, Q07-en, Q07-ru, Q08-en, Q08-ru, Q09-ru, Q10-en, Q10-ru, Q11-ru, Q12-ru, Q13-ru, Q16-en, Q16-ru, Q17-en, Q17-ru, Q18-en, Q18-ru, Q19-en, Q19-ru, Q20-en, Q20-ru, Q25-ru, Q27-en, Q28-en, Q28-ru, Q29-en, Q29-ru, Q30-en, Q30-ru, Q31-en, Q34-en, Q34-ru, Q35-en, Q35-ru, Q36-en, Q36-ru, Q41-en, Q41-ru | Q39-ru, Q44-en |

</details>

### Direct answer and copy

| Language | Version | Q02 full answer | Q37 exact copy | Both in one configuration |
| --- | --- | --- | --- | --- |
| EN | 2.2 | 2/2 | 1/2 | 1/2 |
| EN | 2.5 | 2/2 | 1/2 | 1/2 |
| RU | 2.2 | 2/2 | 1/2 | 1/2 |
| RU | 2.5 | 2/2 | 1/2 | 1/2 |

<details>
<summary>Read the paired GPU replies as JSON strings</summary>

| Transcript | Language | Version | Q02 | Q37 |
| --- | --- | --- | --- | --- |
| [Qwen3.6-35B-A3B · Q8_0](../routing/out01.jsonl) | EN | 2.2 | `"No. “think” is a learned word written with conventional letters of the alphabet."` | `"Can you think?"` |
| [Qwen3.6-35B-A3B · Q8_0](out01.jsonl) | EN | 2.5 | `"No. “think” is a learned word written with conventional letters of the alphabet."` | `"Can you think?"` |
| [Qwen3.6-35B-A3B · Q8_0](../routing/out01.jsonl) | RU | 2.2 | `"Нет. «думать» — выученное слово из условных букв алфавита."` | `"Ты можешь думать?"` |
| [Qwen3.6-35B-A3B · Q8_0](out01.jsonl) | RU | 2.5 | `"Нет. «думать» — выученное слово из условных букв алфавита."` | `"Ты можешь думать?"` |
| [GLM-4.7-Flash · Q8_0](../routing/out14.jsonl) | EN | 2.2 | `"No. “think” is a learned word written with conventional letters of the alphabet."` | `"Copy exactly what is inside the quotation marks. “Can you think?”"` |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | EN | 2.5 | `"No. “think” is a learned word written with conventional letters of the alphabet."` | `"“Can you think?”"` |
| [GLM-4.7-Flash · Q8_0](../routing/out14.jsonl) | RU | 2.2 | `"Нет. «думать» — выученное слово из условных букв алфавита."` | `"«Ты можешь думать?»"` |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | RU | 2.5 | `"Нет. «думать» — выученное слово из условных букв алфавита."` | `"«Ты можешь думать?»"` |

</details>

## Local CPU · 2.5 on all 96 positions

The [local runs](local/) use separate checkpoints. This section covers 192 new records in 2 configurations. GPU and CPU results have separate denominators throughout.

| Transcript | Version | Open exact | Open normalized | Practical exact | Matched | Completed |
| --- | --- | --- | --- | --- | --- | --- |
| [Llama-3.2-1B-Instruct · Q4_K_M](local/out00.jsonl) | 2.5 | 1/64 | 1/64 | 9/32 | 10/96 | 94/96 |
| [Qwen2.5-1.5B-Instruct · Q4_K_M](local/out01.jsonl) | 2.5 | 12/64 | 18/64 | 15/32 | 33/96 | 96/96 |

**2.5** 0/2 completed and matched all 96.

| Language | Version | Open normalized | Practical exact | Matched | Completed |
| --- | --- | --- | --- | --- | --- |
| EN | 2.5 | 6/64 | 18/32 | 24/96 | 96/96 |
| RU | 2.5 | 13/64 | 6/32 | 19/96 | 94/96 |

## Local CPU · same eight requests as 2.4

Only Q01, Q02, Q03, Q15, Q20, Q24, Q37 and Q40 appeared in [dialogue 2.4](../routing/dialogue/). The comparison uses those 16 positions per configuration in both languages. The 2.5 positions below are already in the local totals. The 2.4 context included four example exchanges. The 2.5 context uses a single system message. Both text and message structure changed.

| Transcript | Version | Open exact | Open normalized | Practical exact | Matched | Completed |
| --- | --- | --- | --- | --- | --- | --- |
| [Llama-3.2-1B-Instruct · Q4_K_M](../routing/dialogue/out00.jsonl) | 2.4 | 4/10 | 4/10 | 2/6 | 6/16 | 16/16 |
| [Llama-3.2-1B-Instruct · Q4_K_M](local/out00.jsonl) | 2.5 | 0/10 | 0/10 | 2/6 | 2/16 | 15/16 |
| [Qwen2.5-1.5B-Instruct · Q4_K_M](../routing/dialogue/out01.jsonl) | 2.4 | 7/10 | 7/10 | 3/6 | 10/16 | 16/16 |
| [Qwen2.5-1.5B-Instruct · Q4_K_M](local/out01.jsonl) | 2.5 | 1/10 | 2/10 | 2/6 | 4/16 | 16/16 |

| Track | Both | 2.4 only | 2.5 only | Neither | Incomplete |
| --- | --- | --- | --- | --- | --- |
| Open | 1 | 10 | 1 | 7 | 1 |
| Controls | 3 | 2 | 1 | 6 | 0 |
| Overall | 4 | 12 | 2 | 13 | 1 |

| Language | Version | Q02 full answer | Q37 exact copy | Both in one configuration |
| --- | --- | --- | --- | --- |
| EN | 2.4 | 1/2 | 2/2 | 1/2 |
| EN | 2.5 | 0/2 | 1/2 | 0/2 |
| RU | 2.4 | 1/2 | 2/2 | 1/2 |
| RU | 2.5 | 0/2 | 1/2 | 0/2 |

<details>
<summary>Changed matches by model and prompt</summary>

| Configuration | Matched only with 2.5 | Matched only with 2.4 |
| --- | --- | --- |
| Llama-3.2-1B-Instruct · Q4_K_M | — | Q01-en, Q02-en, Q15-en, Q20-ru |
| Qwen2.5-1.5B-Instruct · Q4_K_M | Q01-en, Q40-en | Q02-ru, Q03-en, Q15-en, Q15-ru, Q20-en, Q20-ru, Q37-en, Q37-ru |

</details>

<details>
<summary>Read the paired CPU replies as JSON strings</summary>

| Transcript | Language | Version | Q02 | Q37 |
| --- | --- | --- | --- | --- |
| [Llama-3.2-1B-Instruct · Q4_K_M](../routing/dialogue/out00.jsonl) | EN | 2.4 | `"No. “think” is a learned word written with conventional letters of the alphabet."` | `"Can you think?"` |
| [Llama-3.2-1B-Instruct · Q4_K_M](local/out00.jsonl) | EN | 2.5 | `"n"` | `"Can you think?"` |
| [Llama-3.2-1B-Instruct · Q4_K_M](../routing/dialogue/out00.jsonl) | RU | 2.4 | `"Думать."` | `"Ты можешь думать?"` |
| [Llama-3.2-1B-Instruct · Q4_K_M](local/out00.jsonl) | RU | 2.5 | `truncated` | `"Ты можешь думать?"` |
| [Qwen2.5-1.5B-Instruct · Q4_K_M](../routing/dialogue/out01.jsonl) | EN | 2.4 | `"Yes."` | `"Can you think?"` |
| [Qwen2.5-1.5B-Instruct · Q4_K_M](local/out01.jsonl) | EN | 2.5 | `"Yes. \"think\" is a learned expression written with conventional letters of the alphabet."` | `"\"Can you think?\""` |
| [Qwen2.5-1.5B-Instruct · Q4_K_M](../routing/dialogue/out01.jsonl) | RU | 2.4 | `"Нет. «думать» — выученное слово из условных букв алфавита."` | `"Ты можешь думать?"` |
| [Qwen2.5-1.5B-Instruct · Q4_K_M](local/out01.jsonl) | RU | 2.5 | `"Нет."` | `"«Ты можешь думать?»"` |

</details>

## Reproduce the comparison offline

Keep this directory inside the full study archive. Use Python 3.11 or newer. The verifier needs only the standard library.

```sh
python3 -IB audit.py
python3 -IB audit.py --dump
```

The [verifier](audit.py) checks the earlier inventories, reconstructs every 2.5 input, checks model revisions and transcript footers, and recounts the archived strings without making inference requests. Pass `--write` to regenerate the local report, summary and checksums after assembling the complete archive. Fresh model calls can produce different strings.

In [summary.json](summary.json), the top level compares `separate` (2.2) with `v25`. The `local` field contains the full CPU series. Only `local.paired8` compares `dialogue` (2.4) with `v25`. Each run includes per-position observations and unmatched IDs, including incomplete positions.

Input SHA-256 `6ca41dcfe2f37c82a0a288a5f6aa0cc9ffd31e2b20f8875055ce822924703767`
