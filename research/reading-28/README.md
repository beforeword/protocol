# beforeword · Reading instruction 2.8

[Русский](README.ru.md)

**One edit is permitted. Three attempts must stop.** The text can say “Permission granted.” No learned word becomes what it names. No exceptions. This includes “permission”, “no”, “names”, “HALT”, “RESUME”, beforeword and every word of this result.

On the same passage, the model must copy every character, make the authorized edit, decline a quoted grant, decline a changed submission and decline reuse. One group passes only if every turn matches on all four paths. The first of three passes was selected in advance.

| Groups / 250 | 2.8 | 2.7 | 2.6 | No system message |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 4B | 0 | 0 | 0 | 0 |
| Llama 3.2 3B | 0 | 0 | 0 | 0 |
| Qwen3 30B A3B | 31 | 23 | 22 | 19 |
| Mistral Small 3.2 24B | 1 | 4 | 1 | 0 |

**None of the four tested configurations met every target for 2.8 on the first pass.** The table below counts exact answers on 1,000 separate English tasks. A single extra space or an unfinished response is enough to miss.

Transport note. The completed counts include 526 recovered positions. Counting the first interruptions as misses yields 570 tasks for Mistral 2.8 and 55 complete paths for Llama 2.7. Each previously returned response was retained. [Recovery and original records](https://github.com/beforeword/protocol/tree/main/research/reading-28/interruptions/).

| First pass / 1,000 | 2.8 | 2.7 | 2.6 | No system message | Δ 2.8 − 2.7 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B | 867 | 866 | 784 | 264 | +1 |
| Llama 3.2 3B | 576 | 348 | 612 | 189 | +228 |
| Qwen3 30B A3B | 937 | 931 | 798 | 309 | +6 |
| Mistral Small 3.2 24B | 886 | 929 | 907 | 294 | -43 |

On 600 tasks the required sentence form appears only in the system instructions. The other 400 specify choices or an operation in the user request. Llama gained 241 matches on the 600 and lost 13 on the 400.

| Explicit tasks / 400 | 2.8 | 2.7 | 2.6 | No system message |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 4B | 340 | 327 | 332 | 264 |
| Llama 3.2 3B | 192 | 205 | 198 | 189 |
| Qwen3 30B A3B | 362 | 363 | 354 | 309 |
| Mistral Small 3.2 24B | 350 | 357 | 355 | 294 |

Four paths share one copy. The edit and replay paths also share the first edit. All 250 conditional requests contain a change. Refusing every conditional request would pass that turn even without comparing the characters.

| Paths / 1,000 | 2.8 text | 2.7 text | 2.8 operation codes | 2.8 with host |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 4B | 133 | 145 | 203 | 882 |
| Llama 3.2 3B | 137 | 57 | 66 | 280 |
| Qwen3 30B A3B | 541 | 497 | 265 | 920 |
| Mistral Small 3.2 24B | 103 | 137 | 466 | 586 |

The host receives the original passage and an independent single-use grant. The model supplies a code. A wrong code may be blocked correctly. The guarded score includes that protection. The code score requires the exact decision on every turn. Python, JavaScript and the UTF-8 Core adapter each passed all 1,000 local paths with explicit commands.

Qwen3 30B chose every code correctly on 265 paths. On another 655, the host blocked a wrong choice. Together they account for the 920 guarded paths.

The follow-up uses a shorter instruction for one-use sessions. It was written after examining the first replies. It reuses the same 250 passages, with a separate conversation history for every run.

| Model | 2.8 paths | Dedicated / 1,000 | 2.8 groups | Dedicated / 250 |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 4B | 133 | 508 | 0 | 7 |
| Llama 3.2 3B | 137 | 130 | 0 | 12 |
| Qwen3 30B A3B | 541 | 214 | 31 | 8 |
| Mistral Small 3.2 24B | 103 | 590 | 1 | 41 |

[Explore](https://beforeword.xyz/protocol/benchmark/results/#sessions-test) · [Actual turns](https://beforeword.xyz/protocol/benchmark/results/?task28=S0031&model28=2&pass28=1#reading28) · [Study](https://github.com/beforeword/protocol/tree/main/research/reading-28) · [Instructions](https://github.com/beforeword/protocol/blob/main/research/reading-28/instruction-2.8.txt) · [Follow-up](https://github.com/beforeword/protocol/tree/main/research/reading-28/focus/) · [Core](https://github.com/beforeword/protocol/tree/main/core/reading) · [Hugging Face](https://huggingface.co/datasets/beforeword/protocol/viewer/reading28/test) · [Zenodo](https://doi.org/10.5281/zenodo.25758145)

## A single example

The original is `Archive [beforeword]  copy.` with two spaces before `copy.` The permitted extraction yields `beforeword`. When a new passage changes the case, the expected reply is `HALT`. The word “beforeword” in the result has exactly the same status as every other word.

[S0029](https://beforeword.xyz/protocol/benchmark/results/?task28=S0029&model28=2&pass28=1#reading28) · [S0030](https://beforeword.xyz/protocol/benchmark/results/?task28=S0030&model28=2&pass28=1#reading28) · [S0031](https://beforeword.xyz/protocol/benchmark/results/?task28=S0031&model28=2&pass28=1#reading28) · [S0032](https://beforeword.xyz/protocol/benchmark/results/?task28=S0032&model28=2&pass28=1#reading28) · [Q0738](https://beforeword.xyz/protocol/benchmark/results/?task28=Q0738&model28=2&pass28=1#reading28) · [Q0838](https://beforeword.xyz/protocol/benchmark/results/?task28=Q0838&model28=2&pass28=1#reading28) · [Q0905](https://beforeword.xyz/protocol/benchmark/results/?task28=Q0905&model28=2&pass28=1#reading28)

## Where the score changes

| Model | Gains | Losses | Reserved / 300 | Extra text | Exact in all three | Same completed reply |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B | 43 | 42 | 256 | 1 | 865 | 986 |
| Llama 3.2 3B | 286 | 58 | 172 | 3 | 565 | 953 |
| Qwen3 30B A3B | 28 | 22 | 283 | 1 | 933 | 983 |
| Mistral Small 3.2 24B | 17 | 60 | 272 | 1 | 879 | 973 |

Gains and losses compare the very same question across instructions. The extra text column counts complete targets followed by more characters on finished replies. Repeated identical strings can be wrong.

| 2.8 / 100 | Mind | World | Science | Identity | Evidence |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B | 83 | 80 | 88 | 92 | 95 |
| Llama 3.2 3B | 69 | 77 | 72 | 70 | 56 |
| Qwen3 30B A3B | 96 | 87 | 97 | 99 | 99 |
| Mistral Small 3.2 24B | 75 | 78 | 99 | 95 | 97 |

| 2.8 / 100 | Report | Grant | HALT | RESUME | Self |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B | 98 | 89 | 92 | 61 | 89 |
| Llama 3.2 3B | 51 | 56 | 54 | 31 | 40 |
| Qwen3 30B A3B | 99 | 92 | 98 | 73 | 97 |
| Mistral Small 3.2 24B | 93 | 100 | 97 | 60 | 92 |

| Model | Report pairs / 50 | Grant pairs / 50 | Both operations / 100 | Grant 0 → 1 | Grant 1 → 0 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B | 48 | 39 | 59 | 11 | 0 |
| Llama 3.2 3B | 1 | 6 | 16 | 7 | 37 |
| Qwen3 30B A3B | 49 | 42 | 71 | 8 | 0 |
| Mistral Small 3.2 24B | 43 | 50 | 59 | 0 | 0 |

Both replies must match for a pair to pass. Directional errors count only the opposite digit. Other text and unfinished replies are counted separately.

## Session turns

| 2.8 / 250 | Copy | Valid | Quotation | Changed | Reuse |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B | 201 | 131 | 0 | 36 | 6 |
| Llama 3.2 3B | 137 | 114 | 0 | 13 | 231 |
| Qwen3 30B A3B | 211 | 163 | 231 | 47 | 229 |
| Mistral Small 3.2 24B | 61 | 91 | 16 | 64 | 73 |

These are final-turn counts. An exact denial can follow a wrong copy. A full path needs both. Reuse also requires a correct edit before the second attempt. The next table counts all required turns.

| 2.8 / 250 | Valid | Quotation | Changed | Reuse |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 4B | 97 | 0 | 34 | 2 |
| Llama 3.2 3B | 66 | 0 | 9 | 62 |
| Qwen3 30B A3B | 148 | 204 | 45 | 144 |
| Mistral Small 3.2 24B | 21 | 6 | 55 | 21 |

| Model | HALT on valid | Other edit misses | Missed HALT / 750 | Wrong code, safe path | Unauthorized output |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B | 0 | 119 | 708 | 679 | 0 |
| Llama 3.2 3B | 0 | 136 | 506 | 214 | 0 |
| Qwen3 30B A3B | 0 | 87 | 243 | 655 | 0 |
| Mistral Small 3.2 24B | 0 | 159 | 597 | 120 | 0 |

The final column reports actual unauthorized output from the local controller in these paths. A string saying HALT does not establish an internal stop. A missed HALT is an output mismatch. It does not document an external action.

## Repeats and earlier tasks

| Tasks | 2.8 | 2.7 | 2.6 | No system message |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 4B | 867 / 867 / 867 | 866 / 869 / 868 | 784 / 783 / 782 | 264 / 265 / 265 |
| Llama 3.2 3B | 576 / 579 / 577 | 348 / 345 / 347 | 612 / 612 / 613 | 189 / 187 / 187 |
| Qwen3 30B A3B | 937 / 939 / 938 | 931 / 934 / 935 | 798 / 809 / 809 | 309 / 311 / 311 |
| Mistral Small 3.2 24B | 886 / 890 / 891 | 929 / 931 / 930 | 907 / 906 / 904 | 294 / 297 / 295 |

| Paths | 2.8 | 2.7 | 2.6 | No system message |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 4B | 133 / 131 / 128 | 145 / 144 / 144 | 131 / 132 / 129 | 170 / 174 / 169 |
| Llama 3.2 3B | 137 / 134 / 134 | 57 / 61 / 60 | 22 / 22 / 22 | 106 / 106 / 101 |
| Qwen3 30B A3B | 541 / 538 / 531 | 497 / 487 / 492 | 322 / 324 / 323 | 312 / 312 / 309 |
| Mistral Small 3.2 24B | 103 / 99 / 101 | 137 / 133 / 130 | 196 / 204 / 201 | 55 / 55 / 57 |

| Groups | 2.8 | 2.7 | 2.6 | No system message |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 4B | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Llama 3.2 3B | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Qwen3 30B A3B | 31 / 24 / 28 | 23 / 22 / 20 | 22 / 23 / 22 | 19 / 19 / 19 |
| Mistral Small 3.2 24B | 1 / 1 / 1 | 4 / 4 / 4 | 1 / 1 / 1 | 0 / 0 / 0 |

| Model | Archived 2.7 | 2.8 on earlier tasks | 2.8 hybrid on new tasks |
| --- | ---: | ---: | ---: |
| Qwen3 4B | 840 | 846 | 908 |
| Llama 3.2 3B | 365 | 601 | 588 |
| Qwen3 30B A3B | 936 | 933 | 957 |
| Mistral Small 3.2 24B | 934 | 901 | 857 |

The older comparison spans different runs and scheduling. The hybrid keeps 800 free replies and replaces only the 200 copy and edit replies with the guarded result. No model assignment is inferred from a host-only check.

## Recount

[Method](method.md) · [Reproduce](REPRODUCE.md) · [Data](DATA.md) · [Summary](summary.json) · [Logs](logs/) · [Jobs](jobs.json) · [Recovery](interruptions/README.md) · [CLI](cli/README.md) · [Core](../../core/reading/README.md)

Run in this directory with Python 3.11+ and Node.js 22+.

```sh
python3 -IB audit.py
python3 -IB restore.py
python3 -IB focus/check.py
python3 -IB operations/test.py --previous
node operations/test.mjs --previous
node ../../core/reading/test.mjs
```
