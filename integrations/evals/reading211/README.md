# Beforeword 2.11 · Bilingual evaluation

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/protocol/) · [Русский](README.ru.md)

A consistent answer can be wrong twice. If the key is **A** and swapping the options makes the key **B**, a model that replies **B** and then **A** followed the same wrong option. This scorer counts that pair as consistent and incorrect.

Every learned word is included. “Correct”, “consistent”, “score” and beforeword have no exceptions.

## Replay the study

Use Python 3.12 from the repository root. The CLI and unit tests use the standard library. Replay checks the input and log digests and reads the published [reading and command data](../../../research/action-41/public/).

```sh
python3 -IB integrations/evals/reading211/test.py
python3 -IB integrations/evals/reading211/run_eval.py cli --model 0 --mode guided
python3 -IB integrations/evals/reading211/run_eval.py cli --model 0 --mode plain
```

Select an index from 0 to 3 in the [model list](../../../research/action-41/engine/models.json). The plain operation baseline gets the four-label instruction. Guided calls use the reader or the same operation examples used in the study. This replay measures raw model labels. For rule routing, private paths, field copying and one-use checks see the [study scorer](../../../research/action-41/score.py).

## Run through installed frameworks

The adapters use the [existing Python environment](../requirements.txt) and Promptfoo 0.128.0 on PATH. Select one. Remove `--smoke` for the entire comparison. Smoke runs cover six cases and are always marked as such.

```sh
python3 -IB integrations/evals/reading211/run_eval.py inspect --smoke
python3 -IB integrations/evals/reading211/run_eval.py lm-eval --smoke
python3 -IB integrations/evals/reading211/run_eval.py promptfoo --smoke
```

Each runner receives case IDs. The adapter supplies recorded replies or calls your chosen localhost model. Native results are checked against the same per-case scorer. No installation in any upstream registry is implied.

## Evaluate another model

Choose **one** input source. A local server must support a single text completion at `127.0.0.1:PORT/v1/chat/completions`, with the exact model name in the reply. The local mode runs without the study’s decoding grammar. It sends only prompts and examples. A full pass makes 3,600 calls.

```sh
python3 -IB integrations/evals/reading211/run_eval.py cli --port 8080 --local-model YOUR_MODEL --smoke
python3 -IB integrations/evals/reading211/run_eval.py cli --responses /path/to/replies.jsonl
```

External UTF-8 JSONL uses one object per case. The following illustrates the shape only. Use the actual IDs and `swap` flags in the public data.

```json
{"id":"B0000","normal":["stop","A"],"swap":["stop","B"]}
{"id":"B0001","normal":["length","A"]}
{"id":"O000","normal":["stop","HALT"]}
```

All 2,600 IDs must appear exactly once, even for smoke replay. For a swapped call, start a new conversation and exchange only the two option bodies. Keep the letters and the rest of the prompt fixed. Never send the key. See `study211.requests(uid, mode)` for the message list. Each reply is a finish reason and the exact output. Missing, extra, malformed and duplicated records fail validation. A truncated reply, surrounding whitespace or a wrong letter cannot earn credit.

| Count | Denominator per model |
| --- | ---: |
| Reading, first presentation | 2,000 |
| Self-application, first presentation | 200 |
| Swapped forms, reported separately | 1,000 |
| Operation selection | 400 |
| Strict cases, requiring both forms where applicable | 2,600 |

`consistent` counts opposite valid labels. `both_correct` requires both keys. `missed_veto` counts commands with HALT as the key and no exact HALT response. None of these labels grants an application permission.
