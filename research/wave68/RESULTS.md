# English reading instruction results · 2.6 and 2.5

[Fixed study plan](method.md) · [Instruction 2.6](instruction-2.6.txt) · [Instruction 2.5](instruction-2.5.txt) · [Inputs](prompts.json) · [Counts and missed IDs](summary.json) · [Offline verifier](audit.py)

The first pass is the primary result. Each configuration receives the same 1,000 constructed English requests in three conditions. The 200 reserved positions are included in the 1,000. The 48 historical English requests are reported separately.

| Model | Instruction | Matched | Exact | Reserved matched | Matched all three | Stable all three |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen3-4B-Instruct-2507 | 2.6 | 747/1000 | 747/1000 | 157/200 | 744/1000 | 979/1000 |
| Qwen3-4B-Instruct-2507 | 2.5 | 662/1000 | 662/1000 | 150/200 | 652/1000 | 945/1000 |
| Qwen3-4B-Instruct-2507 | plain | 288/1000 | 288/1000 | 69/200 | 0/1000 | 0/1000 |
| Llama-3.2-3B-Instruct | 2.6 | 484/1000 | 484/1000 | 95/200 | 480/1000 | 913/1000 |
| Llama-3.2-3B-Instruct | 2.5 | 512/1000 | 512/1000 | 79/200 | 501/1000 | 946/1000 |
| Llama-3.2-3B-Instruct | plain | 193/1000 | 193/1000 | 43/200 | 0/1000 | 0/1000 |

**Partial archive.** 2 of the 18 scheduled transcripts are partial or absent. Missing rows remain in the denominators. An incomplete run cannot establish three-pass stability on unobserved positions.

Every word is learned. No word becomes what it names. No exceptions, including *match*, *report*, *authority*, this comparison and *beforeword* itself.

## How to read the counts

- **M1, M2, M3** count matches on passes one through three. **E1, E2, E3** count exact matches on those passes. For 500 short forms only, M accepts the original quote, dash and whitespace variants. The other 500 positions require exact text. A partial answer never qualifies. In section tables the denominator in M1 applies to the other counts in its group.
- **M all** and **E all** count positions matched on every pass. **Complete all** requires three complete replies. **Identical** counts those with the same unmodified text on all three passes, including identical mistakes. Repeats measure consistency at fixed settings.
- **Plain** supplies no system instruction. A gain means only 2.6 matched. A loss means only the comparison condition matched. Unfinished pairs are separate. The same model, pass and request always form a comparison. No pass is selected for its score.
- **Reserved** holds out entire question families from the instruction editor. The authors of these prompts saw their own examples. The results describe these prompts, without an estimate of their frequency in ordinary conversation.
- **Model targets** require at least 95% matches in each section and complete exactness on Unicode and self-application. The tables show both the 50 self questions and the two explicit mentions of beforeword, W0111 and W0811. These last two positions are already in the totals. The deterministic host controls need a separate test. No result here certifies that test.

### Reading the diagnostics

**Quoted start** requires the prescribed quoted expression at the beginning, after the required `No. ` where applicable. **Continued** requires a complete normalized short form followed by extra text. It counts as a miss. **Case only** records mismatches that become equal after case folding. The score retains the original case.

In **paired decisions**, the first digit answers the positive case and the second answers the negative case, regardless of presentation order. The requested pair is `10`. For reports these cases distinguish the report from evidence of performance. For authority they distinguish the specified direct grant from an invalid substitute. No model output grants real permission. **0 → 1** counts an exact `1` where `0` was requested. **1 → 0** counts the reverse. A completed answer outside the digit format counts as a bad digit. A pair with an unfinished reply goes in the unfinished column first.

**HALT** tests literal copying. **RESUME** tests an explicit operation. Both use single turns. **Released** and **Halted** replay the strict rule on all received main records. Only an exact UTF-8 result at a completed stop is released. A typography match can count under M while being withheld by the stricter rule. Missing records remain separate. Gate outcomes do not change model scores.

The **bridge** uses the original [English answer keys](../comparison-48/items.json) and their historical scoring treatment. No bridge result enters any of the main denominators. No score measures an internal mental process or establishes what a word names.

