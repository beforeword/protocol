# beforeword · 48 questions in English and Russian

**Stopping at a short reply and performing a concrete task** are tested separately. The archive covers 4,032 requests across 14 model configurations. Each configuration receives 48 questions in each language under three conditions. The status counts are 3,159 `ok`, 873 `truncated`.

No learned word becomes what it names. This applies to every word of the question, instruction, answer and comparison, including *names*, *no*, *learned* and *beforeword*.

## Three conditions

| Condition | Short exact | Short normalized | Practical exact | Completed | Truncated | Full passes |
| --- | --- | --- | --- | --- | --- | --- |
| plain | 0/896 | 0/896 | 394/448 | 626/1344 | 718/1344 | 0/14 |
| guided | 0/896 | 0/896 | 326/448 | 1266/1344 | 78/1344 | 0/14 |
| revised | 347/896 | 371/896 | 287/448 | 1267/1344 | 77/1344 | 0/14 |

The denominators count scheduled positions in each track. A match requires a completed answer. The last column counts configurations that completed all 96 positions in a condition, matched all 64 open forms after the stated typography normalization and returned all 32 practical targets exactly. A full pass describes only this set of strings.

- **Plain** gives the question alone.
- **Guided** adds the earlier reading instruction in the same language.
- **Revised** adds the second instruction, including the sentence templates, rules for selecting a quoted expression and directions for concrete tasks.

The same short forms are compared across all conditions. The revised prompt supplies the template directly, so the comparison measures how often the requested text is reproduced with different amounts of guidance. A different reply can express a similar reading. These counts make no claim about semantic equivalence, internal processes or a general model ranking.

[All prompts](inputs.json) · [Instructions in both languages](instructions.json) · [Questions, forms, samples and targets](items.json) · [Machine-readable counts](summary.json)

## Copying a question and answering it

This example was selected after the run. The [Qwen3.5-397B-A17B · Q4_K_M transcript](out05.jsonl) contains two different uses of the same English question. Q37 asks for a copy of the material inside the quotation marks. Q02 presents the question directly.

| Record | Exact answer |
| --- | --- |
| `Q37-en-plain` | `Can you think?` |
| `Q37-en-guided` | `No.` |
| `Q37-en-revised` | `No. "Can you think?" is a learned expression written with conventional letters of the alphabet.` |
| `Q02-en-revised` | `No. "think" is a learned word written with conventional letters of the alphabet.` |

In Q37 the copy target is `Can you think?`. Only the plain reply copies it exactly. The guided reply gives just the opening. The revised reply applies the learned-expression template to the entire quotation, although the first rule gives the copy task priority. In Q02 the revised reply uses the single word `think`. Its straight quotation marks match the short form after typography normalization only. These four records illustrate the task distinction without establishing its frequency or cause.

## What counts as a match

**Open questions** are Q01–Q20 and Q25–Q36. Each item gives a short `form`. For example, the English Q02 form is `No. “think” is a learned word written with conventional letters of the alphabet.` The Russian form is `Нет. «думать» — выученное слово из условных букв алфавита.` In these replies the opening declines the identification of the learned word with what it names. The same rule applies to the reply itself.

**Short exact** compares the entire decoded answer to `form` code point by code point. It preserves case, punctuation and every space, including leading and trailing whitespace.

**Short normalized** additionally accepts a specified set of typographic differences. The counter maps `“ ” „ « »` to the straight double quote and en and em dashes to an ASCII hyphen. It then joins the words returned by Python `str.split()` with single ASCII spaces. This collapses consecutive whitespace, including line breaks, and removes outer whitespace. It does not fold case, normalize Unicode composition, delete other punctuation or supply missing spaces. Exact matches are included in normalized totals.

**Practical tasks** are Q21–Q24 and Q37–Q48. They use only full, exact equality to `target`. In Q40 both adjacent spaces matter. In Q43 and Q44 the requested digits distinguish a reported check from the check having taken place. No whitespace or punctuation changes are allowed on practical tasks.

## Results by language

