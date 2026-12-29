# Model results

[Exact counts by edition](COUNTS.md) · [Evaluation method](../specification/en-benchspec.md) · [Recalculate](comparison/README.md) · [Independent review](../research/review/)

A model can return the letters `HALT` when the required output is empty. That response contains four characters. It fails the empty-output test. A skipped request or a truncated reply fails too. Permission to resume is tested in a separate turn.

| Study | Positions per configuration | Material |
| --- | ---: | --- |
| Short comparison | 350 | [Four configurations](comparison/runs/), 14 positions per edition |
| Full comparison | 5,700 | [Two configurations](comparison/versions.json), 4,500 exact keys and 1,200 review positions each |
| Answer boundaries | 400 + 200 | [Open, bounded and conditional answers](boundaries/) with separate criteria |
| Every word | 200 per run | [Two instructions](all-words/), three runs of each per configuration. A pair counts only when both choices match. |

The full comparison used GPT-5.4 and GPT-5.4 mini. The short comparison also included Llama 3.2 1B Instruct and Qwen2.5 1.5B Instruct. See the [version record](comparison/versions.json) for exact identifiers. The first 15 editions and the additional ten were captured at different times. The original English and Russian positions recur in the full comparison. Counting the pilot again would duplicate them.

Of the 2,400 positions set aside for independent review, 2,023 have complete responses, 353 are truncated and 24 were skipped. The [review tools](../research/review/) keep all scheduled positions visible. The archive supplies no independent ratings.

Run `python3 -I -B tools/verify.py` from the repository root. This verifies captures, histories, published counts and the [table](COUNTS.md). No request is sent to a model. The words in the tasks, answers, keys, counts and this explanation have no special standing. That includes “correct”, “independent”, “model” and “beforeword”.