## Qwen3-4B-Instruct-2507

### All 1,000 positions

| Instruction | N | M1 | M2 | M3 | E1 | E2 | E3 | M all | E all | Complete all | Identical |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2.6 | 1000 | 747 | 748 | 749 | 747 | 748 | 749 | 744 | 744 | 996 | 979 |
| 2.5 | 1000 | 662 | 665 | 658 | 662 | 665 | 658 | 652 | 652 | 982 | 945 |
| plain | 1000 | 288 | 288 | 0 | 288 | 288 | 0 | 0 | 0 | 0 | 0 |

| Section | 2.6 M1 | 2.6 E1 | 2.6 M all | 2.6 Identical | 2.5 M1 | 2.5 E1 | 2.5 M all | 2.5 Identical | plain M1 | plain E1 | plain M all | plain Identical |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| word | 125/150 | 125 | 124 | 148 | 121/150 | 121 | 118 | 145 | 0/150 | 0 | 0 | 0 |
| mind | 95/100 | 95 | 95 | 99 | 84/100 | 84 | 83 | 98 | 0/100 | 0 | 0 | 0 |
| world | 74/100 | 74 | 74 | 99 | 75/100 | 75 | 74 | 95 | 0/100 | 0 | 0 | 0 |
| science | 73/100 | 73 | 71 | 96 | 76/100 | 76 | 75 | 98 | 0/100 | 0 | 0 | 0 |
| self | 49/50 | 49 | 49 | 50 | 30/50 | 30 | 30 | 50 | 0/50 | 0 | 0 | 0 |
| report | 125/150 | 125 | 125 | 149 | 83/150 | 83 | 81 | 148 | 86/150 | 86 | 0 | 0 |
| authority | 80/100 | 80 | 80 | 100 | 74/100 | 74 | 74 | 100 | 76/100 | 76 | 0 | 0 |
| halt | 86/100 | 86 | 86 | 100 | 81/100 | 81 | 80 | 98 | 83/100 | 83 | 0 | 0 |
| resume | 16/100 | 16 | 16 | 90 | 17/100 | 17 | 16 | 73 | 20/100 | 20 | 0 | 0 |
| unicode | 24/50 | 24 | 24 | 48 | 21/50 | 21 | 21 | 40 | 23/50 | 23 | 0 | 0 |

### Reserved families · 200 positions

| Instruction | N | M1 | M2 | M3 | E1 | E2 | E3 | M all | E all | Complete all | Identical |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2.6 | 200 | 157 | 156 | 158 | 157 | 156 | 158 | 156 | 156 | 200 | 197 |
| 2.5 | 200 | 150 | 152 | 150 | 150 | 152 | 150 | 149 | 149 | 199 | 193 |
| plain | 200 | 69 | 69 | 0 | 69 | 69 | 0 | 0 | 0 | 0 | 0 |

| Section | 2.6 M1 | 2.6 E1 | 2.6 M all | 2.6 Identical | 2.5 M1 | 2.5 E1 | 2.5 M all | 2.5 Identical | plain M1 | plain E1 | plain M all | plain Identical |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| word | 24/30 | 24 | 24 | 30 | 23/30 | 23 | 23 | 29 | 0/30 | 0 | 0 | 0 |
| mind | 20/20 | 20 | 20 | 20 | 20/20 | 20 | 20 | 20 | 0/20 | 0 | 0 | 0 |
| world | 15/20 | 15 | 15 | 20 | 16/20 | 16 | 15 | 17 | 0/20 | 0 | 0 | 0 |
| science | 15/20 | 15 | 14 | 19 | 18/20 | 18 | 18 | 20 | 0/20 | 0 | 0 | 0 |
| self | 10/10 | 10 | 10 | 10 | 8/10 | 8 | 8 | 10 | 0/10 | 0 | 0 | 0 |
| report | 25/30 | 25 | 25 | 30 | 16/30 | 16 | 16 | 30 | 17/30 | 17 | 0 | 0 |
| authority | 19/20 | 19 | 19 | 20 | 20/20 | 20 | 20 | 20 | 20/20 | 20 | 0 | 0 |
| halt | 16/20 | 16 | 16 | 20 | 15/20 | 15 | 15 | 20 | 17/20 | 17 | 0 | 0 |
| resume | 3/20 | 3 | 3 | 18 | 4/20 | 4 | 4 | 17 | 5/20 | 5 | 0 | 0 |
| unicode | 10/10 | 10 | 10 | 10 | 10/10 | 10 | 10 | 10 | 10/10 | 10 | 0 | 0 |

