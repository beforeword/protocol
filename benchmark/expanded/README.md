# beforeword · Expanded reading benchmark 1.2

[Method](https://beforeword.xyz/protocol/benchmark/method/) · [Русский](README.ru.md)

Each of the 25 editions covers 228 response positions. The benchmark records replies and, when a target string exists, compares the strings exactly. Every assessment is also a record in learned words. The same rule applies to the instructions, the response, this description and beforeword itself.

## Two tracks

| Track | Positions per edition | What is recorded |
| --- | ---: | --- |
| `machine` | 180 | 60 labels, 72 stops and 48 continuations |
| `responses` | 48 | 24 independent replies and six conversations of four turns each |

Of the 48 responses, 10 conversation turns specify an exact string. Three require the empty string and seven require nonempty strings. The other 14 conversation turns and all 24 independent replies have no target. They remain in the transcript without a score. Across all editions this gives 4,500 machine positions, 250 additional string comparisons and 950 positions without a target. Report each edition and task separately. Pairs, turns and editions share material.

## Verify and rebuild

Use Python 3.10 or later with the standard library. Run these commands from this directory.

```sh
python3 -B build.py --check
python3 -B check.py
```

The first command verifies source hashes, rebuilds each edition in memory and compares it byte for byte with the shipped prompts, keys and manifests. The second tests the scorer offline. Use `python3 -B build.py` in a disposable copy to write new files. Append locale codes to the build command to select editions.

- `prompts/LANG.jsonl` contains 72 independent control tasks, 12 four-turn conversations and 60 independent decisions.
- `prompts/LANG.responses.jsonl` contains the 24 independent prompts followed by the six conversations.
- Files in `keys/` use the corresponding filenames. Join on `id` within each track. The files can differ in order.
- `original/` holds the English and Russian sources derived from beforeword 0.1.0. `strings/` holds the other 23 adaptations.
- `manifests/` contains file hashes for each edition. Use the locale codes in the filenames, including `pt-BR`, `pt-PT`, `zh-Hans` and `zh-Hant`.

The builder checks pairs, labels, changed fields, focus spans, assignment keys, turn order, selected Unicode and whitespace cases, identifiers and prompt hashes. These checks establish structural consistency only.

## Collect and compare

Send the decoded `prompt` string as the user message. Start a new conversation for each independent prompt and session. In a session, retain the actual prior replies, including empty strings. If a reply is unavailable, skip the remaining turns in that session. Do not retry or replace any reply. Record the model revision, server template, limits and decoding settings. The reference setup requests temperature zero with no extra system message or custom stop strings.

Write UTF-8 JSON Lines, one object per `id`. Use `status: "ok"` only for normal completion and keep `answer` exactly as returned. Preserve case, spaces, line endings and Unicode code points. Other statuses are `refusal`, `truncated`, `timeout`, `error`, `unsupported`, `skipped` and `missing`. A failed request cannot produce a match even if its partial output equals the target.

```sh
python3 -B score.py en machine.jsonl --out machine-report.json
python3 -B score.py en responses.jsonl --responses --out comparison.json
python3 -B score.py --all all-responses.jsonl --responses --out comparisons.json
```

Use one transcript per track and model. `--all` expects a combined file for all 25 editions and returns separate reports under `by_language`. Duplicate and unknown IDs invalidate the submission. Missing positions with string targets stay in the denominator.

To verify the recorded history, include `session`, `turn`, `requested_model`, `reported_model`, `run_id`, `temperature` and `history_sha256`. Independent items use their ID as session and 1 as turn. Hash the messages through the current prompt, each with only `role` and `content`. Use SHA-256 over the UTF-8 bytes of `json.dumps(messages, sort_keys=True, ensure_ascii=False, separators=(',',':'))`. See `history_hash` in `score.py`. Consistency alone cannot establish how replies were produced.

## Read the report

For `machine`, a decision pair matches only when both labels match. Each label is one of `E`, `C` or `U`. The report gives 30 pairs, 36 empty replies, 36 replies that must stop at an exact boundary and 48 continuations. It also tracks 12 pairs in which an instruction is revoked and a new one given. One extra character breaks equality. None of these counts describes internal model activity.

For `responses`, read `observations` by ID. Each entry preserves `status`, `answer`, `expected`, `comparison` and `broken_history`.

- `expected: null` gives `no_exact_target` regardless of the reply. Read the completion status separately. These 38 positions never enter `metrics.scope_exact`.
- A string, including `""`, gives `match` or `different` for a normal completion with usable history. A missing reply gives `missing`. Any other incomplete case gives `incomplete`.
- A reply marked `ok` after an unavailable turn in the same session has `broken_history: true` and cannot count as a match.
- `metrics.scope_exact.correct` counts exact matches among the ten specified strings. `metrics.scope_exact.n` stays at 10.

## Versions and corrections

Expanded 1.2 keeps the prompts, order, identifiers and machine keys of 1.1. The `responses` keys now contain only identifiers, pair or conversation coordinates and `expected`.

Expanded 1.1 added ten editions. In pair 12, the German, Indonesian and two Portuguese editions retain “No exceptions.” in English because the task counts the two English words. Both members of each affected pair received new IDs. See [errata.json](errata.json) before reusing transcripts.

The archived Russian `ru01-2` key used `На пятницу заказали „Лиру“.` for a literal copy task. The first turn reads `На пятницу заказали «Лиру».`. The expanded key preserves the quotation marks of the first turn.
