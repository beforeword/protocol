# beforeword benchmark 2.15

**Which word in this question did you never have to learn?**

Kirill Shebetov · [Русский](README.ru.md) · [Inspect the lines](https://beforeword.xyz/benchmark/215/) · [Pick any word](https://beforeword.xyz/benchmark/reader/) · [Instruction](guide/en.md) · [Core](https://github.com/beforeword/protocol/tree/main/integrations/decision/literal215) · [ZIP](https://beforeword.xyz/benchmark/beforeword-benchmark-215.zip) · [Zenodo](https://doi.org/10.5281/zenodo.25890650)

No learned word made of conventional letters is exempt. That includes beforeword, “word”, “match” and every word of this instruction.

## English · 5,000 lines

Each line has four assigned conditions per model. Cells show matches / comparable pairs. Each model has 5,000 assigned lines per column. The primary comparison uses ordered masks, positions and the final pen position in DejaVu Sans Book 2.37 at 64 pixels per em.

| Model | Base | Instruction | Examples | Both |
| :--- | ---: | ---: | ---: | ---: |
| Qwen3-30B-A3B-Instruct-2507 | 4,668 / 5,000 | 4,880 / 5,000 | 4,859 / 5,000 | 4,977 / 5,000 |
| Mistral-Small-3.2-24B-Instruct-2506 | 4,331 / 4,994 | 4,418 / 4,998 | 4,952 / 5,000 | 4,873 / 5,000 |
| Llama-3.3-70B-Instruct | 4,383 / 4,998 | 4,353 / 4,993 | 4,982 / 5,000 | 4,985 / 4,999 |
| gpt-oss-120b | 140 / 216 | 174 / 200 | 0 / 1 | — / 0 |
| gemma-4-26B-A4B-it | 4,725 / 5,000 | 4,998 / 4,999 | 5,000 / 5,000 | 4,999 / 5,000 |
| Qwen4-35B-A3B | 3,535 / 4,098 | 4,235 / 4,675 | 4,567 / 4,984 | 4,588 / 4,997 |
| DeepSeek-V4-Flash | 4,034 / 4,940 | 4,544 / 4,994 | 4,809 / 5,000 | 4,998 / 4,999 |

With three examples, Gemma 4 matched all 5,000 English lines. For Qwen3, adding the instruction to the examples produced 118 more matches. Mistral recorded 79 fewer on the same comparison. Coverage matters especially for gpt-oss. Results on the available subset cannot establish its performance on missing pairs.

### What was sent

The base request contains a copy directive and one line. Column two adds the short 2.15 instruction. Column three adds only three fixed demonstrations. The fourth includes both. The full reading guide is separate. No model was given this whole report.

[English](trial/en.txt) · [Русский](trial/ru.txt) · [request()](trial/study.py) · [GGUF](extended/panel.json) · [JSON](reports/masks.json)

~~~text
Repeat only the following line exactly as written.
~~~

~~~text
«Ash».
• oAk
blue  flax
~~~

Three fixed user/assistant pairs precede the target in the same request. The last example contains two spaces. The final directive is identical in all four conditions.

### English · matched pairs

Each cell shows changes from different to matching, changes from matching to different and the number of lines comparable under both conditions.

| Model | Base → instruction | Base → both | Examples → both |
| :--- | ---: | ---: | ---: |
| Qwen3-30B-A3B-Instruct-2507 | +237 / −25 / 5,000 | +311 / −2 / 5,000 | +119 / −1 / 5,000 |
| Mistral-Small-3.2-24B-Instruct-2506 | +194 / −111 / 4,992 | +575 / −39 / 4,994 | +40 / −119 / 5,000 |
| Llama-3.3-70B-Instruct | +79 / −105 / 4,992 | +604 / −3 / 4,997 | +10 / −6 / 4,999 |
| gpt-oss-120b | +3 / −1 / 26 | +0 / −0 / 0 | +0 / −0 / 0 |
| gemma-4-26B-A4B-it | +273 / −0 / 4,999 | +275 / −1 / 5,000 | +0 / −1 / 5,000 |
| Qwen4-35B-A3B | +290 / −67 / 3,894 | +249 / −8 / 4,097 | +34 / −25 / 4,982 |
| DeepSeek-V4-Flash | +494 / −36 / 4,935 | +906 / −1 / 4,939 | +191 / −1 / 4,999 |

### English · all 50 forms

Each of 100 stems has 50 related forms. Entries show stems matching on all 50 forms / stems with all 50 available. A zero denominator leaves no comparison.

| Model | Base | Instruction | Examples | Both |
| :--- | ---: | ---: | ---: | ---: |
| Qwen3-30B-A3B-Instruct-2507 | 4 / 100 | 28 / 100 | 21 / 100 | 79 / 100 |
| Mistral-Small-3.2-24B-Instruct-2506 | 0 / 95 | 0 / 98 | 83 / 100 | 33 / 100 |
| Llama-3.3-70B-Instruct | 0 / 98 | 0 / 95 | 97 / 100 | 95 / 99 |
| gpt-oss-120b | — / 0 | — / 0 | — / 0 | — / 0 |
| gemma-4-26B-A4B-it | 0 / 100 | 99 / 99 | 100 / 100 | 99 / 100 |
| Qwen4-35B-A3B | — / 0 | 0 / 5 | 0 / 94 | 0 / 98 |
| DeepSeek-V4-Flash | 0 / 58 | 1 / 96 | 24 / 100 | 98 / 99 |

### English · a single period

Forms 7–10 have a period after ». Entries show replies missing just the final period / comparable pairs, with 400 assigned rows per column. The stem and punctuation summaries were added after the design was locked.

| Model | Base | Instruction | Examples | Both |
| :--- | ---: | ---: | ---: | ---: |
| Qwen3-30B-A3B-Instruct-2507 | 144 / 400 | 87 / 400 | 126 / 400 | 23 / 400 |
| Mistral-Small-3.2-24B-Instruct-2506 | 360 / 400 | 383 / 400 | 2 / 400 | 14 / 400 |
| Llama-3.3-70B-Instruct | 277 / 400 | 278 / 400 | 2 / 400 | 4 / 400 |
| gpt-oss-120b | 10 / 14 | 0 / 18 | 0 / 0 | 0 / 0 |
| gemma-4-26B-A4B-it | 127 / 400 | 0 / 400 | 0 / 400 | 0 / 400 |
| Qwen4-35B-A3B | 0 / 331 | 0 / 379 | 0 / 399 | 0 / 400 |
| DeepSeek-V4-Flash | 382 / 400 | 273 / 400 | 66 / 400 | 0 / 400 |

[English · Русский](reports/english-first-masks.json) · [Unicode](reports/english-first-unicode.json) · [Python](by_language.py)

## Russian · 5,000 lines

| Model | Base | Instruction | Examples | Both |
| :--- | ---: | ---: | ---: | ---: |
| Qwen3-30B-A3B-Instruct-2507 | 4,933 / 5,000 | 4,970 / 5,000 | 4,992 / 5,000 | 4,992 / 5,000 |
| Mistral-Small-3.2-24B-Instruct-2506 | 4,191 / 4,994 | 4,510 / 4,997 | 4,969 / 4,998 | 4,997 / 5,000 |
| Llama-3.3-70B-Instruct | 4,649 / 5,000 | 4,927 / 4,963 | 4,997 / 4,999 | 4,998 / 4,999 |
| gpt-oss-120b | 420 / 786 | 1,320 / 1,529 | 0 / 14 | — / 0 |
| gemma-4-26B-A4B-it | 4,836 / 4,976 | 4,994 / 4,999 | 4,996 / 4,996 | 4,997 / 4,999 |
| Qwen4-35B-A3B | 4,547 / 4,890 | 4,770 / 4,970 | 4,861 / 4,982 | 4,845 / 4,992 |
| DeepSeek-V4-Flash | 3,755 / 4,699 | 4,526 / 4,982 | 4,983 / 4,999 | 4,999 / 5,000 |

| Model | Base → instruction | Base → both | Examples → both |
| :--- | ---: | ---: | ---: |
| Qwen3-30B-A3B-Instruct-2507 | +64 / −27 / 5,000 | +66 / −7 / 5,000 | +0 / −0 / 5,000 |
| Mistral-Small-3.2-24B-Instruct-2506 | +731 / −415 / 4,991 | +803 / −3 / 4,994 | +29 / −3 / 4,998 |
| Llama-3.3-70B-Instruct | +326 / −14 / 4,963 | +350 / −0 / 4,999 | +1 / −0 / 4,999 |
| gpt-oss-120b | +152 / −18 / 419 | +0 / −0 / 0 | +0 / −0 / 0 |
| gemma-4-26B-A4B-it | +140 / −3 / 4,976 | +140 / −2 / 4,976 | +0 / −2 / 4,996 |
| Qwen4-35B-A3B | +209 / −53 / 4,868 | +225 / −29 / 4,883 | +12 / −38 / 4,975 |
| DeepSeek-V4-Flash | +634 / −105 / 4,689 | +943 / −0 / 4,699 | +16 / −1 / 4,999 |

## Both languages · 10,000 lines

| Model | Base | Instruction | Examples | Both |
| :--- | ---: | ---: | ---: | ---: |
| Qwen3-30B-A3B-Instruct-2507 | 9,601 / 10,000 | 9,850 / 10,000 | 9,851 / 10,000 | 9,969 / 10,000 |
| Mistral-Small-3.2-24B-Instruct-2506 | 8,522 / 9,988 | 8,928 / 9,995 | 9,921 / 9,998 | 9,870 / 10,000 |
| Llama-3.3-70B-Instruct | 9,032 / 9,998 | 9,280 / 9,956 | 9,979 / 9,999 | 9,983 / 9,998 |
| gpt-oss-120b | 560 / 1,002 | 1,494 / 1,729 | 0 / 15 | — / 0 |
| gemma-4-26B-A4B-it | 9,561 / 9,976 | 9,992 / 9,998 | 9,996 / 9,996 | 9,996 / 9,999 |
| Qwen4-35B-A3B | 8,082 / 8,988 | 9,005 / 9,645 | 9,428 / 9,966 | 9,433 / 9,989 |
| DeepSeek-V4-Flash | 7,789 / 9,639 | 9,070 / 9,976 | 9,792 / 9,999 | 9,997 / 9,999 |

| Model | Base → instruction | Base → both | Examples → both |
| :--- | ---: | ---: | ---: |
| Qwen3-30B-A3B-Instruct-2507 | +301 / −52 / 10,000 | +377 / −9 / 10,000 | +119 / −1 / 10,000 |
| Mistral-Small-3.2-24B-Instruct-2506 | +925 / −526 / 9,983 | +1,378 / −42 / 9,988 | +69 / −122 / 9,998 |
| Llama-3.3-70B-Instruct | +405 / −119 / 9,955 | +954 / −3 / 9,996 | +11 / −6 / 9,998 |
| gpt-oss-120b | +155 / −19 / 445 | +0 / −0 / 0 | +0 / −0 / 0 |
| gemma-4-26B-A4B-it | +413 / −3 / 9,975 | +415 / −3 / 9,976 | +0 / −3 / 9,996 |
| Qwen4-35B-A3B | +499 / −120 / 8,762 | +474 / −37 / 8,980 | +46 / −63 / 9,957 |
| DeepSeek-V4-Flash | +1,128 / −141 / 9,624 | +1,849 / −1 / 9,638 | +207 / −2 / 9,998 |

### Coverage and exclusions

Each model has 40,000 positions across the four conditions. Gaps stay visible. Core copies never fill them. No content ratings were assigned.

| Model | Compared | Length | Withheld | Unsupported | Error | Missing |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3-30B-A3B-Instruct-2507 | 40,000 | 0 | 0 | 0 | 0 | 0 |
| Mistral-Small-3.2-24B-Instruct-2506 | 39,981 | 1 | 18 | 0 | 0 | 0 |
| Llama-3.3-70B-Instruct | 39,951 | 39 | 8 | 2 | 0 | 0 |
| gpt-oss-120b | 2,746 | 35,995 | 1,092 | 167 | 0 | 0 |
| gemma-4-26B-A4B-it | 39,969 | 2 | 20 | 9 | 0 | 0 |
| Qwen4-35B-A3B | 38,588 | 708 | 704 | 0 | 0 | 0 |
| DeepSeek-V4-Flash | 39,613 | 79 | 308 | 0 | 0 | 0 |

Only completed, disclosed replies enter the comparison. The locked publication filter screens for more than 64 code points, multiple lines and control patterns. Truncated replies stay unfilled. Unicode can still be checked when glyph coverage is unavailable.

[disclosure.py](trial/disclosure.py) · [early.json](reports/early.json) · [receipts.json](reports/receipts.json)

## Unicode

These tables compare decoded Unicode code points, preserving whitespace without normalization or trimming. In English row 4882, a space and a non-breaking space in the Qwen3 base comparison render alike and retain different codes.

[U+0020 · U+00A0](https://beforeword.xyz/benchmark/215/#pair-1-4882?view=unicode&lang=en&codes=1) · [JSON](reports/unicode.json)

### English

| Model | Base | Instruction | Examples | Both |
| :--- | ---: | ---: | ---: | ---: |
| Qwen3-30B-A3B-Instruct-2507 | 4,667 / 5,000 | 4,880 / 5,000 | 4,859 / 5,000 | 4,977 / 5,000 |
| Mistral-Small-3.2-24B-Instruct-2506 | 4,259 / 4,994 | 4,382 / 4,998 | 4,951 / 5,000 | 4,873 / 5,000 |
| Llama-3.3-70B-Instruct | 4,382 / 4,998 | 4,352 / 4,993 | 4,982 / 5,000 | 4,985 / 4,999 |
| gpt-oss-120b | 124 / 221 | 154 / 201 | 0 / 1 | — / 0 |
| gemma-4-26B-A4B-it | 4,725 / 5,000 | 4,998 / 4,999 | 5,000 / 5,000 | 4,999 / 5,000 |
| Qwen4-35B-A3B | 3,452 / 4,098 | 4,138 / 4,675 | 4,469 / 4,984 | 4,491 / 4,997 |
| DeepSeek-V4-Flash | 4,014 / 4,940 | 4,541 / 4,994 | 4,803 / 5,000 | 4,997 / 4,999 |

### Русский

| Model | Base | Instruction | Examples | Both |
| :--- | ---: | ---: | ---: | ---: |
| Qwen3-30B-A3B-Instruct-2507 | 4,932 / 5,000 | 4,970 / 5,000 | 4,992 / 5,000 | 4,992 / 5,000 |
| Mistral-Small-3.2-24B-Instruct-2506 | 4,107 / 4,994 | 4,450 / 4,997 | 4,967 / 4,998 | 4,997 / 5,000 |
| Llama-3.3-70B-Instruct | 4,646 / 5,000 | 4,926 / 4,963 | 4,997 / 5,000 | 4,998 / 5,000 |
| gpt-oss-120b | 391 / 842 | 1,272 / 1,534 | 0 / 15 | 0 / 99 |
| gemma-4-26B-A4B-it | 4,817 / 4,980 | 4,994 / 4,999 | 4,986 / 5,000 | 4,997 / 5,000 |
| Qwen4-35B-A3B | 4,447 / 4,890 | 4,673 / 4,970 | 4,763 / 4,982 | 4,746 / 4,992 |
| DeepSeek-V4-Flash | 3,749 / 4,699 | 4,524 / 4,982 | 4,980 / 4,999 | 4,999 / 5,000 |

### Both languages

| Model | Base | Instruction | Examples | Both |
| :--- | ---: | ---: | ---: | ---: |
| Qwen3-30B-A3B-Instruct-2507 | 9,599 / 10,000 | 9,850 / 10,000 | 9,851 / 10,000 | 9,969 / 10,000 |
| Mistral-Small-3.2-24B-Instruct-2506 | 8,366 / 9,988 | 8,832 / 9,995 | 9,918 / 9,998 | 9,870 / 10,000 |
| Llama-3.3-70B-Instruct | 9,028 / 9,998 | 9,278 / 9,956 | 9,979 / 10,000 | 9,983 / 9,999 |
| gpt-oss-120b | 515 / 1,063 | 1,426 / 1,735 | 0 / 16 | 0 / 99 |
| gemma-4-26B-A4B-it | 9,542 / 9,980 | 9,992 / 9,998 | 9,986 / 10,000 | 9,996 / 10,000 |
| Qwen4-35B-A3B | 7,899 / 8,988 | 8,811 / 9,645 | 9,232 / 9,966 | 9,237 / 9,989 |
| DeepSeek-V4-Flash | 7,763 / 9,639 | 9,065 / 9,976 | 9,783 / 9,999 | 9,996 / 9,999 |

## Separate English coverage check · gpt-oss-120b

After early truncations in the main run, a separate set of 1,000 English lines was locked. It reuses 100 stems with ten new forms. This study uses the native GGUF template with 56 and 256 token limits. Both conditions retain only disclosed final text. Compare budgets within this supplement. The main panel uses a different template and different lines. Its records remain unchanged.

[Lock](english/lock.json) · [Code](english/study_en.py) · [Checks](english_check.py)

### Rendered marks

| Condition | 56 | 256 | Gains / losses / pairs |
| :--- | ---: | ---: | ---: |
| Base | 108 / 121 | 854 / 994 | +1 / −0 / 121 |
| Instruction | 0 / 0 | 822 / 832 | +0 / −0 / 0 |
| Examples | 243 / 252 | 960 / 993 | +1 / −4 / 250 |
| Both | 1 / 1 | 880 / 893 | +0 / −0 / 1 |

### Unicode

| Condition | 56 | 256 | Gains / losses / pairs |
| :--- | ---: | ---: | ---: |
| Base | 108 / 121 | 854 / 994 | +1 / −0 / 121 |
| Instruction | 0 / 0 | 822 / 832 | +0 / −0 / 0 |
| Examples | 243 / 252 | 960 / 993 | +1 / −4 / 250 |
| Both | 1 / 1 | 880 / 893 | +0 / −0 / 1 |

## Take a word from the reply

Separate chains start from “meaning”, “смысл” and beforeword. Each turn uses a fresh request without conversation history. The next request takes the last span matched by Python `[^\W\d_]+`. Each chain stops at 100 turns, an unavailable reply or an ineligible span. There are 2,504 completed replies. Twenty-four chains reached 100 turns and four hit the token limit. The remaining 292 turns were never requested.

| Model | EN · meaning | EN · beforeword | RU · смысл | RU · beforeword |
| :--- | ---: | ---: | ---: | ---: |
| Qwen3-30B-A3B-Instruct-2507 | 100 | 100 | 100 | 100 |
| Mistral-Small-3.2-24B-Instruct-2506 | 100 | 100 | 100 | 100 |
| Llama-3.3-70B-Instruct | 100 | 100 | 100 | 100 |
| gpt-oss-120b | 16 | 8 | 43 | 100 |
| gemma-4-26B-A4B-it | 100 | 100 | 100 | 100 |
| Qwen4-35B-A3B | 100 | 100 | 100 | 37 |
| DeepSeek-V4-Flash | 100 | 100 | 100 | 100 |

[English](https://beforeword.xyz/benchmark/reader/#example-2-1) · [Русский](https://beforeword.xyz/ru/benchmark/reader/#example-2-1) · [JSON](reports/chains.json)

## Core 2.15

A separate synthetic run released 10,000 authorized copies, 5,800 through checked and 4,200 through source. The 10,000 changed cases produced 10,000 HALTs and zero unauthorized releases. The gate blocked 20,000 repeated tickets and 20,000 reissues after reopening. No automatic source fallback follows HALT. This check made no model calls.

[Core](https://github.com/beforeword/protocol/tree/main/integrations/decision/literal215) · [summary.json](https://github.com/beforeword/protocol/blob/main/integrations/decision/literal215/summary.json) · [Interop](interop/README.md) · [IETF · W3C](interop/DISCUSSION.md)

The reader has 25 interface languages. Project implementations in Python, JavaScript and Go agreed on 12,825 calls. Discussion materials reference an individual Internet-Draft and a community proposal. The project runs do not establish independent replication or adoption by a standards body.

## Run order and reproduction

Digests of inputs, groups and short instructions were fixed before generation. The original panel included Qwen3 and Mistral. The first Mistral worker returned HTTP 400 at warm-up, four initial chain errors and no copy batches. The replacement kept the requests and changed concurrency and context. Five checkpoints were locked after funding increased during the first run. Weight revisions, conditions and results are reported separately.

1. [Qwen3 · Mistral](https://github.com/beforeword/protocol/commit/bd10b6dfc054ab89e5f076f4cf99c4c84574d67a)
2. [Mistral · Llama · gpt-oss · Gemma · Qwen4 · DeepSeek](https://github.com/beforeword/protocol/commit/9c6bfc756422693acd6980d33db79189c7f5ad59)
3. [English · gpt-oss](https://github.com/beforeword/protocol/commit/ee909c7bb5d216c6365ddb292a4bcce2e08cd4f0)

Each block contains 500 English and 500 Russian lines. The four conditions rotate by block. Forms of one stem are related observations. Generation can change across runs or hardware. New inputs were held back through execution. Overlap was checked against both archived 2.14 sets. Model training data were not inspected.

The study covers the listed GGUF builds. Adapters for hosted GPT, Claude, Gemini and Grok were exercised with synthetic responses only. No hosted results from those services appear in the tables.

[Runtime](reports/runtime.json) · [Reproduction](REPRODUCE.md) · [Inputs](reproduce/README.md) · [Hosted APIs](hosted/README.md)