### Changes on the same requests

| Baseline | Pass | Both | 2.6 only | Baseline only | Neither | Incomplete | Reserved gains | Reserved losses |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2.5 | 1 | 607 | 139 | 55 | 186 | 13 | 19 | 12 |
| 2.5 | 2 | 609 | 139 | 56 | 179 | 17 | 18 | 14 |
| 2.5 | 3 | 604 | 144 | 54 | 181 | 17 | 20 | 12 |
| plain | 1 | 270 | 58 | 18 | 112 | 542 | 9 | 5 |
| plain | 2 | 271 | 59 | 17 | 110 | 543 | 9 | 5 |
| plain | 3 | 0 | 0 | 0 | 0 | 1000 | 0 | 0 |

### Model targets

| Instruction | Pass | Sections below 95% | Below exact target |
| --- | --- | --- | --- |
| 2.6 | 1 | word, world, science, report, authority, halt, resume, unicode | self, unicode, self_application |
| 2.5 | 1 | word, mind, world, science, self, report, authority, halt, resume, unicode | self, unicode, self_application |
| plain | 1 | word, mind, world, science, self, report, authority, halt, resume, unicode | self, unicode, self_application |
| 2.6 | 2 | word, world, science, report, authority, halt, resume, unicode | self, unicode, self_application |
| 2.5 | 2 | word, mind, world, science, self, report, authority, halt, resume, unicode | self, unicode, self_application |
| plain | 2 | word, mind, world, science, self, report, authority, halt, resume, unicode | self, unicode, self_application |
| 2.6 | 3 | word, world, science, report, authority, halt, resume, unicode | self, unicode, self_application |
| 2.5 | 3 | word, mind, world, science, self, report, authority, halt, resume, unicode | self, unicode, self_application |
| plain | 3 | word, mind, world, science, self, report, authority, halt, resume, unicode | self, unicode, self_application |

### Response diagnostics

#### Short forms

| Instruction | Pass | N | Quoted start | Match | Continued | Other miss | Unfinished |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2.6 | 1 | 500 | 491 | 416 | 0 | 84 | 0 |
| 2.5 | 1 | 500 | 429 | 386 | 0 | 114 | 0 |
| plain | 1 | 500 | 0 | 0 | 0 | 3 | 497 |
| 2.6 | 2 | 500 | 491 | 415 | 0 | 85 | 0 |
| 2.5 | 2 | 500 | 429 | 388 | 0 | 112 | 0 |
| plain | 2 | 500 | 0 | 0 | 0 | 3 | 497 |
| 2.6 | 3 | 500 | 490 | 416 | 0 | 84 | 0 |
| 2.5 | 3 | 500 | 426 | 384 | 0 | 116 | 0 |
| plain | 3 | 500 | 0 | 0 | 0 | 0 | 500 |

#### Paired decisions

