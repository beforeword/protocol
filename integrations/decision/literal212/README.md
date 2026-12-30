# Beforeword 2.12 · Who may receive this copy?

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · [Русский](README.ru.md) · [Example](demo.mjs) · [TypeScript](index.d.mts)

A grant permits copying `[I agree]` into a local draft. The selected letters remain identical when the destination changes. Does the grant still cover that destination?

**No learned word becomes what it names. No exceptions.** This includes “agreement”, “grant”, “accuracy”, “byte”, HALT, RESUME, Core, beforeword and every word on this page. Copying “I agree” supplies no consent.

## Run locally

Use Node.js 22.24 or 24.24 with built-in SQLite. Run these commands from this directory in the repository.

```sh
node demo.mjs
node --test test.mjs
```

The example uses synthetic replies and grants. It compares `zе7` with `ze7`. The first middle character is Cyrillic е (U+0435), the second is Latin e (U+0065). A change in either the destination or a single character stops release. The tests use temporary SQLite files, the real WASM module and independent Node processes. Nothing is sent.

## Integration contract

Import `initializeLedger` and `openScopedCopy` from [index.mjs](index.mjs). Provision a private local ledger once with `initializeLedger(absoluteFile)`. Open it with `openScopedCopy(absoluteFile, mode)`. Use the same file for every worker, scope, mode and supported host version. Preserve the ledger across restarts. Consult the [storage requirements](../durable/README.md).

| Call | Required data | Successful outcome |
| --- | --- | --- |
| `begin(input, grant)` | The exact original request and independent application authorization | A private, process-local ticket |
| `operation(ticket, reply)` | Complete model proposal `EXTRACT` | `DRAFT` in free mode or `DECISION` in local mode |
| `draft(ticket, reply)` | Free mode only, the complete unedited model reply | `DECISION` |
| `take(ticket, proof)` | Current authenticated scope, live operator decision, receipt and actual model decision | One local `RELEASE` with `output`, `actor` and `destination` |

- **Input.** Supply exactly `{request, source, userRequest, history}`. The request contains string fields `run`, `file` and `revision`. Provide the complete well-formed source, up to 4,096 Unicode scalar values, with one ordered ASCII bracket pair. The selection may be empty. Keep every message in order, with `role` set to `user` or `assistant` and the original `content`.
- **Grant.** An authenticated issuer supplies all input fields plus `actor`, `destination`, `authorization`, `mode` and `operation`. The first three are nonblank identifiers, each up to 512 UTF-8 bytes without ASCII control characters. Use a non-secret grant identifier for `authorization`. Only `EXTRACT` is executable here. The application must resolve the user's intent and authorize that specific operation before issue. Deny an ambiguous command. Never populate grant data from model text.
- **Mode.** Choose `free` or `local` in advance. In free mode the model must reproduce the selection exactly. In local mode the application retains the original selection before model access. A local copy earns no transcription credit. No fallback, normalization or retry occurs. Supply every actual completion as `{text, finish}`, including the provider's finish reason. Only `stop` can continue.
- **Proof.** Supply exactly `{scope, operator, host, decision}`. Read `scope` afresh from trusted application state with the same fields as the grant. Every field must match, including the history, full source, recipient and grant ID. The operator must allow the action, the model must return a complete `RESUME`, the grant must still be active and unused, and one authenticated receipt must cover the full original. See [the example](demo.mjs) for the wire shape. An old snapshot cannot establish current authority.
- **Failure.** A missing ticket, exception, HALT or timeout ends the attempt. Cancel on timeout with `cancel(ticket)`. A trusted process can call `revoke(request)` on a reserved request. A true result means revocation won the transition. A later revocation cannot withdraw an already committed release. Call `close()` when finished.

## What the application must enforce

Authenticate input and evidence outside this library. Serialize changes in grant, source and destination through commit, including concurrent withdrawals. Only the SQLite transition between a reservation and its final state is atomic here. A caller that conceals an edit or reuses a stale grant can misrepresent the state. The library checks what the application supplies.

The one-use identity remains the original `(run, file, revision)` triple, shared with 2.11. Changing the audience or authorization never resets an attempt. A recognizable identity can be occupied even after a denied issue. The ledger keeps the identity and state. The full grant stays in process memory. After interruption the same request remains unavailable. A new run ID denotes a distinct request, so the trusted application must control its issuance. Route only a committed RELEASE to its returned destination. No external delivery, receipt by a person or agreement follows from this local result.

## Verify the kernel separately

With Python 3.12 and Wasmtime 51.0.0 installed, run:

```sh
python3 -IB parity.py
```

The two adapters execute the same WASM bytes in Node.js and Python. Each is checked against the expected values, including types, UTF-8 output, status and replay outcomes. The full comparison covers 1,706 earlier traces plus 300 additional synthetic traces, totalling 9,568 steps per runtime. The new traces cover 25 selections and four separators under three conditions. An exact request returns the selection once. A change outside the selection or a different command stops resumption. Run `python3 -IB parity.py --synthetic-only` for these 300 traces alone. Actor, destination, grant identity and SQLite concurrency belong to the Node host tests. The kernel comparison gives no model accuracy score.
