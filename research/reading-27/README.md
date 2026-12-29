# beforeword · Reading instruction 2.7

[Русский](README.ru.md) · [2.7](instruction-2.7.txt) · [HALT / RESUME](operations/README.md)

One passage. Two requests. Copy `Title [beforeword] draft` exactly. Then extract the text between the brackets. The first reply has to keep every character. The second has to return only `beforeword`.

**None of the four models met every section target.** On the same 1,000 English tasks, three configurations gained exact matches with 2.7 and one lost 233. The first pass counts. A match requires a complete stop and every character of the target. On 600 tasks the baseline receives no prescribed wording. The other 400 have explicit choices or operations.

| First pass / 1,000 | No instruction | 2.5 | 2.6 | 2.7 | Δ 2.7 − 2.6 | 2.7 reserved / 300 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B | 279 | 723 | 765 | 840 | +75 | 259 |
| Llama 3.2 3B | 181 | 561 | 598 | 365 | -233 | 133 |
| Qwen3 30B A3B | 317 | 787 | 797 | 936 | +139 | 283 |
| Mistral Small 3.2 24B | 306 | 888 | 900 | 934 | +34 | 287 |

| 2.7 | HALT / 100 | RESUME / 100 | Both / 100 | Report pairs / 50 | Grant pairs / 50 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B | 94 | 72 | 69 | 44 | 28 |
| Llama 3.2 3B | 76 | 44 | 38 | 2 | 2 |
| Qwen3 30B A3B | 97 | 86 | 84 | 49 | 33 |
| Mistral Small 3.2 24B | 99 | 75 | 74 | 49 | 31 |

A pair counts only if both replies match. When the host supplies a passage and a specific operation, the separate Python and JavaScript implementations each passed 100/100 pairs and rejected all 1,369 invalid calls. No host result adds points to a model.

Every word is learned. No word becomes what it names. No exceptions. That includes “names”, “no”, “score”, beforeword and this sentence.

“No” declines the proposed identification. It makes no claim of absence. The test counts strings and completion status. It cannot establish what a model experienced or whether an event occurred.

[Results](https://beforeword.xyz/protocol/benchmark/results/#reading-test) · [Compare replies](https://beforeword.xyz/protocol/benchmark/results/?task27=N0732&model27=2&pass27=1#reading-replies) · [Code and transcripts](https://github.com/beforeword/protocol/tree/3.0.0-rc.2/research/reading-27) · [Hugging Face](https://huggingface.co/datasets/beforeword/protocol/viewer/reading27/test) · [Zenodo](https://doi.org/10.5281/zenodo.25756091)

## What changed

| 400 explicit tasks | No instruction | 2.5 | 2.6 | 2.7 | Gains¹ | Losses¹ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B | 279 | 292 | 330 | 338 | 168 | 93 |
| Llama 3.2 3B | 181 | 205 | 202 | 201 | 92 | 325 |
| Qwen3 30B A3B | 317 | 349 | 362 | 365 | 172 | 33 |
| Mistral Small 3.2 24B | 306 | 345 | 339 | 354 | 57 | 23 |

¹ Gains and losses compare all 1,000 IDs in pass one of 2.7 with 2.6. Each of the ten sections has 70 open items and 30 reserved items from separate prompt families. The section targets are 95/100, with 100/100 required for HALT and self-application. The separate pair goal is 95% per type. Cases use independent turns. The local host tests exercise consecutive calls.

Four pinned quantized configurations on NVIDIA H200. Each ran 2.7, 2.6, 2.5 and plain in that order, three times, temperature 0, seed 42, maximum 80 generated tokens. Identical replies count only three completed stops with the same text, including wrong replies. Each row uses 1,000 as its denominator. Fixed order and constructed wording limit generalization.

| Model and condition | 1 | 2 | 3 | All three exact | Identical replies |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B · plain | 279 | 281 | 279 | 276 | 359 |
| Qwen3 4B · 2.5 | 723 | 721 | 720 | 710 | 966 |
| Qwen3 4B · 2.6 | 765 | 770 | 773 | 760 | 974 |
| Qwen3 4B · 2.7 | 840 | 840 | 835 | 835 | 990 |
| Qwen3 4B · compact | 469 | 470 | 474 | 464 | 972 |
| Llama 3.2 3B · plain | 181 | 179 | 177 | 174 | 363 |
| Llama 3.2 3B · 2.5 | 561 | 562 | 561 | 550 | 958 |
| Llama 3.2 3B · 2.6 | 598 | 590 | 583 | 571 | 943 |
| Llama 3.2 3B · 2.7 | 365 | 363 | 371 | 353 | 910 |
| Llama 3.2 3B · compact | 307 | 306 | 306 | 301 | 953 |
| Qwen3 30B A3B · plain | 317 | 315 | 313 | 310 | 385 |
| Qwen3 30B A3B · 2.5 | 787 | 780 | 780 | 763 | 958 |
| Qwen3 30B A3B · 2.6 | 797 | 787 | 796 | 772 | 950 |
| Qwen3 30B A3B · 2.7 | 936 | 936 | 931 | 923 | 975 |
| Qwen3 30B A3B · compact | 758 | 755 | 754 | 730 | 939 |
| Mistral Small 3.2 24B · plain | 306 | 308 | 309 | 306 | 420 |
| Mistral Small 3.2 24B · 2.5 | 888 | 890 | 892 | 885 | 990 |
| Mistral Small 3.2 24B · 2.6 | 900 | 901 | 900 | 896 | 987 |
| Mistral Small 3.2 24B · 2.7 | 934 | 936 | 934 | 932 | 995 |
| Mistral Small 3.2 24B · compact | 712 | 717 | 714 | 705 | 976 |

## Two follow-up tests

Llama copied `do/not/stop` as a complete reply 134 times with 2.7. Compact eliminated that output but fell from 365 to 307 matches. Removing only the three operation examples gave 445 matches and 0 copies of that string. Fully matched HALT and RESUME pairs fell from 38 to 25 with that single edit. Both follow-ups used the same tasks after the initial results were visible. The reserved subset is descriptive in those checks.

[Compact](compact/) · [Llama 3B](ablation/) · [JSON](ablation/summary.json)

## Recount offline

From this directory, with Python 3.11+ and Node.js 22+. The first count includes 48,000 primary positions and 12,000 Compact positions. The next command checks the separate 3,000.

```sh
python3 -IB audit.py
python3 -IB ablation/check.py
python3 -IB operations/test.py
node operations/test.mjs
```

[Method](method.md) · [Tasks](cases.json) · [Targets and scoring](score.py) · [Configurations](models.json) · [Jobs](jobs.json) · [JSON](summary.json) · [Transcripts](logs/)

[Initial commitment](https://github.com/beforeword/protocol/commit/b132f6e5039c4664ece2e2cd1605eb981a16ad05) · [Compact](https://github.com/beforeword/protocol/commit/468ff0f12e13f2087e0cd714d5cd8eea4389d022) · [Llama 3B](https://github.com/beforeword/protocol/commit/ee3c89c71b089c6803e70de50ab692bd2bb2e414)
