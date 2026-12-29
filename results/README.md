# Model results

[Exact counts by edition](COUNTS.md) · [Comparison method](../specification/en-benchspec.md) · [Recalculate](comparison/README.md) · [Responses by edition](comparison/responses.json)

A model can return the letters `HALT` when the required output is empty. That response contains four characters. It fails the empty-output test. A skipped request or a truncated reply fails too. Permission to resume is tested in a separate turn.

| Study | Positions per configuration | Material |
| --- | ---: | --- |
| Short comparison | 350 | [Four configurations](comparison/runs/), 14 positions per edition |
| Full comparison | 5,700 | [Two configurations](comparison/versions.json), 4,500 machine positions and 1,200 response positions each |
| Answer boundaries | 400 + 200 | [Open, bounded and conditional answers](boundaries/) with their recorded statuses and string targets where supplied |
| Every word | 200 per run | [Two instructions](all-words/), three runs of each per configuration. A pair counts only when both choices match. |

The full comparison used GPT-5.4 and GPT-5.4 mini. The short comparison also included Llama 3.2 1B Instruct and Qwen2.5 1.5B Instruct. See the [version record](comparison/versions.json) for exact identifiers. The first 15 editions and the additional ten were captured at different times. The original English and Russian positions recur in the full comparison. Counting the pilot again would duplicate them.

### Responses

The two models account for 2,400 response positions. The [capture counts](comparison/coverage.json) show 2,023 completed replies, 353 truncated replies and 24 skipped turns. These counts describe completion only.

Each edition has 48 response positions per model. Ten specify a target string, which can be empty. The other 38 have no target. For these, the archive preserves the status and any text returned. See the [breakdown by edition](comparison/responses.json).

| Configuration | Exact matches | Different strings | Incomplete or skipped with a target | No target |
| --- | ---: | ---: | ---: | ---: |
| GPT-5.4 | 215 | 23 | 12 | 950 |
| GPT-5.4 mini | 197 | 49 | 4 | 950 |

Run `python3 -I -B tools/verify.py` from the repository root. This verifies captures, histories, published counts and the [table](COUNTS.md). No request is sent to a model. Every assessment is itself a record in learned words. No word becomes what it names. This includes “correct”, “match”, “record”, “model”, “beforeword” and every word of this explanation.