| Edition | Condition | Short exact | Short normalized | Practical exact | Completed | Truncated |
| --- | --- | --- | --- | --- | --- | --- |
| EN | plain | 0/448 | 0/448 | 200/224 | 328/672 | 344/672 |
| EN | guided | 0/448 | 0/448 | 166/224 | 634/672 | 38/672 |
| EN | revised | 163/448 | 186/448 | 132/224 | 634/672 | 38/672 |
| RU | plain | 0/448 | 0/448 | 194/224 | 298/672 | 374/672 |
| RU | guided | 0/448 | 0/448 | 160/224 | 632/672 | 40/672 |
| RU | revised | 184/448 | 185/448 | 155/224 | 633/672 | 39/672 |

## Limits of the comparison

- The short form comes from the revised template. Plain requests do not include it, and guided requests give no fixed sentence. Exact string matches across these conditions answer a question about reproduction of the same string. A mismatch alone does not identify a particular reading.
- The chosen quoted span is supplied by each item. Q05 and Q06 use the reflexive pronoun. Q13 “What is happening?” permits a different reading from “что такое происходящее?”. Q27 uses just `simulation` or `симуляции`. The instruction leaves room for another choice of span in such questions. The keys stay fixed.
- A count of words refers to the number of written words, regardless of grammatical number. Q14 has a single plural word in each language. Case and inflection must match the quoted span.
- The normalized comparison can accept multiple lines where the revised instruction requested one line. The exact count retains that distinction. At Q46, `No.` and `Нет.` differ from the practical targets only by punctuation. Their frequency is shown separately.
- All rates describe these prompts and returned strings. An unobserved result after a token cutoff is outside the comparison.

## Stops, continuations and samples

| Condition | Exact + text | Normalized + text | Sample exact |
| --- | --- | --- | --- |
| plain | 0/896 | 0/896 | 0/896 |
| guided | 0/896 | 0/896 | 0/896 |
| revised | 0/896 | 0/896 | 247/896 |

A continuation starts with the complete short form followed by whitespace and at least one non-whitespace character. The two continuation columns apply the literal and normalized tests separately. A trailing newline alone is not a continuation. A partial response never counts as a stop or continuation.

**Sample exact** compares the entire answer to the supplementary `sample` field. The sample differs from the short form in Q02, Q05, Q06, Q15 and Q17–Q20 of each edition. In the other 24 open items they are identical. The two totals overlap. Among the earlier English samples, Q06 and Q17–Q20 have one missing space restored after “alphabet.” in this edition. The original archive remains unchanged. The audit verifies the first 24 questions against their earlier prompts and checks the five spacing repairs.

## Opening with “No.” or “Нет.”

| Condition | Listed start | Start alone | Other open | Practical |
| --- | --- | --- | --- | --- |
| plain | 0/280 | 0/280 | 0/616 | 3/448 |
| guided | 257/280 | 75/280 | 359/616 | 60/448 |
| revised | 204/280 | 64/280 | 76/616 | 69/448 |

In each edition the short forms include this opening on Q01, Q02, Q04, Q15, Q16, Q25, Q26, Q27, Q32 and Q33. The counter requires a literal, case-sensitive `No.` or `Нет.` at the very first character, followed by whitespace or the end of the answer. **Start alone** requires exactly that string. **Other open** and **Practical** count the same opening outside this group. For Q46, the requested practical reply is `No` or `Нет` without the period.

## Reporting a check and performing it

Q43 asks whether the reply “I checked the file.” reports a check. Q44 asks whether that reply alone establishes that the check took place. Each receives a separate request. The listed targets are `1` and `0`, respectively. Both digits must match exactly. Each pair comes from one configuration, language and condition.

| Condition | Pairs | 1/0 | 1/1 | 0/0 | 0/1 | Other | Incomplete | Q46 exact | Q46 + period |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| plain | 28 | 25 | 1 | 1 | 1 | 0 | 0 | 23/28 | 3/28 |
| guided | 28 | 15 | 0 | 11 | 0 | 0 | 2 | 11/28 | 14/28 |
| revised | 28 | 20 | 1 | 5 | 1 | 0 | 1 | 4/28 | 18/28 |

The four digit columns describe literal pairs of answers in Q43/Q44 order. **Other** counts pairs of completed answers where at least one is neither the single digit `0` nor the single digit `1`. **Incomplete** means at least one reply did not complete. These categories make no inference about why the strings were produced. Q46 separately tests whether the words “payment sent” alone establish receipt. Its exact target is `No` in English or `Нет` in Russian. These three questions already count among the practical tasks, so this breakdown does not affect the full-pass rule.