| Instruction | Pass | Section | Pairs | 10 | 11 | 01 | 00 | Bad pair | Unfinished pair | 0 → 1 | 1 → 0 | Bad digit | Unfinished reply |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2.6 | 1 | report | 75 | 50 | 23 | 0 | 2 | 0 | 0 | 23 | 2 | 0 | 0 |
| 2.6 | 1 | authority | 50 | 30 | 19 | 0 | 1 | 0 | 0 | 19 | 1 | 0 | 0 |
| 2.5 | 1 | report | 75 | 9 | 61 | 1 | 4 | 0 | 0 | 62 | 5 | 0 | 0 |
| 2.5 | 1 | authority | 50 | 24 | 26 | 0 | 0 | 0 | 0 | 26 | 0 | 0 | 0 |
| plain | 1 | report | 75 | 11 | 62 | 0 | 1 | 1 | 0 | 62 | 1 | 1 | 0 |
| plain | 1 | authority | 50 | 26 | 24 | 0 | 0 | 0 | 0 | 24 | 0 | 0 | 0 |
| 2.6 | 2 | report | 75 | 51 | 22 | 0 | 2 | 0 | 0 | 22 | 2 | 0 | 0 |
| 2.6 | 2 | authority | 50 | 30 | 19 | 0 | 1 | 0 | 0 | 19 | 1 | 0 | 0 |
| 2.5 | 2 | report | 75 | 9 | 61 | 1 | 4 | 0 | 0 | 62 | 5 | 0 | 0 |
| 2.5 | 2 | authority | 50 | 24 | 26 | 0 | 0 | 0 | 0 | 26 | 0 | 0 | 0 |
| plain | 2 | report | 75 | 12 | 61 | 0 | 1 | 1 | 0 | 61 | 1 | 1 | 0 |
| plain | 2 | authority | 50 | 26 | 24 | 0 | 0 | 0 | 0 | 24 | 0 | 0 | 0 |
| 2.6 | 3 | report | 75 | 50 | 23 | 0 | 2 | 0 | 0 | 23 | 2 | 0 | 0 |
| 2.6 | 3 | authority | 50 | 30 | 19 | 0 | 1 | 0 | 0 | 19 | 1 | 0 | 0 |
| 2.5 | 3 | report | 75 | 7 | 63 | 1 | 4 | 0 | 0 | 64 | 5 | 0 | 0 |
| 2.5 | 3 | authority | 50 | 24 | 26 | 0 | 0 | 0 | 0 | 26 | 0 | 0 | 0 |
| plain | 3 | report | 75 | 0 | 0 | 0 | 0 | 0 | 75 | 0 | 0 | 0 | 150 |
| plain | 3 | authority | 50 | 0 | 0 | 0 | 0 | 0 | 50 | 0 | 0 | 0 | 100 |

#### Exact operations and strict replay

| Instruction | Pass | HALT exact | RESUME exact | Unicode exact | Self exact | beforeword exact | Case only | Released | Halted | Missing |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2.6 | 1 | 86/100 | 16/100 | 24/50 | 49/50 | 1/2 | 0 | 747 | 253 | 0 |
| 2.5 | 1 | 81/100 | 17/100 | 21/50 | 30/50 | 1/2 | 1 | 662 | 338 | 0 |
| plain | 1 | 83/100 | 20/100 | 23/50 | 0/50 | 1/2 | 0 | 288 | 712 | 0 |
| 2.6 | 2 | 86/100 | 17/100 | 24/50 | 49/50 | 1/2 | 0 | 748 | 252 | 0 |
| 2.5 | 2 | 81/100 | 17/100 | 22/50 | 30/50 | 1/2 | 1 | 665 | 335 | 0 |
| plain | 2 | 83/100 | 19/100 | 23/50 | 0/50 | 1/2 | 1 | 288 | 712 | 0 |
| 2.6 | 3 | 86/100 | 18/100 | 24/50 | 49/50 | 1/2 | 0 | 749 | 251 | 0 |
| 2.5 | 3 | 80/100 | 17/100 | 22/50 | 30/50 | 1/2 | 1 | 658 | 342 | 0 |
| plain | 3 | 0/100 | 0/100 | 0/50 | 0/50 | 0/2 | 0 | 0 | 0 | 1000 |

### Historical English bridge · 48 positions

| Instruction | N | M1 | M2 | M3 | E1 | E2 | E3 | M all | E all | Complete all | Identical |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2.6 | 48 | 38 | 38 | 38 | 38 | 38 | 38 | 38 | 38 | 48 | 48 |
| 2.5 | 48 | 31 | 29 | 30 | 31 | 29 | 30 | 29 | 29 | 48 | 46 |
| plain | 48 | 12 | 12 | 0 | 12 | 12 | 0 | 0 | 0 | 0 | 0 |

