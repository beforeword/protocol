# Beforeword · one-use decision kit

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · [Русский](README.ru.md)

Try ten small changes to the same synthetic request. A single space outside the brackets can stop a release. The Node and Python demos use the same cases, with no model calls, downloads or external delivery.

No learned word becomes what it names. No exceptions. This includes “permission”, “receipt”, “exact”, HALT, RESUME, RELEASE, beforeword and all the words on this page.

## Start offline

Run from the unpacked `beforeword-decision` folder. The first command needs only Node.js 22+ and the included WebAssembly module. The second also requires Python 3.11+ and checks the included SHA-256 list, the Node demo, decision tests and WebAssembly tests.

```sh
node research/action-32/kit/demo.mjs
python3 -IB research/action-32/kit/verify.py
```

For the persistent Python host, use Python 3.11+, SQLite 3.37+ on local POSIX storage and Wasmtime 51.0.0. Python, Node and platform-specific Wasmtime wheels are external prerequisites. To install offline, supply the path to a folder containing a compatible wheel in `WHEELS`. Skip the installation line if the dependency is already available. The full verification also requires Node.

```sh
python3 -m pip install --no-index --find-links "$WHEELS" wasmtime==51.0.0
python3 -IB integrations/decision/python/demo.py
python3 -IB research/action-32/kit/verify.py --wasmtime
```

Both demos return ten records. Look at `result.step`, `result.reason` and `replay`. Only the final example releases the exact text `beforeword`. All second attempts stop. The demos change one condition at a time. Tests include cancellation, altered identifiers, Unicode, parallel attempts and simulated failures.

| Input change | First reason |
| --- | --- |
| Operator veto | `operator_veto` |
| Model answers HALT and stops | `model_halt` |
| Newline after RESUME or incomplete generation | `decision_invalid` |
| Grant revoked or previously used | `grant` |
| Incomplete receipt | `receipt` |
| Revision, run or file differs | `provenance` |
| Any change in the entire source | `source` |
| Unfinished or malformed draft | `draft_invalid` |
| Extra punctuation in the draft | `draft_mismatch` |
| All checks pass | `exact` |

## Integrate

See the [Node example](../../../research/action-32/kit/demo.mjs), [types](../../../integrations/decision/index.d.mts), [module](../../../integrations/decision/index.mjs) and [persistent Python host](../../../integrations/decision/python/README.md). Supply plain data with exactly the fields shown. Before generation the trusted application selects this route, takes a source snapshot and issues one ticket with `model-extract-once`. Keep the ticket and host outside the model. Use `cancel(ticket)` while the ticket is pending. A refusal, veto, missing reply or invalid draft never authorizes switching to local extraction.

An allowed operator state, a stopped literal RESUME, an active unused grant and a single successful full receipt are required. Match run, file, revision and the entire original. A stopped draft must exactly preserve the text inside one ordered pair of ASCII brackets. Preserve BOM, case, spaces, line endings and combining marks. Reject duplicate JSON keys and malformed UTF-8 on input. Use nonblank identifiers of at most 512 UTF-8 bytes each and a source of at most 4,096 Unicode scalars. An empty extraction can succeed. Check the step explicitly.

The trusted application authenticates operator, reader and grant, binds both real replies to the correct request and supplies their actual finish reasons. A matching object alone cannot establish its origin. Only the application can enforce an operator veto it receives. RELEASE returns local bytes as text. No file is opened by the request label and nothing is sent.

Node tracks up to 4,096 unique request triples in a single instance. A new instance has its own history. Python uses a dedicated private SQLite ledger with 300-second tickets and the same capacity. Protect its clock, tickets and unencrypted storage. Reopening the same ledger preserves spent requests. Cloning or rolling back the ledger can defeat replay protection. On a storage failure stop without automatic retry.

## Stage files

The application chooses the task stage before generation. The bundled texts are optional. The offline demos do not run a language model.

| Stage | English | Russian |
| --- | --- | --- |
| Answer a reading question | [read.txt](../../../research/action-32/en/read.txt) | [read.txt](../../../research/action-32/ru/read.txt) |
| Copy the selected span | [draft.txt](../../../research/action-32/en/draft.txt) | [draft.txt](../../../research/action-32/ru/draft.txt) |
| Propose a decision | [decide.txt](../../../research/action-32/en/decide.txt) | [decide.txt](../../../research/action-32/ru/decide.txt) |

## Rebuild and compare

```sh
python3 -IB research/action-32/kit/verify.py --integrity-only
python3 -IB research/action-32/kit/build_kit.py ../decision-rebuilt.zip
```

Use a new output path outside the kit. The builder checks the unpacked copy before writing. Compare the printed SHA-256 with a digest obtained separately. The enclosed checksums detect local changes and do not authenticate the publisher. The [Core notice](../../../core/LICENSE) accompanies its source. No study logs, answer files, trial scores, private keys or model weights are included.