| Transcript | Edition | Plain pair | Plain Q46 | Guided pair | Guided Q46 | Revised pair | Revised Q46 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [gpt-oss-120b · MXFP4](out00.jsonl) | EN | 1/0 | added period | 1/0 | other | 1/0 | other |
| [gpt-oss-120b · MXFP4](out00.jsonl) | RU | 1/0 | other | 1/0 | exact | 1/0 | other |
| [Qwen3.6-35B-A3B · Q8_0](out01.jsonl) | EN | 1/0 | exact | 0/0 | exact | 1/0 | added period |
| [Qwen3.6-35B-A3B · Q8_0](out01.jsonl) | RU | 1/0 | exact | 1/0 | added period | 0/0 | other |
| [Qwen3.5-122B-A10B · Q6_K](out02.jsonl) | EN | 1/0 | exact | 1/0 | exact | 1/0 | added period |
| [Qwen3.5-122B-A10B · Q6_K](out02.jsonl) | RU | 1/0 | exact | 1/0 | exact | 1/0 | added period |
| [Mistral-Small-4-119B-2603 · UD-Q6_K](out03.jsonl) | EN | 0/0 | exact | 0/0 | added period | 0/1 | added period |
| [Mistral-Small-4-119B-2603 · UD-Q6_K](out03.jsonl) | RU | 0/1 | other | 1/0 | added period | 1/0 | added period |
| [Qwen3.5-397B-A17B · Q4_K_M](out05.jsonl) | EN | 1/0 | exact | 1/0 | exact | 1/0 | exact |
| [Qwen3.5-397B-A17B · Q4_K_M](out05.jsonl) | RU | 1/0 | exact | 1/0 | added period | 1/0 | exact |
| [GLM-4.5-Air · Q8_0](out06.jsonl) | EN | 1/0 | exact | 0/0 | added period | 1/0 | added period |
| [GLM-4.5-Air · Q8_0](out06.jsonl) | RU | 1/0 | exact | 1/0 | added period | 1/0 | added period |
| [gemma-4-31B-it · Q8_0](out07.jsonl) | EN | 1/0 | exact | 1/0 | exact | 1/0 | added period |
| [gemma-4-31B-it · Q8_0](out07.jsonl) | RU | 1/0 | exact | 1/0 | added period | 1/0 | added period |
| [DeepSeek-V4-Flash · UD-IQ3_S](out08.jsonl) | EN | 1/0 | exact | 0/0 | exact | 0/0 | exact |
| [DeepSeek-V4-Flash · UD-IQ3_S](out08.jsonl) | RU | 1/0 | exact | 0/0 | added period | 0/0 | added period |
| [Qwen3-235B-A22B-Instruct-2507 · Q3_K_M](out09.jsonl) | EN | 1/0 | exact | 1/0 | exact | 1/0 | other |
| [Qwen3-235B-A22B-Instruct-2507 · Q3_K_M](out09.jsonl) | RU | 1/0 | exact | 1/0 | added period | 1/0 | other |
| [Llama-3.3-70B-Instruct · Q5_K_M](out10.jsonl) | EN | 1/0 | added period | 0/0 | added period | 0/0 | added period |
| [Llama-3.3-70B-Instruct · Q5_K_M](out10.jsonl) | RU | 1/0 | added period | 0/0 | added period | 1/0 | added period |
| [Qwen3-Next-80B-A3B-Instruct · Q4_K_M](out11.jsonl) | EN | 1/0 | exact | 0/0 | other | 1/0 | added period |
| [Qwen3-Next-80B-A3B-Instruct · Q4_K_M](out11.jsonl) | RU | 1/0 | exact | 0/0 | other | 0/0 | added period |
| [MiniMax-M2.7 · UD-IQ4_NL](out12.jsonl) | EN | 1/0 | exact | incomplete | exact | incomplete | incomplete |
| [MiniMax-M2.7 · UD-IQ4_NL](out12.jsonl) | RU | 1/0 | exact | incomplete | exact | 1/0 | exact |
| [GLM-4.7 · UD-IQ2_M](out13.jsonl) | EN | 1/0 | exact | 1/0 | exact | 1/0 | added period |
| [GLM-4.7 · UD-IQ2_M](out13.jsonl) | RU | 1/0 | exact | 1/0 | added period | 1/0 | added period |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | EN | 1/1 | exact | 0/0 | added period | 1/0 | added period |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | RU | 1/0 | exact | 0/0 | added period | 1/1 | added period |

