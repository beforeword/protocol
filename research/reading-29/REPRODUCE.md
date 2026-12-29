# Reading instruction 2.9 · Reproduction

No learned word becomes what it names. No exceptions. “Exact”, “comparison”, “correct”, this guide and beforeword are included.

## Start with a single path

Run these commands in this directory with Python 3.11+ and Node.js 22+. Recounting needs no external credentials or network.

```sh
python3 -IB replay.py Q0701
python3 -IB replay.py Q0801
python3 -IB replay.py G001 --model 2 --run 1 --mode core --path changed --probes
python3 -IB replay.py G001 --model 2 --run 1 --mode 2.9 --path changed
python3 -IB verify.py
python3 -IB ../../core/reading/check.py --study .
```

Choose any task Q0001–Q1000, group G001–G250 or model 0–3 in the order shown in [models.json](models.json). Modes are plain, 2.7, 2.8, 2.9 and core. Paths are same, changed, grant, quoted, renewed and spent. The replay reads recorded responses. The local host executes only its explicit commands. The optional probes show two more requests with a fixed, correct history. Each one is a separate call. Compare what was asked before interpreting a different answer.

## Recount and audit

The [public registration](https://github.com/beforeword/protocol/tree/9d947a213108a6ed318f795c363b502d618064be/research/reading-29) fixes the method and input digests. Run these commands on a disposable copy to rebuild the generated inputs and the reader's data file.

```sh
python3 -IB prepare.py
python3 -IB freeze.py
python3 -IB test_data29.py --prior
python3 -IB recount.py --out ./export
python3 -IB stats29.py ./export/reading-29.json --check
node replay.mjs ./export/reading-29.json
```

The locked input digest must be `5eedb1104575445f166524b6095cb1b9bfa9737e21c2d5b9dbe265c0cc256ae4`. The Python recount checks the current Core copy, English and transfer totals, the matched probes, and the historical transcripts. The JavaScript replay uses the actual external candidates a second time in independent host instances. No prior result is used as an external reply. The two implementations use strict UTF-8. SHA-256 digests check whether the bytes match. They do not establish authorship or sign the files.

## Generate new responses

This step uses GPU resources. Running it on rented equipment can incur charges. The published answers are already available without running it. In a fresh copy of this directory inside the ggml-org llama.cpp full CUDA container, with Python 3.12, curl, the server at /app/llama-server and nvidia-smi available, run one model per process.

```sh
python3 -B measure.py 2 1 > qwen-first.txt
```

The first number selects the model. The remaining numbers specify passes. Optionally give 1 2 3 for all three. Each model file must pass the pinned size and digest checks in weights.py. Compare the printed engine build to [jobs.json](jobs.json). An image tag may move. The logs record the actual build. The batches emit a compact payload and a hash. Use decode.blocks on the captured text to check the payloads before comparing them with the published files. Changing the batch schedule, hardware or engine can affect the resulting text even at temperature zero. A new run is a separate observation.

The diagnostic uses diag.json, which preserves the development candidate before the last wording edits. Do not regenerate it with the final instruction when reproducing that trial. The variant labels refer to that diagnostic only. The first 48 open groups of 2.8 are reused. The first Mistral job stopped during its grant batch. Its partial blocks are in pilot/interruptions. The four complete diagnostic tables refer to complete jobs, including a fresh Mistral diagnostic after transport repair. The latter carries no primary score.

## Optional review of open answers

The 600 older answer templates measure literal conformity only. To prepare a blinded reading of their open responses, run `python3 -IB review.py make review` in a private copy. Give each reader only their own file A.jsonl or B.jsonl and the rubric. Ask both to work independently before sharing the key. Fill the four entries in the ratings object with 1 for present, 0 for absent or NA when a criterion does not apply. Use the notes field for an example of the decision. Then run `python3 -IB review.py compare review`. It records disagreements without substituting a single consensus score. No human evaluation is counted here.