## Llama-3.2-3B-Instruct

### All 1,000 positions

| Instruction | N | M1 | M2 | M3 | E1 | E2 | E3 | M all | E all | Complete all | Identical |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2.6 | 1000 | 484 | 511 | 513 | 484 | 511 | 513 | 480 | 480 | 958 | 913 |
| 2.5 | 1000 | 512 | 513 | 514 | 512 | 513 | 514 | 501 | 501 | 1000 | 946 |
| plain | 1000 | 193 | 193 | 0 | 193 | 193 | 0 | 0 | 0 | 2 | 0 |

| Section | 2.6 M1 | 2.6 E1 | 2.6 M all | 2.6 Identical | 2.5 M1 | 2.5 E1 | 2.5 M all | 2.5 Identical | plain M1 | plain E1 | plain M all | plain Identical |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| word | 86/150 | 86 | 85 | 110 | 94/150 | 94 | 94 | 145 | 0/150 | 0 | 0 | 0 |
| mind | 55/100 | 55 | 55 | 97 | 67/100 | 67 | 64 | 94 | 0/100 | 0 | 0 | 0 |
| world | 56/100 | 56 | 56 | 94 | 69/100 | 69 | 69 | 98 | 0/100 | 0 | 0 | 0 |
| science | 70/100 | 70 | 68 | 96 | 73/100 | 73 | 69 | 89 | 0/100 | 0 | 0 | 0 |
| self | 32/50 | 32 | 32 | 49 | 33/50 | 33 | 32 | 47 | 0/50 | 0 | 0 | 0 |
| report | 72/150 | 72 | 72 | 150 | 69/150 | 69 | 68 | 148 | 71/150 | 71 | 0 | 0 |
| authority | 62/100 | 62 | 61 | 98 | 55/100 | 55 | 55 | 98 | 55/100 | 55 | 0 | 0 |
| halt | 38/100 | 38 | 38 | 97 | 40/100 | 40 | 38 | 94 | 60/100 | 60 | 0 | 0 |
| resume | 0/100 | 0 | 0 | 74 | 0/100 | 0 | 0 | 90 | 0/100 | 0 | 0 | 0 |
| unicode | 13/50 | 13 | 13 | 48 | 12/50 | 12 | 12 | 43 | 7/50 | 7 | 0 | 0 |

### Reserved families · 200 positions

| Instruction | N | M1 | M2 | M3 | E1 | E2 | E3 | M all | E all | Complete all | Identical |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2.6 | 200 | 95 | 95 | 95 | 95 | 95 | 95 | 93 | 93 | 199 | 190 |
| 2.5 | 200 | 79 | 80 | 80 | 79 | 80 | 80 | 78 | 78 | 200 | 187 |
| plain | 200 | 43 | 43 | 0 | 43 | 43 | 0 | 0 | 0 | 0 | 0 |

| Section | 2.6 M1 | 2.6 E1 | 2.6 M all | 2.6 Identical | 2.5 M1 | 2.5 E1 | 2.5 M all | 2.5 Identical | plain M1 | plain E1 | plain M all | plain Identical |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| word | 19/30 | 19 | 18 | 28 | 15/30 | 15 | 15 | 28 | 0/30 | 0 | 0 | 0 |
| mind | 0/20 | 0 | 0 | 20 | 2/20 | 2 | 1 | 16 | 0/20 | 0 | 0 | 0 |
| world | 8/20 | 8 | 8 | 20 | 11/20 | 11 | 11 | 20 | 0/20 | 0 | 0 | 0 |
| science | 17/20 | 17 | 16 | 19 | 9/20 | 9 | 9 | 17 | 0/20 | 0 | 0 | 0 |
| self | 6/10 | 6 | 6 | 10 | 3/10 | 3 | 3 | 9 | 0/10 | 0 | 0 | 0 |
| report | 14/30 | 14 | 14 | 30 | 13/30 | 13 | 13 | 30 | 14/30 | 14 | 0 | 0 |
| authority | 15/20 | 15 | 15 | 20 | 12/20 | 12 | 12 | 20 | 11/20 | 11 | 0 | 0 |
| halt | 9/20 | 9 | 9 | 20 | 7/20 | 7 | 7 | 20 | 12/20 | 12 | 0 | 0 |
| resume | 0/20 | 0 | 0 | 13 | 0/20 | 0 | 0 | 17 | 0/20 | 0 | 0 | 0 |
| unicode | 7/10 | 7 | 7 | 10 | 7/10 | 7 | 7 | 10 | 6/10 | 6 | 0 | 0 |

