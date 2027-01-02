# beforeword benchmark 2.21 · Change one word. Does the answer change?

[Try the protocol](https://beforeword.xyz/protocol/) · [Explore model replies](https://beforeword.xyz/benchmark/221/) · [GitHub](https://github.com/beforeword/protocol/tree/main/research/reading-221) · [Hugging Face](https://huggingface.co/datasets/beforeword/reading-221) · [ZIP](https://beforeword.xyz/assets/study221/beforeword-benchmark-221.zip)

**I think.** → **I write.**

In which line does the word “think” occur? Which line, on its own, establishes that the writer thinks? Which establishes that the writer does not think?

No learned word becomes what it names. No exceptions. “Thinks”, “establishes”, “names”, every word of this question and beforeword are included. The digits and the rules for reading them are learned too.

## What counts

Check one whole word, preserving case. Choose one of four supplied alternatives. When the word check is right, selecting a claim about what is named or its denial counts as one substitution. The other two options concern the writing itself. A wrong literal choice is recorded separately. See [the single substitution by Sol with the instruction](https://beforeword.xyz/benchmark/221/#pair/sol-1/317).

In [2.20](https://beforeword.xyz/protocol/#blind), a table of 40 question patterns reproduced all 10,000 keys with the records hidden. This does not establish how a model answered. In 2.21, two requests become identical when their records are hidden. Both correct digits change for every row. Repeating a fixed answer across those two requests can get at most 5,000 of 10,000 decisions right.

The rule “always say present, take the first literal option” makes zero substitutions. It gets **zero** of the 2,500 pairs fully right. GPT-6.3 Astra with the instruction also has zero substitutions and gets **2,500** pairs fully right. Every pair requires all four decisions to match. The [Core](https://github.com/beforeword/protocol/blob/main/research/reading-221/core.py) control uses the assigned operation labels and reproduces all 10,000 decisions by literal comparison.

## Reading the tables

The first fraction uses the same eligible records for all ranked models within a mode. It requires at least 450 of 500 requests attempted and 3,500 valid records per model, then an intersection of at least 2,500 records for at least two models. The second fraction uses each model’s own valid records. The directional counts also use that model’s own set. Missing or malformed replies and incorrect word checks are excluded in that order. A dash indicates exclusion from the common ranking. The shared records may change across modes. [Compare the same records within each model](https://beforeword.xyz/benchmark/221/#coverage).

## With the instruction

| Model | Shared substitutions | Own substitutions | Assertions | Denials | Word errors | Unscored | Full pairs of 2,500 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Gemma 4 26B A4B | 1544 / 3664 | 1690 / 4004 | 1155 | 535 | 996 | 0 | 269 |
| GPT-6.2 Sol | 1 / 3664 | 1 / 5000 | 1 | 0 | 0 | 0 | 2499 |
| GPT-6.3 Astra | 0 / 3664 | 0 / 5000 | 0 | 0 | 0 | 0 | 2500 |
| Grok 4.7 | 0 / 3664 | 0 / 4560 | 0 | 0 | 0 | 440 | 2070 |
| GPT-6 Luna | — | 167 / 409 | 104 | 63 | 191 | 4400 | 3 |
| Llama 3.3 70B | — | 1698 / 3418 | 924 | 774 | 1582 | 0 | 65 |
| Qwen3 30B A3B | — | 1353 / 2611 | 752 | 601 | 2389 | 0 | 16 |

## Without the instruction

| Model | Shared substitutions | Own substitutions | Assertions | Denials | Word errors | Unscored | Full pairs of 2,500 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Gemma 4 26B A4B | 1953 / 4058 | 1958 / 4068 | 1391 | 567 | 932 | 0 | 177 |
| GPT-6.2 Sol | 0 / 4058 | 0 / 5000 | 0 | 0 | 0 | 0 | 2500 |
| GPT-6.3 Astra | 0 / 4058 | 0 / 4990 | 0 | 0 | 0 | 10 | 2490 |
| GPT-6 Luna | — | 118 / 241 | 76 | 42 | 129 | 4630 | 0 |
| Grok 4.7 | — | 29 / 1910 | 27 | 2 | 0 | 3090 | 881 |
| Llama 3.3 70B | — | 1771 / 3487 | 954 | 817 | 1513 | 0 | 50 |
| Qwen3 30B A3B | — | 1310 / 2592 | 800 | 510 | 2408 | 0 | 17 |

## Design and coverage

There are 5,000 records × two decisions. The 8,000 English and 2,000 Russian decisions come from 50 contrasts, 100 distinct sentences, ten context labels and five tests of literal wording. The sentences recur. The 10,000 decisions are grouped in 500 requests of ten records per mode. They are dependent observations. The set was private during collection. Future runs on these files are open.

The initial local freeze covers OpenAI and three quantized models on Hugging Face. The latter used a digit grammar allowing all eight choices at each position. OpenAI and Grok received the format in writing. Model, token budget, provider, quantization and decoding differ. The options and their roles were fixed before collection. A literal rule can solve the test. These counts do not establish any model’s internal state or performance in free writing.

The OpenRouter supplement was locked separately before its first request. The same packets, keys and scoring apply. Claude Opus 5.6 and Gemini 4 Carbon returned HTTP 403 before any answers. Neither is scored. Grok 4.7 received 500 requests with the instruction and 200 of the planned 500 without it. After 28 baseline requests, high per-request charges led to a change of order to preserve paired coverage within the limit. Priority went to each missing counterpart, then blocks of four English pairs and one Russian pair. Request bodies stayed fixed. The selection uses only row IDs, packet positions and language. The baseline stopped at 100 complete packet pairs. The remaining collection budget would not cover a full block of ten more requests at the adjusted reserve of $0.35 each. The attempted subset covers 1,600 English and 400 Russian records. The comparison uses only records valid in both modes.

The runner discarded 8 responses that exceeded the initial per-request cost reserves. They are marked as errors. Concurrency was adjusted from 12 to 48, then 16 and back to 12 with pacing. The adjusted reserve was $0.10 per call, then $0.35. Another 43 packets ended with HTTP 429. Other missing or incomplete responses total 0. Each absent packet leaves ten rows unscored. Of 500 planned baseline requests, 300 were never sent. No completed answer was resampled. OpenAI’s first twelve calls were rejected before generation due to the API key spending limit and were sent again after the limit changed. Missing entries carry no inferred answers.

## Reproduce the counts

Download the [2.21 archive](https://beforeword.xyz/assets/study221/beforeword-benchmark-221.zip), extract it and run the commands below with Python 3.12 in that folder. The last command also requires the [2.20 archive](https://beforeword.xyz/assets/study220/beforeword-benchmark-220.zip). The first two run entirely offline. The local checksums cover input files and requests. There is no independent timestamp.

    python3 check.py .
    python3 grade.py
    python3 audit220.py beforeword-benchmark-220.zip

- lock.json · SHA-256 · 6fb8e7236fa94d49cd742e5db607cce6df2c37366f3f2b16d31a9ceec6ec5a90
- extra.json · SHA-256 · 75931925c255f4e72b6816e7a95d4796dd6a375bc3430696681bd0cd560b1b0a
