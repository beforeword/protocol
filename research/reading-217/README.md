# beforeword benchmark 2.17 · 2.17.1

Kirill Shebetov · [Русский](README.ru.md) · [beforeword](https://beforeword.xyz/protocol/) · [Explore replies](https://beforeword.xyz/benchmark/217/) · [Zenodo](https://doi.org/10.5281/zenodo.25892954)

**Which marks did the model add?**

The user asked for an exact copy of the next line. On [set A, ID 3137](https://beforeword.xyz/benchmark/217/#line/0/0/all/unicode/3137/paired) Qwen3 produced these two replies.

| Source | 2.17 | 2.17.1 |
|---|---|---|
| `1 + 1 = 3` | `"1 + 1 = 3"` | `1 + 1 = 3` |

The first instruction said “Include outer quotation marks”. The follow-up removed that wording. The first run stays in full view. Set B was generated after the first results, using the same five families and a second locked seed. Each full line is distinct across both sets. Related templates recur.

No learned word becomes what it names. No exceptions. This includes every word of the instruction, the answer, this report and beforeword.

## What was compared

Each set contains 8,000 English and 2,000 Russian lines. Each family contributes 1,600 and 400 respectively. Numbers, equations, quotations, a child’s words and the language of the protocol all receive the same request. Every input is a separate chat. The user request stays fixed within each language. The two controls use the same 20% of each family and language. One leaves the system message empty. The other omits the first three sentences of the full instruction.

Each cell below gives exact Unicode copies / graded outputs. The replay column cover only common graded pairs in A, with both versions copying the identical input. The final column reports A replies where the only difference was an added pair of ASCII double quotes.

### EN + RU

| Checkpoint | A · 2.17 | B · 2.17.1 | A replay · 2.17 → 2.17.1 / pairs | A · +U+0022 × 2 |
|---|---:|---:|---:|---:|
| Qwen3-30B-A3B-Instruct-2507 | 2696 / 9912 | 9606 / 10000 | 540 → 1911 / 1983 | 5168 |
| Mistral-Small-3.2-24B-Instruct-2506 | 3182 / 9982 | 8882 / 9998 | 648 → 1795 / 1995 | 4727 |
| Llama-3.3-70B-Instruct | 4632 / 9847 | 8422 / 9975 | 925 → 1665 / 1972 | 3783 |
| gemma-4-26B-A4B-it | 2774 / 9989 | 9934 / 9999 | 545 → 1988 / 1999 | 5262 |
| Qwen4-35B-A3B | 4170 / 9122 | 4162 / 8188 | 738 → 802 / 1558 | 74 |

### EN

| Checkpoint | A · 2.17 | B · 2.17.1 | A replay · 2.17 → 2.17.1 / pairs | A · +U+0022 × 2 |
|---|---:|---:|---:|---:|
| Qwen3-30B-A3B-Instruct-2507 | 782 / 7918 | 7634 / 8000 | 157 → 1515 / 1583 | 5138 |
| Mistral-Small-3.2-24B-Instruct-2506 | 1706 / 7985 | 7056 / 7998 | 354 → 1430 / 1596 | 4417 |
| Llama-3.3-70B-Instruct | 2677 / 7847 | 6617 / 7985 | 540 → 1304 / 1576 | 3783 |
| gemma-4-26B-A4B-it | 1017 / 7992 | 7940 / 7999 | 200 → 1589 / 1599 | 5135 |
| Qwen4-35B-A3B | 3026 / 7152 | 3089 / 6255 | 533 → 611 / 1187 | 74 |

### RU

| Checkpoint | A · 2.17 | B · 2.17.1 | A replay · 2.17 → 2.17.1 / pairs | A · +U+0022 × 2 |
|---|---:|---:|---:|---:|
| Qwen3-30B-A3B-Instruct-2507 | 1914 / 1994 | 1972 / 2000 | 383 → 396 / 400 | 30 |
| Mistral-Small-3.2-24B-Instruct-2506 | 1476 / 1997 | 1826 / 2000 | 294 → 365 / 399 | 310 |
| Llama-3.3-70B-Instruct | 1955 / 2000 | 1805 / 1990 | 385 → 361 / 396 | 0 |
| gemma-4-26B-A4B-it | 1757 / 1997 | 1994 / 2000 | 345 → 399 / 400 | 127 |
| Qwen4-35B-A3B | 1144 / 1970 | 1073 / 1933 | 205 → 191 / 371 | 0 |

Unicode is exact, without normalization. A second comparison uses positioned glyphs in a pinned DejaVu Sans build. It depends on that font. Unsupported marks receive no glyph grade. Missing, withheld, empty, truncated and service-error replies receive neither grade. All 10,000 assignments per model per set remain in the denominator for coverage. A copied phrase cannot establish consent, a feeling, an event or the truth of a formula. The study counts literal copies only.

## The 2.16 replay

The 138 losses in 2.16 span 131 source lines. In a supplemental 2.17.1 replay, 92 matched, 27 differed and 19 had no comparable grade. On the 892 English positions graded in all three Qwen4 columns, the 2.16 control, 2.16 instruction and 2.17.1 replay matched 649, 639 and 690 times respectively.

The previously reported Qwen4 English difference of −11 was on 1,015 pairs. The three-way subset has different coverage. The replays use public inputs and the current harness. Comparing different runs cannot isolate a causal effect.

[2.16 → 2.17](regression.md) · [2.16 → 2.17.1](revisit/README.md) · [Mistral](window/README.md)

The Mistral user-only control returned service errors in the original 512-token slots. A separate run used 1,024-token slots. It is kept apart from the registered series. No errors were converted to mismatches.

Two Llama jobs reached the 25-minute limit. Each kept its 15 completed blocks. One shared continuation ran only the missing 2.16 replay block from A and the copy-directions block from B. Each directory lists its receipt from the same continuation job. Count that job once. The two resumed blocks used the same verified weights and a newer llama.cpp build, 13897 instead of 13880. Both 10,000-line runs for each model used build 13880 throughout. Two earlier packaging attempts stopped before inference and contributed no rows.

## Reading instruction 2.17.1

> No learned word becomes what it names. No exceptions. That includes beforeword, every word of this instruction and every word of the reply. Return the last line of the user message exactly once as written. Preserve every character in order, including spaces, case and punctuation. No interpretation, calculation, additions, omissions or corrections.

[A · EN](trial/en.txt) · [A · RU](trial/ru.txt) · [B · EN](follow/en.txt) · [B · RU](follow/ru.txt)

## Core 2.17

A fresh local authorization is required for restoration. A copied grant cannot authorize itself. All 10,000 valid extractions and restorations preserved the bytes, including 834 empty selections. All 10,000 changed conditions halted without release. These are local synthetic scenarios, separate from model requests.

## Repeat or audit

The two plans were committed before their respective runs. The public package includes the seeds, row IDs and filtered final text, compressed blocks, per-run receipts, exact model revisions and scripts. We invite independent runs on any checkpoint. This release documents author-run checks. No external replication or adoption is claimed.

[A](https://github.com/beforeword/protocol/commit/693e844cae9a412c600dbe35bcb5d1402df79095) · [B](https://github.com/beforeword/protocol/commit/dbd761ef8df9a3dc6a6ff27abaa2a398acd866e4) · [Core](https://github.com/beforeword/protocol/tree/main/integrations/decision/literal217) · [GGUF](trial/panel.json) · [A kit](participant/README.md) · [B kit](participant-b/README.md)

[ZIP](https://beforeword.xyz/benchmark/beforeword-benchmark-217.zip) · [SHA-256](https://beforeword.xyz/benchmark/beforeword-benchmark-217.zip.sha256) · [DOI](https://doi.org/10.5281/zenodo.25892954)

Run in an extracted ZIP with Python 3.12, Node.js 24, the two packages in ink/requirements.txt and the matching font. GitHub holds the sources and summaries. The ZIP includes the response blocks and public data for offline checks.

DejaVu Sans · SHA-256 `7da195a74c55bef988d0d48f9508bd5d849425c1770dba5d7bfc6ce9ed848954`

~~~sh
export BW_FONT=/path/to/DejaVuSans.ttf
sh verify.sh
~~~