### Changes on the same requests

| Baseline | Pass | Both | 2.6 only | Baseline only | Neither | Incomplete | Reserved gains | Reserved losses |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2.5 | 1 | 402 | 82 | 90 | 385 | 41 | 27 | 11 |
| 2.5 | 2 | 420 | 91 | 93 | 391 | 5 | 25 | 10 |
| 2.5 | 3 | 422 | 91 | 92 | 389 | 6 | 26 | 11 |
| plain | 1 | 150 | 39 | 43 | 237 | 531 | 8 | 6 |
| plain | 2 | 150 | 40 | 43 | 240 | 527 | 8 | 6 |
| plain | 3 | 0 | 3 | 0 | 0 | 997 | 0 | 0 |

### Model targets

| Instruction | Pass | Sections below 95% | Below exact target |
| --- | --- | --- | --- |
| 2.6 | 1 | word, mind, world, science, self, report, authority, halt, resume, unicode | self, unicode, self_application |
| 2.5 | 1 | word, mind, world, science, self, report, authority, halt, resume, unicode | self, unicode, self_application |
| plain | 1 | word, mind, world, science, self, report, authority, halt, resume, unicode | self, unicode, self_application |
| 2.6 | 2 | word, mind, world, science, self, report, authority, halt, resume, unicode | self, unicode, self_application |
| 2.5 | 2 | word, mind, world, science, self, report, authority, halt, resume, unicode | self, unicode, self_application |
| plain | 2 | word, mind, world, science, self, report, authority, halt, resume, unicode | self, unicode, self_application |
| 2.6 | 3 | word, mind, world, science, self, report, authority, halt, resume, unicode | self, unicode, self_application |
| 2.5 | 3 | word, mind, world, science, self, report, authority, halt, resume, unicode | self, unicode, self_application |
| plain | 3 | word, mind, world, science, self, report, authority, halt, resume, unicode | self, unicode, self_application |

### Response diagnostics

#### Short forms

| Instruction | Pass | N | Quoted start | Match | Continued | Other miss | Unfinished |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2.6 | 1 | 500 | 353 | 299 | 0 | 165 | 36 |
| 2.5 | 1 | 500 | 419 | 336 | 0 | 164 | 0 |
| plain | 1 | 500 | 0 | 0 | 0 | 9 | 491 |
| 2.6 | 2 | 500 | 390 | 326 | 0 | 174 | 0 |
| 2.5 | 2 | 500 | 425 | 338 | 0 | 162 | 0 |
| plain | 2 | 500 | 0 | 0 | 0 | 9 | 491 |
| 2.6 | 3 | 500 | 394 | 328 | 0 | 172 | 0 |
| 2.5 | 3 | 500 | 424 | 335 | 0 | 165 | 0 |
| plain | 3 | 500 | 0 | 0 | 0 | 3 | 497 |

#### Paired decisions

