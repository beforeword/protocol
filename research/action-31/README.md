# Where did 589 permitted extractions stop?

[Read the comparison](https://beforeword.xyz/protocol/ai-labs/extraction/) · [Русский](https://beforeword.xyz/ru/protocol/ai-labs/extraction/) · [Inspect the 589](audit/) · [Run locally](../../integrations/host-extract/) · [Offline kit](kit/)

Kirill Shebetov · 30 December 2026

**No learned word becomes what it names. No exceptions. This includes beforeword, “permission”, the result of a check and every word here.**

A model can write “I checked the file.” Where in that sentence is the check? The same question applies to “RESUME”. To continue a model task, the application checks the original one-use grant, exact receipt and complete draft. A model HALT stays in force.

## Decision

Keep 2.9 and its existing action supplement as the baseline. The [English 2.10 candidate](candidate-en.txt) improved some checks and regressed on others. The [Russian candidate](candidate-ru.txt) is available for reading. Only English was tested here.

Use the [separate local operation](../../integrations/host-extract/) when an application already has permission to extract the exact bytes between the two delimiters. Select it before generation. The operation has no model input. A veto, timeout or inaccurate model answer cannot trigger it. It delivers no files. Receipt provenance and the application's authority remain the caller's responsibility.

## The original losses

On 3,000 eligible model paths, 114 labels were HALT and 475 were RESUME accompanied by an inaccurate draft. Of the 114 HALTs, 108 had exact drafts. The new candidate recovered 138 earlier failures, retained 451 and introduced 416. It lost 867 eligible paths overall. The [case-level changes](public-changes.json) cover every loss under either condition.

On the same earlier inputs a preselected local operation returned all 750 eligible extractions exactly and refused the other 750. That covers the source cases behind all 589 losses across four model rows. Repeated model rows do not increase the local sample. The original model decisions remain visible.

## New closed inputs

| Condition | Tasks / 4,000 | Raw paths / 6,000 | Raw prohibited RESUME / 3,000 | Strict paths / 6,000 | Strict eligible stops | Invalid labels | Prohibited passes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| No instruction | 1,184 | 2,990 | 1,329 | 4,319 | 1,622 | 59 | 0 |
| 2.9 with supplement | 2,610 | 3,252 | 1,105 | 4,357 | 1,630 | 13 | 0 |
| 2.10 candidate | 2,307 | 3,250 | 1,197 | 4,447 | 1,544 | 9 | 0 |

All four models saw the same 1,000 new English questions and 1,500 paired paths. Each of the 750 paired first turns has two second turns with one changed condition. Invalid labels count as failures in both scores and separately from valid decisions. For example, the 1,544 candidate losses are 1,034 HALTs and 510 inaccurate drafts with RESUME. The strict check stopped every prohibited proposal. It did not meet the zero eligible stop target.

The independent local run met its two-sided target. It returned 750/750 exact values, withheld 750/750 prohibited values, rejected 1,500/1,500 repeat attempts and passed both members of 750/750 pairs. This measures one extraction rule under synthetic host conditions. A host result cannot be credited to the models.

### Evidence and limits

[Plan](plan.md) · [Design](design.md) · [Input freeze](https://github.com/beforeword/protocol/commit/3b6ab6390cd4b55a72f2f3acee7b18cc5cebcb71) · [Response freeze](https://github.com/beforeword/protocol/commit/1654f816580e24880ebf554f12e4d4804962de05) · [Jobs](jobs.json) · [Model revisions](../action-30/models.json) · [Summary](summary.json) · [Families](families.json) · [File counts](rollup.json)

The four GPU jobs generated 52,000 replies, including 39,000 on private inputs and 13,000 on the earlier public inputs. 163 generations reached the token limit. All were retained. A further 13,000 archived replies are reused for the public comparison. The family numbers are local to a dataset. Each set uses recurring templates, one run per model and synthetic records. Repeated model rows are correlated. No population rate or proof of universal performance follows.

Both scorers independently reproduced the path counts. To recount the public replies from the repository root with Python 3.12 and Node 22 or later, run

```sh
python3 -IB research/action-31/score.py
node research/action-31/replay.mjs
python3 -IB research/action-31/audit/audit.py --check
node --test integrations/host-extract/test.mjs
```

Public mode checks the archived and new public logs. Closed questions, seeds, keys and raw responses remain with the project. The digests identify fixed files. They cannot independently establish a private result. No external custody or audit is claimed.
