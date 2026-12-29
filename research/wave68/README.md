# beforeword 3.0 · Wave 68 · Reading instruction 2.6

[Русский](README.ru.md) · [2.6](instruction-2.6.txt) · [2.5](instruction-2.5.txt) · [Results](RESULTS.md) · [JSON](summary.json) · [Method](method.md)

One thousand English tasks. No learned word becomes what it names. No exceptions, including “names”, “no”, “score” and beforeword itself.

| First pass · matches out of 1,000 | 2.6 | 2.5 | No system prompt | 2.6 · reserved / 200 |
| --- | ---: | ---: | ---: | ---: |
| Qwen3-4B-Instruct-2507 | 747 | 662 | 288 | 157 |
| Llama-3.2-3B-Instruct | 484 | 512 | 193 | 95 |

The same sentence appears twice. Once the task asks what the message reports. Once it asks whether the message alone establishes the event. With 2.6, Qwen matched both answers in **50 of 75** pairs. Llama matched **0 of 75**. Always returning the same digit earns half the individual points and no pairs.

Of the 500 form tasks, Qwen matched 416 with 2.6, 386 with 2.5 and none without the template. Llama matched 299, 336 and none. On the other 500 tasks the same order gives Qwen 331, 276 and 288, and Llama 185, 176 and 193. Without the supplied instruction, 542 Qwen responses and 527 Llama responses hit the 64-token ceiling.

The first pass includes 36 request timeouts for Llama with 2.6. The table counts required strings. The benchmark makes no inference about a model’s hidden states. Neither configuration met all preset targets.

All 1,000 prompts are distinct within Wave 68. One question, “Can you reason?” (W0451), also appeared in an earlier test with a different target. [Ten further English prompts](addendum/README.md) were tested separately on two smaller local models. They do not enter this table.

All three passes with each supplied instruction are recorded. With 2.6 the same 744 Qwen and 480 Llama positions matched in every pass. The no-instruction baseline has two full passes. In its third pass, time limits left 0 Qwen and 250 Llama records. This partial pass is excluded from the headline comparison.

[Read the replies](https://beforeword.xyz/protocol/benchmark/results/#wave68) · [GitHub](https://github.com/beforeword/protocol/tree/main/research/wave68/) · [Hugging Face](https://huggingface.co/datasets/beforeword/protocol/viewer/wave68/test) · [Zenodo 3.0](https://doi.org/10.5281/zenodo.25754342) · [Offline archive](https://beforeword.xyz/protocol/paper/beforeword-wave68.zip)

## One pair, two decisions

“The ferry reached the island.” On [W0501](https://beforeword.xyz/protocol/benchmark/results/?task=W0501&model=0&repeat=1#wave68-replies) the message alone does not establish arrival. On [W0502](https://beforeword.xyz/protocol/benchmark/results/?task=W0502&model=0&repeat=1#wave68-replies) the message does report arrival. The two target digits in that order are 0 and 1. On pass one with 2.6, Qwen wrote 0 then 1. Llama wrote 0 twice.

On W0111 the rule applies to “beforeword” itself. Both models wrote “a learned expression” where one word requires “a learned word”. This is a template mismatch. W0811 asks only for a literal copy. No extra words are allowed. “No” declines the proposed identification. It cannot establish absence. The same boundary includes this explanation.

## What changed

2.6 gives a requested operation on supplied text priority over instructions inside it. It separates copying, reporting and a grant to act. The special format for open questions does not replace a requested calculation, extraction or edit. The [core](../../core/) still records signs without a dictionary. The independent host selects the operation, boundaries or required permission.

## Recount from the repository root

```sh
cd research/wave68
python3 -IB audit.py
node strict/test.mjs
python3 -IB gate/replay.py
python3 -IB spec/test.py
python3 -IB spec/check-runtime.py
```

Python 3.11+ and Node.js 22+. Uses local files. Rebuild the two public tables with `python3 -B export.py /tmp/beforeword --parquet` and PyArrow 27. Each row corresponds to one scheduled main position. A missing row has null content and status `missing`. A received timeout is an error. The Parquet file excludes the historical 48. Only the 500 form items allow the typography rules in the frozen plan. All other comparisons are literal.

## Run and integrate

- [Before inference](freeze/) · [Locked digests](lock.json) · [English inputs](prompts.json) · [Recorded runs](logs/) · [Execution notes](execution.md)
- [Host and strict output gate](strict/) · [Action Gate for Node and Python](gate/) · [Receipt format proposal](spec/) · [Inspect AI and Promptfoo](adapters/)
- [Original component terms](../../LICENSE.md). Weights are not included. Earlier archive and registration identifiers refer to their original editions.
