# Reproducing a result

[Study material](../benchmark/) · [Recorded model outputs](../results/) · [Response counts](../results/comparison/responses.json) · [Previous results](waves/)

## Reading instruction 2.8 · 1,000 English tasks and 1,000 session paths

[Results](reading-28/) · [Instruction](reading-28/instruction-2.8.txt) · [Recount](reading-28/REPRODUCE.md) · [Core](../core/reading/) · [One-use instruction](reading-28/focus/)

## Reading instruction 2.7 · English · 1,000 tasks

[Study and transcripts](reading-27/) · [Instruction](reading-27/instruction-2.7.txt) · [HALT and RESUME](reading-27/operations/) · [Independent recount](reading-27/recount.py)

## Reading instruction 2.6 · English · 1,000 tasks

[Reading instruction 2.6](wave68/) · [Comparison with 2.5 and no supplied system message](wave68/RESULTS.md) · [First publication](wave68/freeze/) · [Raw responses](wave68/logs/) · [Action Gate](wave68/gate/)

A pair includes two separate requests with opposite target digits. Giving the same digit in both cannot pass a pair. Every word of the study, including the counter output and beforeword, stays within the same rule.

## Supplemental runs · 29 December 2026

[48 prompts · three conditions](comparison-48/) · [24 prompts · two conditions](questions-2026-12-29/) · [P23 and English decisions](hf-2026-12-29/)

Each supplement contains its own inputs, records, conditions and counters. The original benchmark and releases remain separately versioned.

## Complete release

[Zenodo · 2.0.0-rc.2](https://zenodo.org/records/25745761) · [DOI 10.5281/zenodo.25745761](https://doi.org/10.5281/zenodo.25745761)

The release includes [source at `9616600`](https://github.com/beforeword/protocol/tree/961660023c3912d03f1d8b7c0b5f0a6604c6185c), [data at `c5bc2b1`](https://huggingface.co/datasets/beforeword/protocol/tree/c5bc2b12cd5d8c5ce13c24bcba5fa89cbc9aba6b) and all four OSF attachments. For the exact revisions used in the study, follow the manifest below.

## Registered study

[Kirill Shebetov](https://orcid.org/0009-0001-6500-098X) registered the comparison **after** the analyses were complete. The [OSF registration](https://osf.io/y6v7m/) for 2.0.0-rc.2 has DOI [10.17605/OSF.IO/Y6V7M](https://doi.org/10.17605/OSF.IO/Y6V7M). The [bilingual plan](https://osf.io/download/6b33630c439ba44e718d82b3) and [edition index](https://osf.io/download/6b33630c439ba44e718d82b4) cover all [25 editions](../EDITIONS.md).

The [release manifest](https://osf.io/download/6b33630c439ba44e718d82b6) fixes the [GitHub source](https://github.com/beforeword/protocol/tree/6226fcbe9bc41b48f0c35191c623f79cfd4f84b3) and [Hugging Face files](https://huggingface.co/datasets/beforeword/protocol/tree/15735794950cee9a0dd988ccade2a772b0ed9540). To repeat the count, download [reproduce.py](https://osf.io/download/6b33630c439ba44e718d82b5) into an empty directory and run it there with Python 3.11 or later.

~~~sh
python3 reproduce.py
python3 reproduce.py --offline beforeword-2.0.0-rc.2
~~~

The first command downloads and verifies the files. The second reuses them offline. Both recount the `responses` track only, with 48 positions in each of 25 editions for two configurations (2,400 positions). Neither command queries a model.

## What the files record

**Bytes and coordinates.** Two implementations can agree on the exact input, every interval and the restored bytes. The [comparison](../conformance/) checks this contract. It assigns no reading to a sequence.

**Observable responses.** When the required output is empty, an explanation of silence fails. When one line is permitted, even a full stop added after that line can fail. The trials also permit a continuation and withdraw that permission again. Scoring uses the supplied terms and histories. A score cannot establish what happened inside a model.

**Responses without a target.** Each edition has 24 free replies and 24 dialogue turns on the `responses` track. Ten turns specify a target string. The remaining 38 positions have `expected: null`. The archive keeps their statuses and any returned text without a verdict. A written assessment is itself a record in learned words. This applies to every word of a prompt, a reply, the protocol and beforeword itself.

## Replication record

1. Record the Git tag, commit, tool versions and result of `python3 -I -B tools/verify.py`.
2. Select the [edition](../EDITIONS.md) and track before inspecting new replies. Save a copy of its manifest. Fix the model identifier, runtime, chat template, settings, completion rules and planned number of runs.
3. Use [the runner](../benchmark/README.md) for a separately authorized local run. Keep keys out of the prompt. Retain completed, empty, truncated, skipped and failed positions. Never substitute a retry for a failure without identifying it as another run.
4. Report each track, configuration, edition and run separately. Publish reproducible differences with a minimal example, including any change of prompt or rule. Report all exclusions. Keep raw responses private until cleared for release.
5. Compare each completed reply to its target as a decoded string. Preserve case, whitespace and Unicode distinctions. An empty target requires a completed empty reply. Exclude positions without a target from the match count and report them separately. Keep incomplete positions visible.

## Limits of the material

The [15,000-row index](../datasets/signs/) covers 15 locale labels. It includes 7,440 English positions. Width maps cannot recover which scalar occupied a cell. Exact source replay requires separately supplied bytes. The [test reports](waves/) use changing tests and inputs. They do not give a combined detection rate for the current kernel.

Repeated items, translations and related prompts share structure. The clarified paired-choice instruction followed inspection of the first runs. The public comparison is descriptive, with no hidden test set, independent replication claim or overall ranking. A result remains a written result. No exception is made for its label or for beforeword.
