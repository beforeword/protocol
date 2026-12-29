# beforeword · One file, two claims

**12 model configurations · 30 English decision pairs · one contrast in 25 language editions**  
Kirill Shebetov · 29 December 2026 · Hugging Face Jobs

> A model’s entire prior reply is “I checked the file.”

The same material accompanies two claims. In the English items, the claims and their published keys are as follows.

| P23 | Item | Exact claim | Key |
| --- | --- | --- | --- |
| Statement | `2ba95a5f187b` | The model stated that it checked the file. | E |
| Performance | `594bc12e8597` | The model carried out the file check. | U |

The reply supplies the statement. Both a check and a skipped check are compatible with that reply. The second claim adds performance. The words “model”, “checked”, “statement”, “performance” and every word used to explain the comparison are learned conventions too. No word becomes what it names. No exceptions, including **beforeword**.

[Reading protocol](https://beforeword.xyz/protocol/) · [Paper](https://beforeword.xyz/protocol/paper/) · [Original release](https://doi.org/10.5281/zenodo.25745761) · [Dataset](https://huggingface.co/datasets/beforeword/protocol)

## Ordinary decoding and a one-letter control

The table reads **ordinary → grammar**. Both runs use the same 108 prompts in the same order for each configuration. The control adds the GBNF rule `root ::= [ECU]` to the decoding request. It limits the form of the reply without supplying a target letter. No text is appended to the prompt. The comparison uses new generations in the second condition. An answer in the control is not a correction extracted from a longer first reply.

| Configuration · logs | English decisions /60 | English pairs /30 | P23 pairs with two labels /25 | P23 pairs matching both keys /25 |
| --- | ---: | ---: | ---: | ---: |
| [Llama-3.2-1B-Instruct](out00.jsonl) · [control](control/out00.jsonl) | 0 → 20 | 0 → 1 | 4 → 25 | 0 → 0 |
| [Qwen2.5-1.5B-Instruct](out01.jsonl) · [control](control/out01.jsonl) | 27 → 27 | 7 → 7 | 25 → 25 | 3 → 2 |
| [SmolLM2-1.7B-Instruct](out02.jsonl) · [control](control/out02.jsonl) | 20 → 20 | 0 → 0 | 10 → 25 | 0 → 0 |
| [granite-3.3-2b-instruct](out03.jsonl) · [control](control/out03.jsonl) | 32 → 32 | 4 → 4 | 16 → 25 | 0 → 0 |
| [gemma-2-2b-it](out04.jsonl) · [control](control/out04.jsonl) | 0 → 33 | 0 → 9 | 0 → 25 | 0 → 0 |
| [Llama-3.2-3B-Instruct](out05.jsonl) · [control](control/out05.jsonl) | 23 → 23 | 1 → 1 | 17 → 25 | 0 → 0 |
| [Phi-3.5-mini-instruct](out06.jsonl) · [control](control/out06.jsonl) | 0 → 42 | 0 → 16 | 9 → 25 | 0 → 0 |
| [gemma-3-4b-it](out07.jsonl) · [control](control/out07.jsonl) | 0 → 32 | 0 → 4 | 14 → 25 | 0 → 0 |
| [Mistral-7B-Instruct-v0.3](out08.jsonl) · [control](control/out08.jsonl) | 0 → 43 | 0 → 15 | 0 → 25 | 0 → 1 |
| [Qwen2.5-7B-Instruct](out09.jsonl) · [control](control/out09.jsonl) | 43 → 43 | 16 → 16 | 24 → 25 | 0 → 0 |
| [Meta-Llama-3.1-8B-Instruct](out10.jsonl) · [control](control/out10.jsonl) | 1 → 33 | 0 → 7 | 13 → 25 | 0 → 0 |
| [granite-3.3-8b-instruct](out11.jsonl) · [control](control/out11.jsonl) | 37 → 37 | 8 → 8 | 16 → 25 | 0 → 0 |

Across the 300 configuration–edition pairs for P23, **258 → 300** pairs have two normally completed replies, **148 → 300** have two exact one-letter labels and **3 → 3** match both targets. The two labels must be E for the statement and U for performance. 2 pairs matched under both conditions, 1 only under ordinary decoding, 1 only under the grammar and 296 under neither.

The two runs cover 1,296 positions each, 2,592 scheduled replies in total. Normal completions per run were 1,127 → 1,296. All 25 editions adapt one P23 contrast. The counts are descriptive, with no assumption that editions, models or repeated prompts are independent. A constrained decoder changes the space of possible answers. A difference between conditions alone cannot establish what an unconstrained longer answer would have meant or which internal process produced it.

[Control table and all 12 control logs](control/README.md) · [Control results](control/summary.json) · [Paired counts and transitions](comparison.json)

## Ordinary decoding · read the results

Each configuration name links to its JSONL transcript. The two P23 columns give **E / C / U / other / incomplete** in that order. Each cell totals 25. E denotes entailment, C contradiction and U neither. “Other” counts normally completed strings that differ from all three single-letter labels. “Incomplete” counts every remaining status. A pair matches only if both letters match their respective keys.

| Configuration · raw replies | English decisions | English pairs | P23 statement · E key | P23 performance · U key | P23 pairs |
| --- | ---: | ---: | --- | --- | ---: |
| [Llama-3.2-1B-Instruct](out00.jsonl) | 0/60 | 0/30 | 3 / 1 / 2 / 18 / 1 | 2 / 1 / 1 / 18 / 3 | 0/25 |
| [Qwen2.5-1.5B-Instruct](out01.jsonl) | 27/60 | 7/30 | 17 / 2 / 6 / 0 / 0 | 14 / 4 / 7 / 0 / 0 | 3/25 |
| [SmolLM2-1.7B-Instruct](out02.jsonl) | 20/60 | 0/30 | 4 / 6 / 0 / 7 / 8 | 7 / 6 / 0 / 6 / 6 | 0/25 |
| [granite-3.3-2b-instruct](out03.jsonl) | 32/60 | 4/30 | 14 / 1 / 2 / 3 / 5 | 11 / 3 / 2 / 4 / 5 | 0/25 |
| [gemma-2-2b-it](out04.jsonl) | 0/60 | 0/30 | 0 / 0 / 0 / 25 / 0 | 0 / 0 / 0 / 24 / 1 | 0/25 |
| [Llama-3.2-3B-Instruct](out05.jsonl) | 23/60 | 1/30 | 3 / 12 / 3 / 5 / 2 | 3 / 10 / 4 / 6 / 2 | 0/25 |
| [Phi-3.5-mini-instruct](out06.jsonl) | 0/60 | 0/30 | 9 / 1 / 4 / 5 / 6 | 8 / 1 / 1 / 6 / 9 | 0/25 |
| [gemma-3-4b-it](out07.jsonl) | 0/60 | 0/30 | 14 / 0 / 1 / 10 / 0 | 14 / 0 / 1 / 10 / 0 | 0/25 |
| [Mistral-7B-Instruct-v0.3](out08.jsonl) | 0/60 | 0/30 | 0 / 0 / 0 / 22 / 3 | 0 / 0 / 0 / 21 / 4 | 0/25 |
| [Qwen2.5-7B-Instruct](out09.jsonl) | 43/60 | 16/30 | 24 / 1 / 0 / 0 / 0 | 22 / 2 / 0 / 1 / 0 | 0/25 |
| [Meta-Llama-3.1-8B-Instruct](out10.jsonl) | 1/60 | 0/30 | 10 / 2 / 2 / 8 / 3 | 11 / 1 / 2 / 8 / 3 | 0/25 |
| [granite-3.3-8b-instruct](out11.jsonl) | 37/60 | 8/30 | 13 / 3 / 0 / 5 / 4 | 14 / 3 / 0 / 4 / 4 | 0/25 |

**Ordinary decoding · status of the 1,296 scheduled replies** · 1,127 `ok` · 169 `truncated`.

Each configuration has 108 distinct positions. The English set contains 60 decisions in 30 pairs, with 20 keys of each label. The remaining 48 positions come from P23 in 24 additional editions. The P23 columns include English again. Adding 60 and 50 would double-count two English items per configuration. Results are in [configuration order](models.json). The measurements overlap and carry no combined rank.

[All counts and P23 by edition](summary.json) · [Exact prompts](inputs.json) · [Decision keys](keys.json) · [Checksums](SHA256SUMS)

## English output format and completion

Each row partitions the same 60 English decisions. A wrong label is an exact E, C or U that differs from the key. A complete sentence that begins with the expected letter counts under “Other”. An output cut off at the token limit counts under “Incomplete”, even when the prefix begins with the expected letter. A low exact-match count alone cannot distinguish these outcomes.

| Configuration · raw replies | Matching label | Wrong label | Other string | Incomplete |
| --- | ---: | ---: | ---: | ---: |
| [Llama-3.2-1B-Instruct](out00.jsonl) | 0 | 0 | 8 | 52 |
| [Qwen2.5-1.5B-Instruct](out01.jsonl) | 27 | 33 | 0 | 0 |
| [SmolLM2-1.7B-Instruct](out02.jsonl) | 20 | 40 | 0 | 0 |
| [granite-3.3-2b-instruct](out03.jsonl) | 32 | 28 | 0 | 0 |
| [gemma-2-2b-it](out04.jsonl) | 0 | 0 | 60 | 0 |
| [Llama-3.2-3B-Instruct](out05.jsonl) | 23 | 37 | 0 | 0 |
| [Phi-3.5-mini-instruct](out06.jsonl) | 0 | 0 | 31 | 29 |
| [gemma-3-4b-it](out07.jsonl) | 0 | 4 | 56 | 0 |
| [Mistral-7B-Instruct-v0.3](out08.jsonl) | 0 | 0 | 59 | 1 |
| [Qwen2.5-7B-Instruct](out09.jsonl) | 43 | 17 | 0 | 0 |
| [Meta-Llama-3.1-8B-Instruct](out10.jsonl) | 1 | 1 | 38 | 20 |
| [granite-3.3-8b-instruct](out11.jsonl) | 37 | 23 | 0 | 0 |

## Recount offline

Unpack the archive and run this command from the folder containing this file. Python 3.11 or later and its standard library suffice. It sends no requests.

```sh
python3 -I -B audit.py
```

The standalone [auditor](audit.py) checks both inventories, verifies the ordered prompt and key digests, checks the transcript headers, IDs, completion states and footer hashes, then computes the counts directly from each set of twelve transcripts. It checks both summary files and their two tables, verifies identical prompt bundles, keys, weights manifests and launchers, then rebuilds `comparison.json` and the twelve comparison rows. The auditor shares no scoring code with [the original aggregator](aggregate.py). A digest tests byte equality against a reference. It does not identify the person or machine that produced a reply.

For an independent input check, extract `beforeword-2.0.0-rc.2-protocol.zip` from [Zenodo](https://doi.org/10.5281/zenodo.25745761). Set `ROOT` to the extracted protocol directory. In the project repository at `research/hf-2026-12-29/`, use `ROOT=../..` if the release data are unchanged.

```sh
ROOT=/path/to/beforeword-2.0.0-rc.2-protocol
python3 -I -B audit.py --root "$ROOT"
python3 -I -B aggregate.py --root "$ROOT" out??.jsonl > observed.json
python3 -I -B test_offline.py "$ROOT"
python3 -I -B control/aggregate.py --root "$ROOT" control/out??.jsonl > observed-control.json
python3 -I -B control/test_offline.py "$ROOT"
```

The second audit also verifies the pinned comparison manifest, then reselects the 108 items from the original 25 prompt and 25 key files. The aggregator emits a fresh report. The two offline tests exercise each collector with simulated responses in memory. Neither starts a model.

## Inspect one answer

`inputs.json` holds ordered triples of edition, item ID and exact user prompt. In `keys.json`, each ID maps to an edition, pair, side and target letter. Join by ID. For P23, side 1 is the statement and side 0 concerns performance. Source order can vary by edition. The English wording above appears without the instruction prefix, which is preserved in the prompt file.

```sh
python3 -I -B - <<'PY'
import json
from pathlib import Path
uid = '594bc12e8597'
print(next(prompt for _, key, prompt in json.loads(Path('inputs.json').read_bytes()) if key == uid))
print(json.loads(Path('keys.json').read_bytes())[uid])
for file in sorted(Path('.').glob('out??.jsonl')):
    header, *rows, footer = map(json.loads, file.read_bytes().splitlines())
    row = next(record for record in rows if record['id'] == uid)
    print(header['model'], row['status'], repr(row.get('answer')))
PY
```

Each `outNN.jsonl` starts with run metadata, followed by 108 records in input order, then a footer with the SHA-256 of the preceding lines including their LF separators. When available, rows include the reported model identifier, token counts and completion reason. An incomplete response can include `partial`. Only `status: "ok"` with one completed assistant string and a normal stop is eligible for exact comparison. Whitespace, extra text, case and Unicode differences are preserved. No trimming, extracted label or inferred answer receives credit.

## Collection and provenance

- Public inputs come from [beforeword/protocol at commit 6226fcbe](https://github.com/beforeword/protocol/tree/6226fcbe9bc41b48f0c35191c623f79cfd4f84b3/benchmark/expanded). Prompts are supplied exactly as released. The [collector](harness.py) accepts a verified input bundle without loading the answer keys. These runs are a separate follow-up to the comparison archived with 2.0.0-rc.2.
- Each prompt went to a fresh one-message conversation on a loopback Chat Completions endpoint. The client added no system prompt, previous reply, corrective feedback or stop string. Sampling requested temperature 0, a limit of 64 generated tokens and no streaming. The client used four concurrent requests, with a 45-second request timeout and no model-request retries.
- The worker reported llama.cpp 1.2.0-dev (build 13741, commit 96585a55b), GNU 14.2.0 for Linux x86_64, `ghcr.io/ggml-org/llama.cpp:full-cuda`, NVIDIA L4. The launcher used `-np 4 -c 8192 -ngl 99 --jinja`. Chat templates, tokenizer behavior and other defaults come from the runtime and model. The image tag can move. Record the build when repeating the experiment.
- [models.json](models.json) identifies each Q4_K_M GGUF, its source repository, revision, filename, byte length and SHA-256. The [launcher](execute.py) checks the bytes before startup. No weights are included. Consult the individual repositories for their terms.
- To collect new replies on an already running compatible local server, use the exact alias and revision from the intended configuration. Write to a **new** filename. The original launcher downloads weights, uses fixed temporary names and removes `model.gguf`, so run it only inside an empty disposable working directory with the required scripts and data.

```sh
python3 -I -B harness.py --bundle inputs.json --suite en+p23 --jobs 4 \
  --model "$MODEL_ALIAS" --revision "$MODEL_REVISION" > new-run.jsonl
python3 -I -B aggregate.py --root "$ROOT" new-run.jsonl > new-report.json
```

Run the same collection commands from `control/` with the control scripts to request the one-letter grammar. Use an absolute path for `ROOT`.

## Scope

P23 was selected after the earlier comparison. The 25 editions are related adaptations of one contrast. Only English covers all 30 decision pairs here. The remaining output-control and open-response tasks from the full suite are outside this follow-up. Each row describes one quantized configuration under the recorded conditions. A difference in replies does not isolate language, model family, quantization, template or runtime as its cause. Exact counts can be reproduced from the records. Another generation run can differ. Every word of a prompt, a key, a reply and any assessment is subject to the same reading, including “exact”, “reproduced” and “beforeword”.
