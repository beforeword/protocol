# Beforeword 2.11 · Offline kit

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/protocol/) · [Русский](README.ru.md)

**Copy “I agree” exactly. Whose agreement did the comparison check?**

No learned word becomes what it names. No exceptions. That includes “agreement”, “byte”, “accuracy”, “permission”, HALT, RESUME, Core and beforeword.

## Try a local copy

Extract the ZIP into a clean directory and open a terminal in `beforeword-2.11`. Use Python 3.12 and Node.js 22.24 or 24.24 with built-in SQLite. No package installation, model download, account or external service is required. The demo uses a temporary local database and synthetic replies.

```sh
node integrations/decision/local211/demo.mjs
python3 -IB research/action-41/kit/verify.py
```

The first request returns the two words. A second request with the same identity stops after the database reopens. The application compares the original selection, the proposed output, its own grant and a matching receipt. A model label alone cannot authorize release. The demo sends nothing.

## Read and test

- [English instruction](../../../research/action-41/reading/en.md) · [Russian instruction](../../../research/action-41/reading/ru.md) · [reading checks](../../../research/action-41/reading/test.py)
- [Operation selection](../../../research/action-41/operations/README.md) · [operation examples](../../../research/action-41/operations/examples.json) · [paired copy checks](../../../research/action-41/paths/README.md)
- [Local gateway and MCP](../../../integrations/decision/local211/README.md) · [one-use host](../../../integrations/decision/bound/README.md) · [persistent ledger](../../../integrations/decision/durable/README.md)
- [WASM source](../../../integrations/wasm/beforeword.c) · [WASM module](../../../integrations/wasm/beforeword.wasm) · [Core license](../../../core/LICENSE)
- [Portable traces](../../../integrations/standards/one-use/README.md) · [input](../../../integrations/standards/one-use/inputs.jsonl) · [expected outcomes](../../../integrations/standards/one-use/expected.jsonl)

The [verifier](verify.py) checks each packaged file against the manifest, runs the reading and operation tests, and creates synthetic copy cases. It exercises competing requests, cancellations, restarts, malformed replies and the local gateway. It also runs 28 portable traces through the JavaScript host and compares 162 steps with the Python comparator. Add `--stress` for the larger ledger test. SQLite may print an experimental API warning.

Use the same private ledger path for every worker. Provision it once, before starting workers. A cancelled or failed reservation remains spent. Separate ledgers cannot enforce a shared limit. Follow the deployment limits in the persistent ledger guide. Any examples marked for the full repository are outside this kit.

## Rebuild

Run these commands from the extracted root. The [builder](build.py) keeps the paths and fixes the ZIP order and timestamps. Files are stored without compression. SHA-256 here checks equality. The archive carries no digital signature.

```sh
python3 -IB research/action-41/kit/build.py ../rebuild.zip
python3 -IB research/action-41/kit/verify.py --zip ../rebuild.zip
```

To compare the two Node branches, run `verify.py` again with `--node /absolute/path/to/node`. The included 2.10 examples support regression checks. The archived model replies, private test materials, GPU runners and CI workflows stay outside the kit. [Published experiment](https://beforeword.xyz/protocol/ai-labs/reading-211/).
