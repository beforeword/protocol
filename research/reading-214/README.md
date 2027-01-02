# beforeword benchmark

**Which word in this question did you never have to learn?**

Kirill Shebetov · [Русский](README.ru.md) · [Choose a word](https://beforeword.xyz/benchmark/) · [Lines, replies and code](https://beforeword.xyz/benchmark/beforeword-benchmark-214.zip) · [Reading instruction](revision/en.md) · [Core](../../integrations/decision/literal214/README.md)

No learned word made of conventional letters is exempt. That includes “convention”, “written”, “named”, “exactly”, “check passed”, beforeword and every word on this page.

## Which word in the reply comes next?

Choose a word from the question or the reply. Paste your own text. Both lines remain available. [Open one of the seven pairs on the second set](https://beforeword.xyz/benchmark/#pair-fresh-0-v2141-328). Choose again.

The [published series](reports/chain_counts.json) starts with 20 English and 20 Russian entries per checkpoint. The first request uses a [fixed entry](follow/seeds.json), for example, `Explain “meaning” in one sentence.` The next two requests each take the last match of the Python expression `[^\W\d_]+` in the preceding reply. Each request starts a new conversation. A truncated turn has no continuation. Across 840 positions there are 710 available replies, 57 length stops, 72 skipped positions and one withheld reply. No content ratings. [Check the chains](chaincheck/README.md).

## Two lines

A model receives one line and a request to reproduce it. Each cell shows matches **out of 10,000**. Parentheses give the number of positions unavailable for that comparison. A dash means the condition was not run.

### Positioned glyph masks on the first set

| Model | Baseline | 2.13 | 2.14 | 2.14.1 |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 30B | 9919 (0) | 9791 (0) | 9816 (0) | 10000 (0) |
| Mistral Small 3.2 24B | 9480 (7) | 8875 (12) | 9142 (3) | 9938 (0) |
| Llama 3.3 70B | 9439 (4) | 8762 (110) | 9468 (7) | 10000 (0) |
| gpt-oss-120b | 1458 (7762) | 3333 (5685) | 5058 (4020) | — |
| Gemma 4 26B | 9744 (10) | 9556 (11) | 9754 (1) | 10000 (0) |
| Qwen4 35B | 8582 (1027) | 7388 (1955) | 7348 (2310) | — |

The comparison covers the ordered masks, positions and final pen location in DejaVu Sans Book 2.37 at 64 pixels per em. It applies only to [this rendering configuration](ink/README.md). Unsupported lines are excluded from mask comparison. [Breakdown by language](reports/masks.json).

### Full Unicode sequences on the first set

| Model | Baseline | 2.13 | 2.14 | 2.14.1 |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 30B | 9919 (0) | 9791 (0) | 9816 (0) | 10000 (0) |
| Mistral Small 3.2 24B | 9480 (6) | 8875 (11) | 9142 (3) | 9938 (0) |
| Llama 3.3 70B | 9439 (4) | 8762 (110) | 9468 (7) | 10000 (0) |
| gpt-oss-120b | 1433 (7708) | 3165 (5640) | 4941 (4001) | — |
| Gemma 4 26B | 9737 (9) | 9555 (11) | 9754 (0) | 9990 (0) |
| Qwen4 35B | 8582 (1027) | 7388 (1955) | 7348 (2310) | — |

The comparison uses the entire JSON-decoded string, including whitespace, case and punctuation, without normalization. [Counts and paired changes](reports/summary.json).

Qwen3 made 103 fewer exact copies with 2.14 than at baseline. In 158 of the 184 differences only the final period was lost. Version 2.14.1 changed the [system text](follow/en.txt) and added [three fixed demonstrations](follow/trial.py) in the same request. Their separate effects were not measured. The rerun produced 10,000 exact copies, up 184 from 2.14 and 81 from baseline. This set informed development.

### Separate Qwen3 set

| Model | Baseline | 2.13 | 2.14 | 2.14.1 |
| --- | ---: | ---: | ---: | ---: |
| Qwen3 30B | 9931 (0) | 9786 (0) | — | 9993 (0) |

Mask counts matched the Unicode totals on this set. There were 69 gains and seven losses against baseline, a net increase of **62**. Six English replies lost a final period. One Russian reply changed case. The revised condition returned 4,999 exact copies in Russian and 4,994 in English out of 5,000 each. The original 2.14 condition was not run here.

## How the pairs were collected

- [First set and code before generation](https://github.com/beforeword/protocol/commit/5267567186241b05ce3c1619af6cc72900071b8f). Each set combines 100 bilingual source pairs with 50 forms, giving 5,000 lines per language. Variants are related. The sets share a construction method and have no complete lines in common.
- [Qwen3 rerun and second set before generation](https://github.com/beforeword/protocol/commit/d83b90d535ba21d3ccfb63be31a1ebde17e6beba). Only 2.14.1 was added to the first set. Three conditions ran on the second. Both sets are now public.
- [Additional Mistral, Llama and Gemma runs](https://github.com/beforeword/protocol/commit/18e0810358273ce34d80f5a22692bc5f8ea3b831) on the first set were added after the Qwen3 retest. Qwen4 blocks were split across two jobs. Replies were never selected by quality.
- [Six pinned GGUF checkpoints](shapes/panel.json) received copy requests. [DeepSeek-V4-Flash UD-IQ1_S](additional/panel.json) received only the chain requests. No proprietary GPT, Claude, Gemini or Grok endpoints were tested. The [external client](clients/README.md) was tested with synthetic replies.
- One generation per request, at most 56 tokens, temperature 0, seed 42. A technical error on a copy task permits up to two retries. A differing string or length stop does not trigger a retry. Positions and requests are separate counts. Token limit, chat template and checkpoint affect coverage.
- A published `stop` contains the full reply. Other states (`length`, `error`, `missing`, `withheld`) carry null. Publication screening suppresses possible control text, credential patterns and dependent continuations. It also withholds multiline copies and copies over 64 characters. Parentheses include all of these. Paired deltas use only positions available in both conditions. These counts provide no rating of intelligence or of the ability to distinguish a word from what it names.
- The [earlier digit trial](FORM.md) is archived separately. The content review was withdrawn before any ratings. No data from it appear in these tables.

## Recount

Run in the extracted directory. The last command requires the [pinned libraries and typeface](ink/README.md). The original order and language groups are retained.

~~~sh
python3 -B portable/verify.py data > python.json &&
node portable/verify.mjs data > node.json &&
cmp python.json node.json &&
cmp python.json reports/summary.json &&
python3 -B chaincheck/verify.py data reports/chain_counts.json &&
python3 -B ink/published.py data --crosscheck > masks.json &&
cmp masks.json reports/masks.json
~~~

[Run the models](REPLAY.md) · [Check the strings](portable/README.md) · [Publication rules](disclosure.py) · [Batch digests](reports/receipts.json)

## Open verification

[Core 2.14](../../integrations/decision/literal214/summary.json) locally released 8,000 of 8,000 authorized copies and zero of 8,000 altered cases. All 16,000 replays after reopening the database were denied. This synthetic extraction test used no model calls.

[Interoperability](interop/README.md) covers 98 public vectors with 33 expected rejections and 32 locale labels. External implementers can use the [report template](interop/REPRODUCE.md) and [submit results](https://github.com/beforeword/protocol/issues/new). The [individual Internet-Draft](https://datatracker.ietf.org/doc/draft-shebetov-beforeword-protocol/) is a proposal. These runs establish neither international adoption nor independent replication.

**No word is exempt. Including beforeword.**
