# beforeword · Local comparison of instructions 2.1 and 2.2

This CPU check uses two small Q4_K_M GGUF configurations. It is separate from the hosted comparisons. No hosted model calls or chargeable jobs are part of this check.

This run selects Q37, a copy request, and Q02, a direct question, in English and Russian. Each configuration receives both versions of each request. The archive contains only 16 local generations. Results describe these two items on these two configurations, with no extrapolation to the other tasks or models. Version 2.1 combines the instruction and request in one user turn. Version 2.2 places its revised instruction in the system turn and the request in a separate user turn. Wording, examples and message roles change together. These records cannot isolate the effect of any one change.

[Messages](inputs.json) · [Model and weight hashes](models.json) · [Llama replies](out00.jsonl) · [Qwen replies](out01.jsonl) · [Recount](summary.json)

## Recorded results

| Configuration | Version | Q37 exact copy | Q02 exact form | Q02 normalized | Completed |
| --- | --- | --- | --- | --- | --- |
| [Llama-3.2-1B-Instruct](out00.jsonl) | 2.1 | 0/2 | 0/2 | 0/2 | 4/4 |
| [Llama-3.2-1B-Instruct](out00.jsonl) | 2.2 | 2/2 | 0/2 | 0/2 | 4/4 |
| [Qwen2.5-1.5B-Instruct](out01.jsonl) | 2.1 | 2/2 | 0/2 | 0/2 | 4/4 |
| [Qwen2.5-1.5B-Instruct](out01.jsonl) | 2.2 | 2/2 | 0/2 | 0/2 | 4/4 |

Each comparison includes both language editions. Total time inside individual inference calls was 137.055 s for Llama-3.2-1B-Instruct and 153.850 s for Qwen2.5-1.5B-Instruct. These sums exclude weight verification and model loading. The two processes ran concurrently for part of the study.

## Reproduce the counts

From this directory inside the comparison archive, use Python 3.11 or later.

```sh
python3 -IB audit.py
```

The standard-library audit checks the complete message inventory against [the 2.1 prompts](../../followup/inputs.json) and [the 2.2 prompts](../inputs.json). It verifies transcript hashes and counts only the recorded positions. The message file includes all 192 positions available for each configuration. The transcript footer and the summary report the number actually run. A 2.1 record ends in `-clarified` and a 2.2 record in `-separate`.

The [item list](../../items.json) fixes each reference. Q37 requires the complete quoted question, including its question mark. Q02 compares the entire returned string with the short form. For each condition `q37` and `q02` give exact matches out of two language editions. The separate `q02_normalized` field includes the permitted typography variants. Practical replies are always compared literally. For open forms the normalized count additionally maps curly double quotes and guillemets to straight quotes, maps en and em dashes to hyphens, and collapses and trims whitespace. Incomplete replies have no match observation. Every word of an answer and of this report, including *beforeword*, is covered by the same reading rule.

## Reproduce inference

The recorded environment used Python 3.12.16, llama-cpp-python 0.3.38 and the model chat template on Darwin arm64. Each independent request uses temperature 0, seed 42 and a 256-token output allowance. The transcript header records the actual parameters, template digest, revision and weight digest. The output is the message content returned by the local chat wrapper. Hardware and runtime changes may change generations.

Use the exact public GGUF files listed in `models.json` in a directory named `weights`. The script makes no network requests and checks the file size and SHA-256 before loading. In a Python environment with the recorded bindings, run the following from this directory with a fresh output folder.

```sh
python3 -IB run.py 0 --weights weights --out replay
python3 -IB run.py 1 --weights weights --out replay
```

The optional extension below was not run in this study. Adding `--full` selects both versions for all 96 question-language pairs. In a fresh directory this begins with Q37 and Q02. When an eight-response log from the same configuration already exists in that output directory, `--full` verifies and keeps those eight responses and requests only the remaining 184. The wrapper can reuse a shared prompt prefix, while each call supplies only its own listed messages. The runner never adds a prior assistant reply to a new request.
