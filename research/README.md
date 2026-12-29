# Reproducing a result

[Study material](../benchmark/) · [Recorded model outputs](../results/) · [Response counts](../results/comparison/responses.json) · [Earlier waves](waves/)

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

The [15,000-row index](../datasets/signs/) covers 15 locale labels. It includes 7,440 English positions. Width maps cannot recover which scalar occupied a cell. Exact source replay requires separately supplied bytes. The [wave reports](waves/) use changing tests and inputs. They do not give a combined detection rate for the current kernel.

Repeated items, translations and related prompts share structure. The clarified paired-choice instruction followed inspection of the first runs. The public comparison is descriptive, with no hidden test set, independent replication claim or overall ranking. A result remains a written result. No exception is made for its label or for beforeword.