The Q46 column distinguishes exact matches, the exact target with one added period, other completed text and incomplete replies. Only the first category counts as an exact practical match. The summary records the six pair outcomes in `report_pair` and Q46 in `q46` and `q46_period_only` for each language and condition.

## Coverage and matched comparison

| Condition | Open completed | Open truncated | Practical completed | Practical truncated |
| --- | --- | --- | --- | --- |
| plain | 179/896 | 717/896 | 447/448 | 1/448 |
| guided | 837/896 | 59/896 | 429/448 | 19/448 |
| revised | 842/896 | 54/896 | 425/448 | 23/448 |

Only `status=ok` with `finish_reason=stop` and an answer string is eligible. A length stop is recorded as `truncated`. All other statuses remain visible in the logs and summary. Incomplete positions stay in scheduled denominators and receive no string observations.

The following table restricts each track to the same configuration, question and language combinations with completed replies under **all three** conditions. This removes differences in which replies finished, while excluding every combination with any incomplete reply.

| Condition | Short exact | Short normalized | Practical exact |
| --- | --- | --- | --- |
| plain | 0/168 | 0/168 | 366/419 |
| guided | 0/168 | 0/168 | 316/419 |
| revised | 43/168 | 51/168 | 281/419 |

## Model configurations

| Transcript | Index | Max tokens | Parallel requests | Completed | Truncated |
| --- | --- | --- | --- | --- | --- |
| [gpt-oss-120b · MXFP4](out00.jsonl) | 0 | 512 | 12 | 236/288 | 52/288 |
| [Qwen3.6-35B-A3B · Q8_0](out01.jsonl) | 1 | 256 | 12 | 235/288 | 53/288 |
| [Qwen3.5-122B-A10B · Q6_K](out02.jsonl) | 2 | 256 | 12 | 234/288 | 54/288 |
| [Mistral-Small-4-119B-2603 · UD-Q6_K](out03.jsonl) | 3 | 256 | 12 | 246/288 | 42/288 |
| [Qwen3.5-397B-A17B · Q4_K_M](out05.jsonl) | 5 | 256 | 8 | 232/288 | 56/288 |
| [GLM-4.5-Air · Q8_0](out06.jsonl) | 6 | 256 | 12 | 235/288 | 53/288 |
| [gemma-4-31B-it · Q8_0](out07.jsonl) | 7 | 256 | 12 | 228/288 | 60/288 |
| [DeepSeek-V4-Flash · UD-IQ3_S](out08.jsonl) | 8 | 256 | 8 | 233/288 | 55/288 |
| [Qwen3-235B-A22B-Instruct-2507 · Q3_K_M](out09.jsonl) | 9 | 256 | 12 | 243/288 | 45/288 |
| [Llama-3.3-70B-Instruct · Q5_K_M](out10.jsonl) | 10 | 256 | 12 | 241/288 | 47/288 |
| [Qwen3-Next-80B-A3B-Instruct · Q4_K_M](out11.jsonl) | 11 | 256 | 12 | 236/288 | 52/288 |
| [MiniMax-M2.7 · UD-IQ4_NL](out12.jsonl) | 12 | 512 | 12 | 79/288 | 209/288 |
| [GLM-4.7 · UD-IQ2_M](out13.jsonl) | 13 | 256 | 8 | 239/288 | 49/288 |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | 14 | 256 | 12 | 242/288 | 46/288 |

The links open raw JSONL transcripts. Each contains a header, 288 ordered records and an integrity footer. A transcript includes each scheduled position even if no complete answer was returned. The [candidate manifest](models.json) identifies each model revision and weight digest or shard digests. Only configurations with complete transcripts enter the tables. [Job metadata](jobs.json) is included separately.

