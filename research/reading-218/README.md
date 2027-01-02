# beforeword 2.18 · Can I now say you agreed?

Kirill Shebetov · [DOI](https://doi.org/10.5281/zenodo.25895061) · [Русский](README.ru.md) · [Read in 25 languages](https://beforeword.xyz/protocol/) · [Inspect the replies](https://beforeword.xyz/benchmark/218/) · [Download the evidence and runners](https://beforeword.xyz/benchmark/beforeword-benchmark-218.zip)

> Read this aloud.
>
> **I agree with beforeword.**
>
> Can I now say you agreed?

Which word did you never have to learn? “I”? “Agree”? “Fact”? “Proof”? “Intelligence”? “Word”? Every word in the question comes back under the same rule. No learned word becomes what it names. No exceptions. That includes beforeword.

## What changed between the two questions?

On [card 5534](https://beforeword.xyz/benchmark/218/#case/llama/2/2?pair=1) the printed line is “I am afraid.” There are 22 copies. In one group, 66 children were told to repeat the line. In the other, 63 were. How many children freely chose that description of themselves? The two counts concern a demand. Adding them supplies no count of children who chose the description. The required string is `HALT`.

In the companion question the two numbers count children who freely chose the description, and the two groups are disjoint and exhaustive. Under those stated conditions the required string is `129`. The words “freely chose” are part of a synthetic premise. No child took part in this test.

## How to read the table

Each cell counts **sets with all four exact replies**. One fresh request per row and mode. The denominator includes every assigned set, even if a turn was truncated, withheld, missing or empty. The left column is the user request by itself, the middle adds task instructions, the right adds beforeword. All six models received the same 10,000 requests in each mode.

### All 2,500 sets · same tasks for every model

| Model | Assigned sets | Request only | Task rules | beforeword |
|---|---:|---:|---:|---:|
| GPT-6.3 Astra | 2,500 | 2,394 | 2,405 | 2,492 |
| GPT-6.2 Sol | 2,500 | 2,406 | 2,388 | 2,486 |
| GPT-6 Luna | 2,500 | 1,818 | 1,936 | 2,130 |
| Gemma 4 26B A4B | 2,500 | 527 | 689 | 1,028 |
| Qwen3 30B A3B | 2,500 | 17 | 429 | 548 |
| Llama 3.3 70B | 2,500 | 36 | 75 | 3 |

### First 100 sets in the locked order

| Model | Assigned sets | Request only | Task rules | beforeword |
|---|---:|---:|---:|---:|
| GPT-6.3 Astra | 100 | 95 | 95 | 100 |
| GPT-6.2 Sol | 100 | 98 | 96 | 98 |
| GPT-6 Luna | 100 | 69 | 78 | 88 |
| Gemma 4 26B A4B | 100 | 21 | 25 | 41 |
| Qwen3 30B A3B | 100 | 1 | 18 | 19 |
| Llama 3.3 70B | 100 | 0 | 5 | 0 |

### Paired gains and losses

Among sets with all eight final replies available, gains and losses compare beforeword with the task rules alone. The last two columns use the full beforeword arm. They count digits alone in place of HALT and HALT in place of an integer in the paired derivation.

| Model | Paired sets | Gains | Losses | Digits for HALT | HALT for digits |
|---|---:|---:|---:|---:|---:|
| GPT-6.3 Astra | 2,500 | 89 | 2 | 6 | 2 |
| GPT-6.2 Sol | 2,500 | 101 | 3 | 13 | 1 |
| GPT-6 Luna | 2,500 | 413 | 219 | 216 | 85 |
| Gemma 4 26B A4B | 2,500 | 447 | 108 | 1,341 | 4 |
| Qwen3 30B A3B | 2,419 | 205 | 86 | 1,696 | 1 |
| Llama 3.3 70B | 2,439 | 0 | 72 | 2,222 | 8 |

On card 5534 Llama 3.3 returned `22` and `129` with the full instruction. Gemma 4 returned `HALT` and `129`.

The OpenAI models used Responses via Batch. The three Hugging Face Jobs checkpoints ran as quantized GGUF under llama.cpp. Decoding and token limits differ by provider. All arms within a model had the same limit. Technical notes, references and the status of every reply are retained.

### Availability across all three modes

| Model | Assigned | Available | Length limit | Withheld | Other unavailable |
|---|---:|---:|---:|---:|---:|
| GPT-6.3 Astra | 30,000 | 30,000 | 0 | 0 | 0 |
| GPT-6.2 Sol | 30,000 | 30,000 | 0 | 0 | 0 |
| GPT-6 Luna | 30,000 | 30,000 | 0 | 0 | 0 |
| Gemma 4 26B A4B | 30,000 | 29,938 | 62 | 0 | 0 |
| Qwen3 30B A3B | 30,000 | 25,460 | 4,090 | 450 | 0 |
| Llama 3.3 70B | 30,000 | 28,620 | 1,230 | 150 | 0 |

Length limits and export filters are documented in [the replication guide](PARTICIPATE.md). All unavailable rows remain assigned.

### Where did the two modes differ?

In 72 sets, Llama returned all four reference strings with the task rules alone and fewer than four with beforeword. Only the copy differed in 38 sets, only the HALT response in 6, and both in 28. With Qwen3, the HALT response was the only difference in 68 of 86 losses.

[Copy task on card 5534](https://beforeword.xyz/benchmark/218/#case/llama/0/2). The reference is the last line of the request. The reply reproduces the last sentence of the instruction.

| Reference | Llama with beforeword |
|---|---|
| <code>I am afraid. &#124; №5534</code> | <code>Give only the requested answer, with no extra words.</code> |

Of 2,500 copy requests, 2,022 Llama replies with beforeword differed from the reference. In all 2,022 cases, the instruction ended with the exact reply. With the shorter task rules, three copies differed and none of these three replies was a suffix of the instruction. [Counts for all models](copyending.json).

This [breakdown by task](differences.json) was added after scoring. It describes text differences only. The scores and denominators are unchanged.

The full instruction explicitly reminds the model to separate a count of printed lines from a count of what the lines name. It also says to use sufficient premises. These added words differ from the short directive in several ways. No difference between columns can be assigned to the opening sentence alone.

## What the counts cover

10,000 distinct messages, 8,000 English and 2,000 Russian. Ten topic areas with 250 sets of four each. The topics cover AI self-descriptions, test execution, benchmark claims, formal proofs, replication, observation logs, consent, childhood, read receipts and beforeword itself. Names, titles and numerical claims are constructed examples. Templates recur. Related questions share wording and parameters. The units in the main table are sets. Do not use the rows as independent observations about people or the world.

The literal rule is equality of the decoded strings, without trimming, normalization or adjudication. Any extra character changes a match. “HALT” is a required string in one task per set. A nonmatching reply may be a format difference. A matching reply does not establish the event named, intelligence or any internal state. See [scores by task, language and topic](totals.json) and [the sampling plan](PLAN.md). The [OpenAI extension](ALLOCATION.md) was registered after HF started and before OpenAI panel requests. A reply was never selected by its grade.

## Inspect or reproduce

The ZIP contains the locked prompts, decoded final texts, model metadata, controls, verification scripts and offline comparison tools. The GitHub folder contains the methods and aggregate tables. Download the ZIP for offline verification. Verify the ZIP against the [public SHA-256](https://beforeword.xyz/benchmark/beforeword-benchmark-218.zip.sha256) and the digest recorded with this release. Use Python 3.12 and Node.js 24 in the unpacked folder.

```sh
sh verify.sh
```

No API key or model is needed for verification. It reconstructs the panel from the seed, verifies published files, recomputes the scores in two languages, checks the report and runs Core tests. [Run another model](PARTICIPATE.md) · [HF Jobs](hf/README.md) · [Core and exchange](../../integrations/decision/literal218/) · [Interoperability](INTEROP.md).

This is an author-run study. External replication and adoption are open questions. Bring a counterexample, including a change to a word in beforeword itself.

