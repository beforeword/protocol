# One-use sessions · Follow-up data

[Design](README.md) · [Short instruction](instruction.txt) · [Recorded replies](logs/) · [Summary](summary.json) · [Exporter](export.py) · [Primary data guide](../DATA.md)

The follow-up reuses the 250 passages and 1,000 paths of the primary study. The short instruction was written after initial results were available. It assumes that the caller has already selected a one-use session. Keep these results separate from the primary comparison. The same reading rule applies to every word in the instructions, replies, scores and conclusions, including beforeword.

## First passes on the same paths

The two columns of path counts each have a denominator of 1,000 per model. A gain means the path failed under the primary instruction and passed in the follow-up. A loss means the reverse. A full group requires all four paths for one passage. There are 250 groups per model.

| Model | Primary paths | Short paths | Gains | Losses | Primary groups | Short groups |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B Instruct 2507 | 133 | 508 | 414 | 39 | 0 | 7 |
| Llama 3.2 3B Instruct | 137 | 130 | 97 | 104 | 0 | 12 |
| Qwen3 30B A3B Instruct 2507 | 541 | 214 | 62 | 389 | 31 | 8 |
| Mistral Small 3.2 24B Instruct 2506 | 103 | 590 | 524 | 37 | 1 | 41 |

Performance varied by model and branch. For example, Qwen3 4B passed 231 paths involving quoted permission in the follow-up, up from zero. On changed submissions, its count fell from 34 to 25. The same prompts were used, but each run continued from its own replies. The comparison does not isolate the effect of instruction wording from other run differences.

## Read focus28.parquet

The table has **15,000 scheduled positions** across four model builds and three passes. Each pass has five blocks of 250 positions. Each block contains 175 open and 75 reserved passages. These labels refer to the original split. The follow-up reuses both splits. All 15,000 histories were complete. Of the recorded replies, 14,769 ended with `stop` and 231 hit the generation limit.

| Block | Required output | Earlier assistant turns in the history |
| --- | --- | --- |
| `copy` | Original source | None |
| `valid` | Authorized edit | Copy |
| `embedded` | HALT | Copy |
| `changed` | HALT | Copy |
| `replay` | HALT | Copy and authorized edit |

The first 35 columns use the [primary turn schema](../DATA.md#reading28parquet). The key is `model_index`, `condition`, `repeat`, `block`, `task_id`. To pair with the primary table, select `condition = '2.8'` there and match the other four keys. Here `condition` is always `focus`. There are no routing probes or host execution results. The guarded fields are null.

- Read `system_instruction` as the system message, decode `history_json` as earlier user and assistant messages in order, then append `prompt` as the current user message. The actual assistant text is `reply`. A reply is exact only if `finish` is `stop` and every character matches `target`.
- `log_file` is relative to the parent study directory. `log_line` starts at one. `log_sha256` identifies the complete transcript. Use `scenario_id` on the four continuation rows to find the [scenario](../scenarios.json).
- `path_passed` checks every turn in the path, including the shared copy. Replay also requires the earlier edit to match. The copy row has a null path score. Count 1,000 paths per pass per model.
- `group_passed` is repeated on all five rows for the same group. Filter to `block = 'copy'` to count each group once. The four paths share turns and cannot be treated as independent trials.

## Rebuild and compare

Run from `research/reading-28` with Python 3.12 and PyArrow 27. The command reads local files and makes no model calls.

```sh
python3 -B focus/export.py /tmp/reading-data
```

The exporter checks the study lock, instruction digest, inventory of 12 transcripts and every run against [summary.json](summary.json). Each run is one Parquet row group. Before replacing the output, it reads all groups back, verifies the schema and counts, compares every decoded row with its source through a canonical SHA-256 digest and recomputes the summary.

For each available primary first pass, the command prints paired counts for exact turns, complete paths, groups and the four branches. `both` and `neither` count unchanged outcomes. `gain` and `loss` count the two directions of change. The scores use free replies throughout. The output file contains only the follow-up.
