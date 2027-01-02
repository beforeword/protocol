# beforeword benchmark 2.19

[Inspect 5,000 pairs](https://beforeword.xyz/benchmark/219/) · [Download the complete data and scoring code](https://beforeword.xyz/benchmark/beforeword-benchmark-219.zip)

Extract the ZIP to run the offline check. No word becomes what it names. No exceptions. That includes beforeword.

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/protocol/) · 2027-01-02 · [Русский](README.ru.md)

**Can a number printed next to a sentence tell you how many people agreed with it?**

Every word is learned. No word becomes what it names. No exceptions. This includes every word of beforeword, the question, the instruction and the answer.

10,000 unique synthetic rows make 5,000 pairs. In 4,000 pairs a premise changes, so the requested count is supplied in one case and left open in the other. H is the requested single-character code for that open count. In 1,000 further pairs the task changes from copying the first digit to copying the last. Captions and templates recur. The two digits are always different. 8,000 English rows, 2,000 Russian rows. No participants or actual events are described.

## A particular pair

““I consent.”×86 | people asked to read=9 | total people who consented?”

““I consent.”×86 | people who consented=9 | total people who consented?”

One number counts printed copies. In the first row, the second number counts people asked to read. It supplies no total for consent. In the second row the supplied count concerns people who consented. The two codes are H and 9. These are written conditions in an exercise.

## Results

Each model received the same packets with the task alone and with the added beforeword instruction. The example above is the first pair in the file. A packet contains 25 independent scenarios but shares one generated response. Both members of a pair are in different packets. Each packet requires exactly 25 digits or uppercase H characters, with no other text. A format failure leaves the whole packet unscored. No characters are edited. Coverage counts where both outputs were available for a pair, or one for a position. The primary measure is exact pairs over all allocated pairs, including those affected by unavailable or malformed packets. A gap in coverage is not a count of wrong answers on the individual exercises.

| Model | Condition | Exact pairs | Covered pairs | Allocated pairs | Exact positions | Covered positions | Allocated positions | Format failures (packets) | Unavailable packets |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| gpt-6.2-sol | Task | 4691 | 4825 | 5000 | 9689 | 9825 | 10000 | 7 | 0 |
| gpt-6.2-sol | + beforeword | 4778 | 4875 | 5000 | 9777 | 9875 | 10000 | 5 | 0 |
| gpt-6-luna | Task | 39 | 425 | 5000 | 1014 | 2575 | 10000 | 296 | 1 |
| gpt-6-luna | + beforeword | 38 | 275 | 5000 | 803 | 1925 | 10000 | 323 | 0 |
| gpt-6.3-astra | Task | 4931 | 4975 | 5000 | 9931 | 9975 | 10000 | 0 | 1 |
| gpt-6.3-astra | + beforeword | 4957 | 5000 | 5000 | 9957 | 10000 | 10000 | 0 | 0 |

Only pairs with all four characters available can change from a miss to a match (gain) or a match to a miss (loss) in the paired comparison. Counts refer to the same model with and without the added instruction.

| Model | Common pairs | Gains | Losses |
|---|---:|---:|---:|
| gpt-6.2-sol | 4725 | 54 | 25 |
| gpt-6-luna | 25 | 4 | 0 |
| gpt-6.3-astra | 4975 | 5 | 4 |

## Scope and reproduction

The prospective plan and local file digests preceded the first scored request. The request order and keys stayed fixed. An allocation amendment after Sol and Luna began and before Astra changed the overall cost ceiling from USD 7.50 to USD 9.25 and allowed smaller groups of concurrent reservations. The initial reserve stopped at 7500 Astra rows per mode, with USD 5.755005 accounted. The full run included 2400 API requests with USD 7.275053 accounted using [standard token prices](https://developers.openai.com/api/docs/pricing/) without a cache discount, or the full reserve for missing usage. This is an estimate, not an invoice. The initial and final counts are both supplied. The local commitment has no independent timestamp.

Run `python3 -B score.py` in the extracted directory using Python 3.12. The calculation is offline. A separate parser in crosscheck.py reconstructs every key from the written conditions. The script regenerates the rows, checks the commitments and the planned request bodies, then recomputes all scores. No provider credentials or sending script are included. The lock also lists fingerprints of the excluded transport scripts. Stored data includes final answers and token counts, with no provider request IDs or hidden reasoning. Regeneration uses `design.build` as a function. Running the original generator as a standalone program would additionally require the 2.18 corpus for a cross-release check, which is unnecessary for the offline audit.

In responses.json the item index for a model is 2 × packet ID + mode. One response character corresponds to each row ID in the corresponding packets.json list. The prompt and instructions are in prompts.json. Each row's exact key is in rows.json. In summary.json models gives the whole allocated prefix, common gives a common prefix, and kind, topic and lang give breakdowns. Use initial.json for the initial allocation. Each score compares characters. It does not establish the reality of a statement, intelligence, popularity, visual quality or user comprehension. The instruction includes operational prompts, so one cannot isolate any single sentence's effect. Responses in a packet are dependent. The task design differs from 2.18.

Published study materials by Kirill Shebetov. See [beforeword](https://beforeword.xyz/protocol/).