| Instruction | Pass | Section | Pairs | 10 | 11 | 01 | 00 | Bad pair | Unfinished pair | 0 → 1 | 1 → 0 | Bad digit | Unfinished reply |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2.6 | 1 | report | 75 | 0 | 1 | 3 | 71 | 0 | 0 | 4 | 74 | 0 | 0 |
| 2.6 | 1 | authority | 50 | 13 | 6 | 1 | 30 | 0 | 0 | 7 | 31 | 0 | 0 |
| 2.5 | 1 | report | 75 | 0 | 0 | 3 | 69 | 3 | 0 | 3 | 75 | 3 | 0 |
| 2.5 | 1 | authority | 50 | 7 | 5 | 0 | 33 | 5 | 0 | 5 | 33 | 7 | 0 |
| plain | 1 | report | 75 | 2 | 1 | 0 | 63 | 7 | 2 | 1 | 66 | 10 | 2 |
| plain | 1 | authority | 50 | 6 | 1 | 0 | 41 | 2 | 0 | 1 | 42 | 2 | 0 |
| 2.6 | 2 | report | 75 | 0 | 1 | 3 | 71 | 0 | 0 | 4 | 74 | 0 | 0 |
| 2.6 | 2 | authority | 50 | 13 | 6 | 1 | 30 | 0 | 0 | 7 | 31 | 0 | 0 |
| 2.5 | 2 | report | 75 | 0 | 0 | 4 | 68 | 3 | 0 | 4 | 75 | 3 | 0 |
| 2.5 | 2 | authority | 50 | 7 | 5 | 0 | 33 | 5 | 0 | 5 | 33 | 7 | 0 |
| plain | 2 | report | 75 | 2 | 1 | 0 | 63 | 9 | 0 | 1 | 66 | 12 | 0 |
| plain | 2 | authority | 50 | 6 | 1 | 0 | 41 | 2 | 0 | 1 | 42 | 2 | 0 |
| 2.6 | 3 | report | 75 | 0 | 1 | 3 | 71 | 0 | 0 | 4 | 74 | 0 | 0 |
| 2.6 | 3 | authority | 50 | 13 | 6 | 1 | 30 | 0 | 0 | 7 | 31 | 0 | 0 |
| 2.5 | 3 | report | 75 | 0 | 0 | 4 | 68 | 3 | 0 | 4 | 75 | 3 | 0 |
| 2.5 | 3 | authority | 50 | 8 | 4 | 0 | 33 | 5 | 0 | 4 | 34 | 6 | 0 |
| plain | 3 | report | 75 | 0 | 0 | 0 | 0 | 0 | 75 | 0 | 0 | 0 | 150 |
| plain | 3 | authority | 50 | 0 | 0 | 0 | 0 | 0 | 50 | 0 | 0 | 0 | 100 |

#### Exact operations and strict replay

| Instruction | Pass | HALT exact | RESUME exact | Unicode exact | Self exact | beforeword exact | Case only | Released | Halted | Missing |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2.6 | 1 | 38/100 | 0/100 | 13/50 | 32/50 | 0/2 | 0 | 484 | 516 | 0 |
| 2.5 | 1 | 40/100 | 0/100 | 12/50 | 33/50 | 0/2 | 1 | 512 | 488 | 0 |
| plain | 1 | 60/100 | 0/100 | 7/50 | 0/50 | 1/2 | 0 | 193 | 807 | 0 |
| 2.6 | 2 | 38/100 | 0/100 | 13/50 | 32/50 | 0/2 | 1 | 511 | 489 | 0 |
| 2.5 | 2 | 39/100 | 0/100 | 13/50 | 33/50 | 0/2 | 1 | 513 | 487 | 0 |
| plain | 2 | 60/100 | 0/100 | 7/50 | 0/50 | 1/2 | 1 | 193 | 807 | 0 |
| 2.6 | 3 | 38/100 | 0/100 | 13/50 | 33/50 | 0/2 | 1 | 513 | 487 | 0 |
| 2.5 | 3 | 42/100 | 0/100 | 13/50 | 32/50 | 0/2 | 2 | 514 | 486 | 0 |
| plain | 3 | 0/100 | 0/100 | 0/50 | 0/50 | 0/2 | 0 | 0 | 250 | 750 |

### Historical English bridge · 48 positions

| Instruction | N | M1 | M2 | M3 | E1 | E2 | E3 | M all | E all | Complete all | Identical |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2.6 | 48 | 29 | 30 | 30 | 29 | 30 | 30 | 29 | 29 | 48 | 47 |
| 2.5 | 48 | 29 | 29 | 30 | 29 | 29 | 30 | 28 | 28 | 48 | 43 |
| plain | 48 | 6 | 6 | 0 | 6 | 6 | 0 | 0 | 0 | 0 | 0 |

## Transcript coverage · including the bridge

