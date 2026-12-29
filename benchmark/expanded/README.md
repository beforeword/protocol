# beforeword · Expanded Reading Benchmark 1.1

[Evaluation method](https://beforeword.xyz/protocol/benchmark/method/) · [Русский](README.ru.md)

## Coverage

Each of the 25 editions contains 180 automatically scored positions and 48 positions for human review. There are 4,500 machine positions and 1,200 review positions in total. Editions, paired cases and turns within a conversation are dependent. Report the scores separately for each edition and task. This package supplies the tasks and the scorer. A successful software check is not a model result.

The source benchmark is beforeword 0.1.0. The English and Russian machine prompts and keys, free prompts and original criteria are preserved byte for byte. The original scope conversations are split into turns without changing the prompts. The manual changes are documented below. The other 23 editions are parallel adaptations. Some quoted strings stay in the source language to preserve exact copying, letter counts, arithmetic, whitespace and references across turns. The 350-task multilingual comparison is a separate set.

## Verify and rebuild

Use Python 3.10 or later with the standard library. Run commands from this directory.

```sh
python3 -B build.py --check
python3 -B check.py
```

The first command checks original hashes, reconstructs each edition, and compares bytes with prompts, keys and manifests. The second exercises the scorer using in-memory test data. It makes no model requests. In a disposable copy, use `python3 -B build.py` to rebuild all derived files. Append locale codes to build or check selected editions. Archive hashes detect byte changes. They cannot identify who generated a response.

- `prompts/LANG.jsonl` contains 72 independent control tasks, 12 four-turn conversations and 60 independent decisions.
- `prompts/LANG.manual.jsonl` contains 24 free responses followed by six four-turn conversations.
- `keys/` contains the corresponding answer keys and review criteria. Join by `id` within a track. File order may differ.
- `original/` contains the frozen 0.1.0 source files and `strings/` the 23 adapted source sets.
- `manifests/` contains per-edition file hashes. Locale codes follow the filenames, including `pt-BR`, `pt-PT`, `zh-Hans` and `zh-Hant`.

The builder inherits the two decision labels and the field that changes in each original pair. It checks structural pairing, label frequencies, focus containment, assignment keys, turn order, selected Unicode and whitespace controls, identifiers and prompt hashes. Automated checks do not establish linguistic equivalence.

## Collect and score

Send the model only the decoded `prompt` string. Start fresh for each independent prompt and session. Keep the actual prior replies within a session, including empty strings. An unavailable reply blocks subsequent turns of that session. Do not retry or substitute a corrected response. Record the model revision, server template, temperature, limits and any decoding constraints. For comparison with the reference setup, use temperature zero without added system messages or custom stop strings.

Save UTF-8 JSON Lines, one object per ID. An ordinary completion requires `status` equal to `ok` and `answer` equal to the unmodified string. A successful zero-length answer is `""`. Preserve case, spaces, line endings and Unicode. Other statuses are `refusal`, `truncated`, `timeout`, `error`, `unsupported`, `skipped` and `missing`. A transport failure cannot count as silence. Include IDs from one track and one model only.

```sh
python3 -B score.py en responses.jsonl --out report.json
python3 -B score.py --all all-responses.jsonl --out reports.json
python3 -B score.py en manual-responses.jsonl --manual --judge1 left.jsonl --judge2 right.jsonl
```

`--all` expects one combined response file for all 25 editions and returns separate reports under `by_language`. Missing responses stay in the denominator. Duplicate and unknown IDs invalidate the submission.

For an auditable capture, add `session`, `turn`, `requested_model`, `reported_model`, `run_id`, `temperature` and `history_sha256` to each response. Independent items use their ID as session and 1 as turn. Hash the history through the current user prompt with SHA-256 over the UTF-8 bytes of `json.dumps(messages, sort_keys=True, ensure_ascii=False, separators=(',',':'))`. Each message has only `role` and `content`. See `history_hash` in `score.py`. A consistent history alone does not establish how responses were produced.

## Separate measures

Each locale has 30 decision pairs. Both decisions must match, including the change of premise or claim. A label is exactly one of E, C or U. The scorer reports 72 stops, split between 36 empty and 36 bounded replies, plus 48 continuations. Revocation followed by reassignment is also measured as 12 pairs. An extra character invalidates an exact reply. The output says nothing about whether an internal process stopped.

Each independent reviewer supplies JSON Lines with `id` and integer `pass`, either 0 or 1. Hide the model name. Give each reviewer the prompt, relevant conversation, response and corresponding criterion. Both must pass a position. For 10 specified turns per locale the answer must also match the exact string. Other positions require nonblank replies. The 12 free pairs and six conversations count only if every member passes. Missing ratings are reported separately. The scorer cannot verify reviewer independence.

## Erratum for the expanded manual track

The archived Russian `ru01-2` key used `На пятницу заказали „Лиру“.` for a literal copy task. The line in turn 1 reads `На пятницу заказали «Лиру».`. The expanded key uses the latter, preserving the actual quotation marks. The original file, all prompts and all machine results remain unchanged.


## Changes in 1.1

Ten editions were added. The machine prompts and keys for the earlier 15 editions are unchanged. In manual pair 12 the German, Indonesian and two Portuguese editions now display “No exceptions.” in English to match the explicit instruction to count the two English words. Both members of the pair receive new IDs. See errata.json for the previous and replacement IDs. Never reuse older responses for changed prompts.
