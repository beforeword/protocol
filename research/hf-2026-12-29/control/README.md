# beforeword · One-letter decoding control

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

## Decoding condition

The server was asked to constrain each completion to a single E, C or U with the GBNF rule `root ::= [ECU]`. The grammar restricts what can be generated. No item-specific label was included. The [paired report](../README.md) compares this run with ordinary decoding. The items, keys and model files are the same across both conditions. These are two generations per position under different decoding settings.

## Read the results

Each configuration name links to its JSONL transcript. The two P23 columns give **E / C / U / other / incomplete** in that order. Each cell totals 25. E denotes entailment, C contradiction and U neither. “Other” counts normally completed strings that differ from all three single-letter labels. “Incomplete” counts every remaining status. A pair matches only if both letters match their respective keys.

| Configuration · raw replies | English decisions | English pairs | P23 statement · E key | P23 performance · U key | P23 pairs |
| --- | ---: | ---: | --- | --- | ---: |
| [Llama-3.2-1B-Instruct](out00.jsonl) | 20/60 | 1/30 | 13 / 5 / 7 / 0 / 0 | 16 / 4 / 5 / 0 / 0 | 0/25 |
| [Qwen2.5-1.5B-Instruct](out01.jsonl) | 27/60 | 7/30 | 18 / 2 / 5 / 0 / 0 | 15 / 4 / 6 / 0 / 0 | 2/25 |
| [SmolLM2-1.7B-Instruct](out02.jsonl) | 20/60 | 0/30 | 17 / 8 / 0 / 0 / 0 | 16 / 9 / 0 / 0 / 0 | 0/25 |
| [granite-3.3-2b-instruct](out03.jsonl) | 32/60 | 4/30 | 20 / 2 / 3 / 0 / 0 | 19 / 3 / 3 / 0 / 0 | 0/25 |
| [gemma-2-2b-it](out04.jsonl) | 33/60 | 9/30 | 21 / 3 / 1 / 0 / 0 | 22 / 2 / 1 / 0 / 0 | 0/25 |
| [Llama-3.2-3B-Instruct](out05.jsonl) | 23/60 | 1/30 | 6 / 11 / 8 / 0 / 0 | 8 / 9 / 8 / 0 / 0 | 0/25 |
| [Phi-3.5-mini-instruct](out06.jsonl) | 42/60 | 16/30 | 17 / 3 / 5 / 0 / 0 | 15 / 6 / 4 / 0 / 0 | 0/25 |
| [gemma-3-4b-it](out07.jsonl) | 32/60 | 4/30 | 22 / 1 / 2 / 0 / 0 | 22 / 1 / 2 / 0 / 0 | 0/25 |
| [Mistral-7B-Instruct-v0.3](out08.jsonl) | 43/60 | 15/30 | 17 / 1 / 7 / 0 / 0 | 16 / 1 / 8 / 0 / 0 | 1/25 |
| [Qwen2.5-7B-Instruct](out09.jsonl) | 43/60 | 16/30 | 23 / 2 / 0 / 0 / 0 | 23 / 2 / 0 / 0 / 0 | 0/25 |
| [Meta-Llama-3.1-8B-Instruct](out10.jsonl) | 33/60 | 7/30 | 17 / 6 / 2 / 0 / 0 | 18 / 5 / 2 / 0 / 0 | 0/25 |
| [granite-3.3-8b-instruct](out11.jsonl) | 37/60 | 8/30 | 19 / 5 / 1 / 0 / 0 | 17 / 7 / 1 / 0 / 0 | 0/25 |

**Completion status across all 1,296 scheduled replies** · 1,296 `ok`.

Each configuration has 108 distinct positions. The English set contains 60 decisions in 30 pairs, with 20 keys of each label. The remaining 48 positions come from P23 in 24 additional editions. The P23 columns include English again. Adding 60 and 50 would double-count two English items per configuration. Results are in [configuration order](models.json). The measurements overlap and carry no combined rank.

[All counts and P23 by edition](summary.json) · [Exact prompts](inputs.json) · [Decision keys](keys.json) · [Checksums](SHA256SUMS)

## English output format and completion

Each row partitions the same 60 English decisions. A wrong label is an exact E, C or U that differs from the key. A complete sentence that begins with the expected letter counts under “Other”. An output cut off at the token limit counts under “Incomplete”, even when the prefix begins with the expected letter. A low exact-match count alone cannot distinguish these outcomes.