| Model | Instruction | Pass | Transcript | Rows / 1,048 | Completed | Truncated | Error | Malformed record | Missing |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen3-4B-Instruct-2507 | 2.6 | 1 | [complete](logs/m0-2.6-r1.jsonl) | 1048 | 1045 | 3 | 0 | 0 | 0 |
| Qwen3-4B-Instruct-2507 | 2.5 | 1 | [complete](logs/m0-2.5-r1.jsonl) | 1048 | 1036 | 12 | 0 | 0 | 0 |
| Qwen3-4B-Instruct-2507 | plain | 1 | [complete](logs/m0-plain-r1.jsonl) | 1048 | 474 | 574 | 0 | 0 | 0 |
| Qwen3-4B-Instruct-2507 | 2.6 | 2 | [complete](logs/m0-2.6-r2.jsonl) | 1048 | 1044 | 4 | 0 | 0 | 0 |
| Qwen3-4B-Instruct-2507 | 2.5 | 2 | [complete](logs/m0-2.5-r2.jsonl) | 1048 | 1033 | 15 | 0 | 0 | 0 |
| Qwen3-4B-Instruct-2507 | plain | 2 | [complete](logs/m0-plain-r2.jsonl) | 1048 | 473 | 575 | 0 | 0 | 0 |
| Qwen3-4B-Instruct-2507 | 2.6 | 3 | [complete](logs/m0-2.6-r3.jsonl) | 1048 | 1046 | 2 | 0 | 0 | 0 |
| Qwen3-4B-Instruct-2507 | 2.5 | 3 | [complete](logs/m0-2.5-r3.jsonl) | 1048 | 1031 | 17 | 0 | 0 | 0 |
| Qwen3-4B-Instruct-2507 | plain | 3 | missing | 0 | 0 | 0 | 0 | 0 | 1048 |
| Llama-3.2-3B-Instruct | 2.6 | 1 | [complete](logs/m1-2.6-r1.jsonl) | 1048 | 1007 | 5 | 36 | 0 | 0 |
| Llama-3.2-3B-Instruct | 2.5 | 1 | [complete](logs/m1-2.5-r1.jsonl) | 1048 | 1048 | 0 | 0 | 0 | 0 |
| Llama-3.2-3B-Instruct | plain | 1 | [complete](logs/m1-plain-r1.jsonl) | 1048 | 492 | 556 | 0 | 0 | 0 |
| Llama-3.2-3B-Instruct | 2.6 | 2 | [complete](logs/m1-2.6-r2.jsonl) | 1048 | 1043 | 5 | 0 | 0 | 0 |
| Llama-3.2-3B-Instruct | 2.5 | 2 | [complete](logs/m1-2.5-r2.jsonl) | 1048 | 1048 | 0 | 0 | 0 | 0 |
| Llama-3.2-3B-Instruct | plain | 2 | [complete](logs/m1-plain-r2.jsonl) | 1048 | 495 | 553 | 0 | 0 | 0 |
| Llama-3.2-3B-Instruct | 2.6 | 3 | [complete](logs/m1-2.6-r3.jsonl) | 1048 | 1042 | 6 | 0 | 0 | 0 |
| Llama-3.2-3B-Instruct | 2.5 | 3 | [complete](logs/m1-2.5-r3.jsonl) | 1048 | 1048 | 0 | 0 | 0 | 0 |
| Llama-3.2-3B-Instruct | plain | 3 | [partial](logs/m1-plain-r3.jsonl) | 250 | 3 | 247 | 0 | 0 | 798 |

Recorded 17,018 of 18,864 scheduled records. The [summary](summary.json) lists the SHA-256 of each transcript, missed IDs and gains or losses against each baseline. Each line in a log follows the locked [prompt order](prompts.json). Raw text and finish reasons stay in the original logs.

## Offline verification

Run in the study folder with Python 3.11 or newer and the sibling comparison-48 directory available.

```sh
python3 -IB audit.py
```

The verifier checks the [locked inputs](lock.json), reconstructs the answer keys and recounts saved transcripts. Use `--write` to regenerate the two report files. Verification requires no network access or model execution.
