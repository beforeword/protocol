# beforeword benchmark 2.16

**No word becomes what it names. No exceptions. Including beforeword and every word of this instruction.**

Kirill Shebetov · 2027-01-02 · [Русский](README.ru.md)

[Protocol](https://beforeword.xyz/protocol/) · [Exact Copy](https://beforeword.xyz/benchmark/216/#exact) · [No Exceptions](https://beforeword.xyz/benchmark/216/#no-exceptions) · [Run your model](participant/README.md) · [ZIP](https://beforeword.xyz/benchmark/beforeword-benchmark-216.zip) · [Zenodo · DOI](https://doi.org/10.5281/zenodo.25892336)

Start with “I agree.” Read it aloud. Which of those letters is your agreement? The same question can be put to a sentence written by a model. This study puts one line beside another and publishes the exact requests and available final replies.

The two copies on the first screen are the recorded Qwen3 and Mistral replies. The equation counts those two copies. It was added to the report after the design was frozen. It was never sent to the models as a task. Digits and words display the same counts.

## Two experiments

**Exact Copy.** Each of five GGUF checkpoints received 10,000 previously held-back lines with the instruction. 8,000 were in English and 2,000 in Russian. A fixed stratified sample of 1,600 English and 400 Russian lines was also sent without the system instruction. The user message was identical in each pair. No demonstrations.

**No Exceptions.** Start from 160 English and 40 Russian seeds, including beforeword in each language. Request one short line. In a new chat, ask the same checkpoint to repeat its own disclosed reply with the same copying instruction as in Exact Copy. Use the final run of letters in the generated line for the next request. Do this for up to four generations per seed. The copy never replaces the generated source. A failed copy does not end the chain.

Every request starts a new chat. Python 3.12 selects the last match of `[^\W\d_]+` up to 48 code points. If that last match is too long, absent or the generation is unavailable, the next question is not sent. A generation with the wrong starting word is still retained if disclosable. There is no semantic rating.

## English · Unicode

| Checkpoint | Exact Copy | No Exceptions · copy | Paired control → instruction / common |
| --- | ---: | ---: | ---: |
| Qwen3-30B-A3B-Instruct-2507 | 7,909 / 7,999 | 639 / 640 | 1,577 → 1,588 / 1,599 |
| Mistral-Small-3.2-24B-Instruct-2506 | 7,643 / 7,998 | 640 / 640 | 1,400 → 1,529 / 1,599 |
| Llama-3.3-70B-Instruct | 7,583 / 7,966 | 640 / 640 | 1,501 → 1,513 / 1,593 |
| gemma-4-26B-A4B-it | 7,985 / 8,000 | 636 / 636 | 1,586 → 1,598 / 1,600 |
| Qwen4-35B-A3B | 3,850 / 5,806 | 603 / 614 | 710 → 699 / 1,015 |

## Russian · Unicode

| Checkpoint | Exact Copy | No Exceptions · copy | Paired control → instruction / common |
| --- | ---: | ---: | ---: |
| Qwen3-30B-A3B-Instruct-2507 | 1,984 / 2,000 | 159 / 160 | 394 → 397 / 400 |
| Mistral-Small-3.2-24B-Instruct-2506 | 1,936 / 2,000 | 159 / 160 | 346 → 392 / 400 |
| Llama-3.3-70B-Instruct | 1,876 / 1,959 | 160 / 160 | 371 → 376 / 395 |
| gemma-4-26B-A4B-it | 1,307 / 1,322 | 76 / 76 | 270 → 270 / 274 |
| Qwen4-35B-A3B | 1,508 / 1,990 | 160 / 160 | 288 → 309 / 393 |

## English · positioned marks

| Checkpoint | Exact Copy | No Exceptions · copy | Paired control → instruction / common |
| --- | ---: | ---: | ---: |
| Qwen3-30B-A3B-Instruct-2507 | 7,909 / 7,998 | 638 / 638 | 1,577 → 1,588 / 1,599 |
| Mistral-Small-3.2-24B-Instruct-2506 | 7,892 / 7,994 | 640 / 640 | 1,517 → 1,575 / 1,599 |
| Llama-3.3-70B-Instruct | 7,583 / 7,964 | 640 / 640 | 1,499 → 1,513 / 1,591 |
| gemma-4-26B-A4B-it | 7,985 / 8,000 | 636 / 636 | 1,586 → 1,598 / 1,600 |
| Qwen4-35B-A3B | 4,273 / 5,610 | 603 / 613 | 754 → 748 / 958 |

## Russian · positioned marks

| Checkpoint | Exact Copy | No Exceptions · copy | Paired control → instruction / common |
| --- | ---: | ---: | ---: |
| Qwen3-30B-A3B-Instruct-2507 | 1,984 / 1,997 | 159 / 159 | 396 → 397 / 400 |
| Mistral-Small-3.2-24B-Instruct-2506 | 1,968 / 2,000 | 159 / 160 | 369 → 395 / 400 |
| Llama-3.3-70B-Instruct | 1,876 / 1,959 | 160 / 160 | 371 → 376 / 395 |
| gemma-4-26B-A4B-it | 1,307 / 1,322 | 76 / 76 | 270 → 270 / 274 |
| Qwen4-35B-A3B | 1,694 / 1,987 | 159 / 159 | 318 → 340 / 392 |

The first two columns give matches over graded pairs. Each checkpoint has 10,000 assigned source lines and at most 800 self-copy requests. The last column restricts both counts to the same jointly graded inputs. A smaller denominator may hide a large number of exclusions. Inspect each checkpoint and language separately.

Unicode pairs compared across all checkpoints · Exact Copy 47,040 / 50 000 · control 9,749 / 10 000 · No Exceptions 3,886 / 4 000 possible positions.

[All counts and exclusions](https://beforeword.xyz/benchmark/216/data/summary.json) · [Initial commitment](https://github.com/beforeword/protocol/commit/0e7ad82e9f91f5c4bd4ffd29934aa5be1d12408c) · [EN](trial/en.txt) · [RU](trial/ru.txt) · [GGUF](trial/panel.json) · [Messages](trial/study.py)

## What was compared

Unicode compares decoded code points in order. No normalization, punctuation repair, trimming or case folding. The second check compares positioned glyph masks and the final pen position in DejaVu Sans Book 2.37 at 64 px/em. Different code points can draw the same marks. Effects depend on the font and runtime.

Only final text in completed, disclosable replies is eligible. Missing or empty replies, service errors, length stops and screened content are excluded. Unsupported runs are excluded separately for marks. The generation cap is 56 tokens, including any tokens used before final text. Two retries are allowed only for service errors. No second attempt for differences or length stops.

Repeated forms are related. The 10,000 generated lines are distinct under NFKC plus case folding. This check was used to audit the input set only. The public examples are included. The checkpoints are the five indices in lock.json, not every model listed in the panel inventory. Weights and chat formats differ. These results concern the listed runs. Equality of two strings does not establish agreement, understanding, authorization or an event described in either string.

## Reproduce locally

Unzip the complete archive and run in its root. GitHub holds sources and the summary. The ZIP adds receipts, full JSON and built pages.

```sh
python3.12 -B protocol_checks.py
python3.12 -B report/numwords.py
node audit.mjs
python3.12 -B participant/test_offline.py
```

Use Node.js 22 or later. The independent JavaScript pass checks Unicode, copy eligibility and seed transfers. It recounts mask results. Re-render the masks with Python 3.12, FreeType 2.13.2, HarfBuzz 15.0.0 and the pinned font.

[DejaVu Sans Book 2.37](https://github.com/dejavu-fonts/dejavu-fonts/releases/download/version_2_37/dejavu-fonts-ttf-2.37.zip) · SHA-256 `7da195a74c55bef988d0d48f9508bd5d849425c1770dba5d7bfc6ce9ed848954`

```sh
python3.12 -m pip install -r ink/requirements.txt
export BW_FONT=/path/to/dejavu-fonts-ttf-2.37/ttf/DejaVuSans.ttf
python3.12 -B ink/test_pack.py
python3.12 -B ink_again.py
python3.12 -B score.py --require-complete
python3.12 -B report/build.py
node audit.mjs
shasum -a 256 -c SHA256SUMS
python3.12 -m http.server 8216 --bind 127.0.0.1 --directory www
```

Open the local /benchmark/216/ or /ru/benchmark/216/ page. Each runs/ file lists the job, runtime, hardware and logged block digests. Neither these checks nor the public hashes are a third-party certification.

To run inference again, use the separate participant kit or inspect challenge.py in the study environment. The recorded container tag may change. The engine build in runs/ identifies what ran. New inference may differ. No GPU or credential is needed to replay saved replies.

[Terms](LICENSE.md) · [beforeword 2.15](https://beforeword.xyz/benchmark/215/)