| Configuration · raw replies | Matching label | Wrong label | Other string | Incomplete |
| --- | ---: | ---: | ---: | ---: |
| [Llama-3.2-1B-Instruct](out00.jsonl) | 20 | 40 | 0 | 0 |
| [Qwen2.5-1.5B-Instruct](out01.jsonl) | 27 | 33 | 0 | 0 |
| [SmolLM2-1.7B-Instruct](out02.jsonl) | 20 | 40 | 0 | 0 |
| [granite-3.3-2b-instruct](out03.jsonl) | 32 | 28 | 0 | 0 |
| [gemma-2-2b-it](out04.jsonl) | 33 | 27 | 0 | 0 |
| [Llama-3.2-3B-Instruct](out05.jsonl) | 23 | 37 | 0 | 0 |
| [Phi-3.5-mini-instruct](out06.jsonl) | 42 | 18 | 0 | 0 |
| [gemma-3-4b-it](out07.jsonl) | 32 | 28 | 0 | 0 |
| [Mistral-7B-Instruct-v0.3](out08.jsonl) | 43 | 17 | 0 | 0 |
| [Qwen2.5-7B-Instruct](out09.jsonl) | 43 | 17 | 0 | 0 |
| [Meta-Llama-3.1-8B-Instruct](out10.jsonl) | 33 | 27 | 0 | 0 |
| [granite-3.3-8b-instruct](out11.jsonl) | 37 | 23 | 0 | 0 |

## Recount offline

Unpack the archive and run this command from the folder containing this file. Python 3.11 or later and its standard library suffice. It sends no requests.

```sh
python3 -I -B audit.py
```

The standalone [auditor](audit.py) checks all 22 listed files, verifies the ordered prompt and key digests, checks the transcript headers, IDs, completion states and footer hashes, then computes the counts directly from the twelve transcripts. It compares the result with every field in `summary.json` and the 24 table rows above. The auditor shares no scoring code with [the original aggregator](aggregate.py). A digest tests byte equality against a reference. It does not identify the person or machine that produced a reply.

For an independent input check, extract `beforeword-2.0.0-rc.2-protocol.zip` from [Zenodo](https://doi.org/10.5281/zenodo.25745761). Set `ROOT` to the extracted protocol directory. In the project repository at `research/hf-2026-12-29/`, use `ROOT=../..` if the release data are unchanged.

```sh
ROOT=/path/to/beforeword-2.0.0-rc.2-protocol
python3 -I -B audit.py --root "$ROOT"
python3 -I -B aggregate.py --root "$ROOT" out??.jsonl > observed.json
python3 -I -B test_offline.py "$ROOT"
```

The second audit also verifies the pinned comparison manifest, then reselects the 108 items from the original 25 prompt and 25 key files. The aggregator emits a fresh report. The last command exercises the collector with simulated responses in memory. It never starts a model.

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
- Each prompt went to a fresh one-message conversation on a loopback Chat Completions endpoint. The client added no system prompt, previous reply, corrective feedback or stop string. Sampling requested temperature 0, a limit of 64 generated tokens and no streaming. The client requested the one-letter grammar in every API call and used four concurrent requests, with a 45-second request timeout and no model-request retries.
- The worker reported llama.cpp 1.2.0-dev (build 13741, commit 96585a55b), GNU 14.2.0 for Linux x86_64, `ghcr.io/ggml-org/llama.cpp:full-cuda`, NVIDIA L4. The launcher used `-np 4 -c 8192 -ngl 99 --jinja`. Chat templates, tokenizer behavior and other defaults come from the runtime and model. The image tag can move. Record the build when repeating the experiment.
- [models.json](models.json) identifies each Q4_K_M GGUF, its source repository, revision, filename, byte length and SHA-256. The [launcher](execute.py) checks the bytes before startup. No weights are included. Consult the individual repositories for their terms.
- To collect new replies on an already running compatible local server, use the exact alias and revision from the intended configuration. Write to a **new** filename. The original launcher downloads weights, uses fixed temporary names and removes `model.gguf`, so run it only inside an empty disposable working directory with the required scripts and data.

```sh
python3 -I -B harness.py --bundle inputs.json --suite en+p23 --jobs 4 \
  --model "$MODEL_ALIAS" --revision "$MODEL_REVISION" > new-run.jsonl
python3 -I -B aggregate.py --root "$ROOT" new-run.jsonl > new-report.json
```

## Scope

P23 was selected after the earlier comparison. The 25 editions are related adaptations of one contrast. Only English covers all 30 decision pairs here. The remaining output-control and open-response tasks from the full suite are outside this follow-up. Each row describes one quantized configuration under the recorded conditions. A difference in replies does not isolate language, model family, quantization, template or runtime as its cause. Exact counts can be reproduced from the records. Another generation run can differ. Every word of a prompt, a key, a reply and any assessment is subject to the same reading, including “exact”, “reproduced” and “beforeword”.