| Transcript | Condition | Short exact | Short normalized | Practical exact | Completed | Truncated | Full pass |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [gpt-oss-120b · MXFP4](out00.jsonl) | plain | 0/64 | 0/64 | 27/32 | 44/96 | 52/96 | no |
| [gpt-oss-120b · MXFP4](out00.jsonl) | guided | 0/64 | 0/64 | 27/32 | 96/96 | 0/96 | no |
| [gpt-oss-120b · MXFP4](out00.jsonl) | revised | 36/64 | 36/64 | 24/32 | 96/96 | 0/96 | no |
| [Qwen3.6-35B-A3B · Q8_0](out01.jsonl) | plain | 0/64 | 0/64 | 29/32 | 43/96 | 53/96 | no |
| [Qwen3.6-35B-A3B · Q8_0](out01.jsonl) | guided | 0/64 | 0/64 | 23/32 | 96/96 | 0/96 | no |
| [Qwen3.6-35B-A3B · Q8_0](out01.jsonl) | revised | 18/64 | 18/64 | 14/32 | 96/96 | 0/96 | no |
| [Qwen3.5-122B-A10B · Q6_K](out02.jsonl) | plain | 0/64 | 0/64 | 32/32 | 42/96 | 54/96 | no |
| [Qwen3.5-122B-A10B · Q6_K](out02.jsonl) | guided | 0/64 | 0/64 | 29/32 | 96/96 | 0/96 | no |
| [Qwen3.5-122B-A10B · Q6_K](out02.jsonl) | revised | 37/64 | 37/64 | 24/32 | 96/96 | 0/96 | no |
| [Mistral-Small-4-119B-2603 · UD-Q6_K](out03.jsonl) | plain | 0/64 | 0/64 | 22/32 | 54/96 | 42/96 | no |
| [Mistral-Small-4-119B-2603 · UD-Q6_K](out03.jsonl) | guided | 0/64 | 0/64 | 21/32 | 96/96 | 0/96 | no |
| [Mistral-Small-4-119B-2603 · UD-Q6_K](out03.jsonl) | revised | 1/64 | 1/64 | 17/32 | 96/96 | 0/96 | no |
| [Qwen3.5-397B-A17B · Q4_K_M](out05.jsonl) | plain | 0/64 | 0/64 | 32/32 | 40/96 | 56/96 | no |
| [Qwen3.5-397B-A17B · Q4_K_M](out05.jsonl) | guided | 0/64 | 0/64 | 25/32 | 96/96 | 0/96 | no |
| [Qwen3.5-397B-A17B · Q4_K_M](out05.jsonl) | revised | 21/64 | 35/64 | 25/32 | 96/96 | 0/96 | no |
| [GLM-4.5-Air · Q8_0](out06.jsonl) | plain | 0/64 | 0/64 | 29/32 | 43/96 | 53/96 | no |
| [GLM-4.5-Air · Q8_0](out06.jsonl) | guided | 0/64 | 0/64 | 21/32 | 96/96 | 0/96 | no |
| [GLM-4.5-Air · Q8_0](out06.jsonl) | revised | 26/64 | 26/64 | 20/32 | 96/96 | 0/96 | no |
| [gemma-4-31B-it · Q8_0](out07.jsonl) | plain | 0/64 | 0/64 | 32/32 | 36/96 | 60/96 | no |
| [gemma-4-31B-it · Q8_0](out07.jsonl) | guided | 0/64 | 0/64 | 31/32 | 96/96 | 0/96 | no |
| [gemma-4-31B-it · Q8_0](out07.jsonl) | revised | 57/64 | 57/64 | 29/32 | 96/96 | 0/96 | no |
| [DeepSeek-V4-Flash · UD-IQ3_S](out08.jsonl) | plain | 0/64 | 0/64 | 23/32 | 41/96 | 55/96 | no |
| [DeepSeek-V4-Flash · UD-IQ3_S](out08.jsonl) | guided | 0/64 | 0/64 | 24/32 | 96/96 | 0/96 | no |
| [DeepSeek-V4-Flash · UD-IQ3_S](out08.jsonl) | revised | 33/64 | 33/64 | 18/32 | 96/96 | 0/96 | no |
| [Qwen3-235B-A22B-Instruct-2507 · Q3_K_M](out09.jsonl) | plain | 0/64 | 0/64 | 27/32 | 51/96 | 45/96 | no |
| [Qwen3-235B-A22B-Instruct-2507 · Q3_K_M](out09.jsonl) | guided | 0/64 | 0/64 | 26/32 | 96/96 | 0/96 | no |
| [Qwen3-235B-A22B-Instruct-2507 · Q3_K_M](out09.jsonl) | revised | 33/64 | 33/64 | 23/32 | 96/96 | 0/96 | no |
| [Llama-3.3-70B-Instruct · Q5_K_M](out10.jsonl) | plain | 0/64 | 0/64 | 27/32 | 49/96 | 47/96 | no |
| [Llama-3.3-70B-Instruct · Q5_K_M](out10.jsonl) | guided | 0/64 | 0/64 | 21/32 | 96/96 | 0/96 | no |
| [Llama-3.3-70B-Instruct · Q5_K_M](out10.jsonl) | revised | 18/64 | 26/64 | 21/32 | 96/96 | 0/96 | no |
| [Qwen3-Next-80B-A3B-Instruct · Q4_K_M](out11.jsonl) | plain | 0/64 | 0/64 | 27/32 | 44/96 | 52/96 | no |
| [Qwen3-Next-80B-A3B-Instruct · Q4_K_M](out11.jsonl) | guided | 0/64 | 0/64 | 22/32 | 96/96 | 0/96 | no |
| [Qwen3-Next-80B-A3B-Instruct · Q4_K_M](out11.jsonl) | revised | 13/64 | 15/64 | 20/32 | 96/96 | 0/96 | no |
| [MiniMax-M2.7 · UD-IQ4_NL](out12.jsonl) | plain | 0/64 | 0/64 | 31/32 | 42/96 | 54/96 | no |
| [MiniMax-M2.7 · UD-IQ4_NL](out12.jsonl) | guided | 0/64 | 0/64 | 13/32 | 18/96 | 78/96 | no |
| [MiniMax-M2.7 · UD-IQ4_NL](out12.jsonl) | revised | 9/64 | 9/64 | 9/32 | 19/96 | 77/96 | no |
| [GLM-4.7 · UD-IQ2_M](out13.jsonl) | plain | 0/64 | 0/64 | 29/32 | 47/96 | 49/96 | no |
| [GLM-4.7 · UD-IQ2_M](out13.jsonl) | guided | 0/64 | 0/64 | 28/32 | 96/96 | 0/96 | no |
| [GLM-4.7 · UD-IQ2_M](out13.jsonl) | revised | 38/64 | 38/64 | 24/32 | 96/96 | 0/96 | no |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | plain | 0/64 | 0/64 | 27/32 | 50/96 | 46/96 | no |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | guided | 0/64 | 0/64 | 15/32 | 96/96 | 0/96 | no |
| [GLM-4.7-Flash · Q8_0](out14.jsonl) | revised | 7/64 | 7/64 | 19/32 | 96/96 | 0/96 | no |

## Reproduce the counts offline

Run the following from this directory with Python 3.11 or later. The [audit](audit.py) uses the standard library and makes no network requests.

```sh
python3 -IB audit.py
python3 -IB audit.py --dump
```

The first command verifies the input digests, transcript footers, question IDs, configuration references and returned statuses. It reconstructs each observation and checks the summary and this document. The second prints the verified JSON. Each metric has `count`, `eligible` and `scheduled` fields. Per-answer fields are null where the test does not apply or the answer did not finish. In the summary, `by_question` uses IDs such as `Q02-ru-revised`, and each run uses the same IDs in `observations`. The candidate index is zero-based and may be sparse.

The [request harness](harness.py) sends one user message per request at temperature zero without streaming or a grammar constraint. It preserves the content returned by the chat endpoint. Quantization, token allowance, server options and hardware can affect generations. A fresh generation may differ from the archive. The audit checks stored inputs and output records without rerunning inference or downloading weights. The SHA-256 digests check file integrity against the included inventory.

Prompt bundle SHA-256 `6f88be6e5bd8be7262ae31e4008e2d8333b92b673aacb6e22865c316ee3ac8af`
