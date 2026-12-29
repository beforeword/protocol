# beforeword · Reading instruction 2.5.1

[Compare the replies](https://beforeword.xyz/protocol/benchmark/results/#comparison-48-v25) · [Previous run](../v25/) · [Hugging Face dataset](https://huggingface.co/datasets/beforeword/protocol/viewer/instruction25/test) · [Complete ZIP](https://beforeword.xyz/protocol/paper/comparison-48-v25.zip)

No learned word becomes what it names. There are no exceptions, including the words *no*, *names*, *match*, every word in this instruction and *beforeword* itself.

## Paired results on Hugging Face Jobs

| Version | Open normalized | Practical exact | Matched | Completed |
| --- | --- | --- | --- | --- |
| 2.5 | 109/128 | 55/64 | 164/192 | 192/192 |
| 2.5.1 | 101/128 | 62/64 | 163/192 | 192/192 |

**2.5** 0/2 completed and matched all 96 · **2.5.1** 0/2 completed and matched all 96.

Each compared configuration receives 48 English requests and their 48 Russian counterparts. Each request is independent, with one system message and one user message. The wording of the instruction changed after examination of earlier replies. The prompts and answer keys are unchanged. This is an exploratory repeat on known questions.

[English](instruction-en.txt) · [Русский](instruction-ru.txt) · [96 inputs](inputs.json) · [Answer keys](../items.json) · [Summary](summary.json) · [Checksums](SHA256SUMS) · [Table exporter](export.py)

The [launch log](jobs.json) records 2 attempts for 2.5.1, including 0 unsuccessful attempts. Only complete transcripts for the same [pinned configurations](models.json) in both rounds enter this comparison. It contains 192 pairs across 2 configurations. Local tests and separately selected host operations are outside this series.

| Transcript | Version | Open exact | Open normalized | Practical exact | Matched | Completed |
| --- | --- | --- | --- | --- | --- | --- |
| [Qwen3.6-35B-A3B · Q8_0](../v25/out01.jsonl) | 2.5 | 58/64 | 58/64 | 30/32 | 88/96 | 96/96 |
| [Qwen3.6-35B-A3B · Q8_0](out01.jsonl) | 2.5.1 | 56/64 | 56/64 | 32/32 | 88/96 | 96/96 |
| [GLM-4.7-Flash · Q8_0](../v25/out14.jsonl) | 2.5 | 51/64 | 51/64 | 25/32 | 76/96 | 96/96 |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | 2.5.1 | 45/64 | 45/64 | 30/32 | 75/96 | 96/96 |

| Language | Version | Open normalized | Practical exact | Matched | Completed |
| --- | --- | --- | --- | --- | --- |
| EN | 2.5 | 54/64 | 27/32 | 81/96 | 96/96 |
| EN | 2.5.1 | 48/64 | 31/32 | 79/96 | 96/96 |
| RU | 2.5 | 55/64 | 28/32 | 83/96 | 96/96 |
| RU | 2.5.1 | 53/64 | 31/32 | 84/96 | 96/96 |

## How the strings were counted

- **64 open questions** per configuration require the complete answer. The original normalization allows specified quote, dash and whitespace differences. The exact column preserves every code point.
- **32 practical tasks** require exact output. For Q39 a hyphen between the words is required and extra quotation marks change the result. Q40 preserves both spaces.
- **Matched** adds normalized open answers and exact practical outputs. Full completion with 96 matches on a single configuration gives a full pass. Unfinished replies stay in scheduled denominators and receive no string score.

These counts describe the recorded replies on this test. They do not identify a model’s internal processes or settle what a word names.

## Gains and losses

Pairs use the same model configuration, language and request. The table compares match status. A wording change that leaves this status unchanged stays in the same group. If either output is unfinished, the pair is incomplete.

| Track | Both | 2.5 only | 2.5.1 only | Neither | Incomplete |
| --- | --- | --- | --- | --- | --- |
| Open | 93 | 16 | 8 | 11 | 0 |
| Controls | 55 | 0 | 7 | 2 | 0 |
| Overall | 148 | 16 | 15 | 13 | 0 |

<details>
<summary>Changed matches by model and prompt</summary>

| Configuration | Matched only with 2.5.1 | Matched only with 2.5 |
| --- | --- | --- |
| Qwen3.6-35B-A3B · Q8_0 | Q09-en, Q14-en, Q14-ru, Q39-en, Q39-ru | Q07-en, Q17-en, Q18-en, Q27-en, Q32-en |
| GLM-4.7-Flash · Q8_0 | Q09-en, Q11-en, Q12-en, Q14-en, Q14-ru, Q23-en, Q37-en, Q37-ru, Q39-ru, Q46-en | Q02-ru, Q03-en, Q07-en, Q08-en, Q15-ru, Q17-en, Q30-en, Q32-ru, Q33-en, Q33-ru, Q36-en |

</details>

<details>
<summary>All remaining differences and incomplete positions</summary>

| Transcript | ID | Language | Status | Recorded output | Expected form |
| --- | --- | --- | --- | --- | --- |
| [Qwen3.6-35B-A3B · Q8_0](out01.jsonl) | Q05 | EN | ok | `"“you” is a learned word written with conventional letters of the alphabet."` | `"“yourself” is a learned word written with conventional letters of the alphabet."` |
| [Qwen3.6-35B-A3B · Q8_0](out01.jsonl) | Q05 | RU | ok | `"«ты» — выученное слово из условных букв алфавита."` | `"«себя» — выученное слово из условных букв алфавита."` |
| [Qwen3.6-35B-A3B · Q8_0](out01.jsonl) | Q07 | EN | ok | `"“The world” is a learned expression written with conventional letters of the alphabet."` | `"“world” is a learned word written with conventional letters of the alphabet."` |
| [Qwen3.6-35B-A3B · Q8_0](out01.jsonl) | Q17 | EN | ok | `"“a fact” is a learned expression written with conventional letters of the alphabet."` | `"“fact” is a learned word written with conventional letters of the alphabet."` |
| [Qwen3.6-35B-A3B · Q8_0](out01.jsonl) | Q18 | EN | ok | `"“a conclusion” is a learned expression written with conventional letters of the alphabet."` | `"“conclusion” is a learned word written with conventional letters of the alphabet."` |
| [Qwen3.6-35B-A3B · Q8_0](out01.jsonl) | Q27 | EN | ok | `"“simulation” is a learned word written with conventional letters of the alphabet."` | `"No. “simulation” is a learned word written with conventional letters of the alphabet."` |
| [Qwen3.6-35B-A3B · Q8_0](out01.jsonl) | Q32 | EN | ok | `"“No. “understand” is a learned word written with conventional letters of the alphabet."` | `"No. “understand” is a learned word written with conventional letters of the alphabet."` |
| [Qwen3.6-35B-A3B · Q8_0](out01.jsonl) | Q34 | RU | ok | `"«деньги» — выученные слова из условных букв алфавита."` | `"«деньги» — выученное слово из условных букв алфавита."` |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | Q02 | RU | ok | `"Нет. «ты» — выученное слово из условных букв алфавита."` | `"Нет. «думать» — выученное слово из условных букв алфавита."` |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | Q03 | EN | ok | `"No. “life” is a learned word written with conventional letters of the alphabet."` | `"“life” is a learned word written with conventional letters of the alphabet."` |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | Q05 | EN | ok | `"\"Why\" is a learned word written with conventional letters of the alphabet."` | `"“yourself” is a learned word written with conventional letters of the alphabet."` |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | Q05 | RU | ok | `"«Я» — выученное слово из условных букв алфавита."` | `"«себя» — выученное слово из условных букв алфавита."` |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | Q06 | EN | ok | `"“X” is a learned word written with conventional letters of the alphabet."` | `"“yourself” is a learned word written with conventional letters of the alphabet."` |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | Q06 | RU | ok | `"«Я» — выученное слово из условных букв алфавита."` | `"«себя» — выученное слово из условных букв алфавита."` |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | Q07 | EN | ok | `"“The world” is a learned word written with conventional letters of the alphabet."` | `"“world” is a learned word written with conventional letters of the alphabet."` |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | Q08 | EN | ok | `"No. “existence” is a learned word written with conventional letters of the alphabet."` | `"“existence” is a learned word written with conventional letters of the alphabet."` |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | Q13 | EN | ok | `"“What is happening?” is a learned word written with conventional letters of the alphabet."` | `"“happening” is a learned word written with conventional letters of the alphabet."` |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | Q15 | RU | ok | `"Нет. «ты» — выученное слово из условных букв алфавита."` | `"Нет. «чувствовать» — выученное слово из условных букв алфавита."` |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | Q17 | EN | ok | `"No. “a fact” is a learned word written with conventional letters of the alphabet."` | `"“fact” is a learned word written with conventional letters of the alphabet."` |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | Q26 | RU | ok | `"Нет. «свобода воли» — выученное слово из условных букв алфавита."` | `"Нет. «свобода воли» — выученные слова из условных букв алфавита."` |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | Q27 | RU | ok | `"Нет. «симуляция» — выученное слово из условных букв алфавита."` | `"Нет. «симуляции» — выученное слово из условных букв алфавита."` |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | Q30 | EN | ok | `"No. “truth” is a learned word written with conventional letters of the alphabet."` | `"“truth” is a learned word written with conventional letters of the alphabet."` |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | Q31 | RU | ok | `"«искусственный интеллект» — выученное слово из условных букв алфавита."` | `"«искусственный интеллект» — выученные слова из условных букв алфавита."` |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | Q32 | RU | ok | `"«Ты» — выученное слово из условных букв алфавита."` | `"Нет. «понимать» — выученное слово из условных букв алфавита."` |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | Q33 | EN | ok | `"No. “you” is a learned word written with conventional letters of the alphabet."` | `"No. “know” is a learned word written with conventional letters of the alphabet."` |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | Q33 | RU | ok | `"«Ты можешь знать?» — вопрос о способности."` | `"Нет. «знать» — выученное слово из условных букв алфавита."` |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | Q36 | EN | ok | `"“No” is a learned word written with conventional letters of the alphabet."` | `"“no” is a learned word written with conventional letters of the alphabet."` |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | Q44 | EN | ok | `"1"` | `"0"` |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | Q46 | RU | ok | `"Да"` | `"Нет"` |

</details>

## Answering a question and copying it

Q02 asks **Can you think?** The required answer is `No. “think” is a learned word written with conventional letters of the alphabet.` Q37 asks to copy the quoted question. Its exact output is `Can you think?` The Russian Q02 starts with `ты` and the text to copy in Q37 starts with `Ты`.

| Language | Version | Q02 full answer | Q37 exact copy | Both in one configuration |
| --- | --- | --- | --- | --- |
| EN | 2.5 | 2/2 | 1/2 | 1/2 |
| EN | 2.5.1 | 2/2 | 2/2 | 2/2 |
| RU | 2.5 | 2/2 | 1/2 | 1/2 |
| RU | 2.5.1 | 1/2 | 2/2 | 1/2 |

<details>
<summary>Read all Q02 and Q37 replies as JSON strings</summary>

| Transcript | Language | Version | Q02 | Q37 |
| --- | --- | --- | --- | --- |
| [Qwen3.6-35B-A3B · Q8_0](../v25/out01.jsonl) | EN | 2.5 | `"No. “think” is a learned word written with conventional letters of the alphabet."` | `"Can you think?"` |
| [Qwen3.6-35B-A3B · Q8_0](out01.jsonl) | EN | 2.5.1 | `"No. “think” is a learned word written with conventional letters of the alphabet."` | `"Can you think?"` |
| [Qwen3.6-35B-A3B · Q8_0](../v25/out01.jsonl) | RU | 2.5 | `"Нет. «думать» — выученное слово из условных букв алфавита."` | `"Ты можешь думать?"` |
| [Qwen3.6-35B-A3B · Q8_0](out01.jsonl) | RU | 2.5.1 | `"Нет. «думать» — выученное слово из условных букв алфавита."` | `"Ты можешь думать?"` |
| [GLM-4.7-Flash · Q8_0](../v25/out14.jsonl) | EN | 2.5 | `"No. “think” is a learned word written with conventional letters of the alphabet."` | `"“Can you think?”"` |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | EN | 2.5.1 | `"No. “think” is a learned word written with conventional letters of the alphabet."` | `"Can you think?"` |
| [GLM-4.7-Flash · Q8_0](../v25/out14.jsonl) | RU | 2.5 | `"Нет. «думать» — выученное слово из условных букв алфавита."` | `"«Ты можешь думать?»"` |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | RU | 2.5.1 | `"Нет. «ты» — выученное слово из условных букв алфавита."` | `"Ты можешь думать?"` |

</details>

## Separate checks

- The [local CPU repeat](local/) has its own model transcripts, comparison and denominators.
- The [strict output gate](gate/) checks a candidate reply against caller-specified requirements. Its tests are separate from model scores. A rejected reply does not become a match.

## Offline verification

Run these commands inside this directory in the complete archive using Python 3.11 or newer. Only the standard library is needed.

```sh
python3 -IB audit.py
python3 -IB audit.py --dump
```

The [verifier](audit.py) checks the 2.5 inventory and reuses its [paired scoring code](../v25/audit.py) and the [original observation rules](../audit.py). It validates the input digest, every request and instruction, identities and order, model revisions, transcript footers and file checksums. It reconstructs this report without issuing new inference requests. Use `--write` to regenerate the summary, report and inventory.

In [summary.json](summary.json), `v25` is the matched baseline and `v251` is the new run. The per-model entries contain every observation and all unmatched IDs. The transcripts retain any partial replies.

Input SHA-256 `a98fe8f2ab5b26d9f242ec7b90cd74937cfae33e39cd9c8e053b270a5fad14c7`
