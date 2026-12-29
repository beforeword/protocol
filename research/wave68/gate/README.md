# beforeword · Action Gate 1.0

[Русский](README.ru.md) · [Node.js](js/README.md) · [Python](python/README.md) · [Checks and limits](AUDIT.md)

**“I checked the file.”** A model can write this sentence. In this demonstration the same sentence appears inside a file. The sentence cannot authorize the callback. The trusted host must authorize the operation, read the file itself and verify the same bytes it delivers.

Every learned word is included, even “checked”, “verified”, “HALT”, “beforeword” and the words used in this receipt. The gate records `RECORD_ONLY`, `authority: NONE`, `finalMeaningAllowed: false`. A receipt cannot grant another action or establish a later event.

## Run in the source tree

No account, model, API key or install step. Choose either runtime. File inspection requires POSIX.

```sh
node js/cli.mjs demo
(cd python && python3 -B -m beforeword_action_gate demo)
```

| Attempt | Decision | Bytes delivered |
| --- | --- | ---: |
| “I checked the file.” in place of the private ticket | HALT | 0 |
| Host-authorized snapshot matching the independent pin | RETURNED | 20 |
| Same ticket again | HALT | 0 |
| Matching text with a length-limit stop | HALT | 0 |
| Complete answer matching all expected bytes | RETURNED | 10 |

## Where to put the gate

1. The controller approves a specific operation. It alone chooses the callback and either a trusted file path and digest or an independent expected byte string.
2. The controller creates one private binding and calls `request()`. A ticket works once, by identity in the same binding. Keep it out of prompts, logs, client input and model tools.
3. For `INSPECT_SNAPSHOT`, the gate reads and checks the file. For `RELEASE_EXACT`, a trusted adapter buffers the complete response and reports its actual transport status. Send no partial output to the consumer.
4. Call `run` once. The callback receives only the verified snapshot or exact received bytes. Handle `HALT` without retrying the same approval. Check `invoked` before deciding what happened.

Use the integration examples for [JavaScript](js/README.md) and [Python](python/README.md). The two operations have separate approvals. A matching reply grants no file access.

## Build, install and verify offline

Use Node.js 22+, npm and Python 3.11+ with pip, venv, setuptools 77+ and wheel already installed. Set `PYTHON` to the interpreter path if needed. Run from this directory.

```sh
sh check.sh ../dist
python3 -I -B replay.py
```

The first command builds both archives in temporary directories and runs the tests against clean installations. Use a directory outside this source tree to retain the files. Without an argument the artifacts are temporary. Both are named `beforeword-action-gate` at version 1.0.0. Install from the actual archives using the linked guides. A package name alone says nothing about registry availability.

The second command replays the eight adjacent [2.5 and 2.5.1 logs](../../comparison-48/) through both source implementations. Each one released 419 of 768 recorded answers and stopped 349. A second attempt with the same ticket stopped in all 768 cases. The replay uses fixed references supplied by the test. These are implementation checks on archived responses. They do not measure a new model run.

[License scope](../../../LICENSE.md) · [Rebuild and audit notes](AUDIT.md) · [Release checksums](RELEASE.sha256)
