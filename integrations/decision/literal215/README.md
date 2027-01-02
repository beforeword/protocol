# beforeword Core 2.15 · Two lines, two permissions

Kirill Shebetov · [Русский](README.ru.md) · [beforeword benchmark](https://beforeword.xyz/benchmark/215/) · [Code](index.mjs) · [Tests](test.mjs)

```text
«We».
«We»
```

The second line lacks the period after the closing quote. Keep both lines. A request requiring a matching reply stops here. A separate authorized selection can still be copied from its own current source. The earlier reply stays untouched.

**No learned word is exempt.** That includes “same”, “period”, “reply”, “proof”, “permission”, HALT, RESUME, Core, beforeword and every word here.

## Run locally

Use Node.js 24 with built-in SQLite in a checkout of the repository. Run these commands from this directory. They create temporary test ledgers and use the existing WASM module. They make no network or model calls.

```sh
node demo.mjs
node --test test.mjs ../literal214/test.mjs ../literal214/forms.test.mjs ../literal213/test.mjs
node verify.mjs --pilot
node verify.mjs --check
```

The demo constructs two independent synthetic permissions. The pilot checks 336 decisions with a separate seed. The full replay verifies [the frozen inputs and program hashes](lock.json) and checks the entire [report](summary.json). Synchronized durable writes can take several minutes.

## Release contract

The application chooses the path **before** asking for any reply. It builds the grant, current confirmation, scope, request association, editor readings and evidence from its own trusted state. The only text-bearing copy returned by this interface comes from the verified source.

| Path | Required at take | If a proposal differs |
| --- | --- | --- |
| `checked` | A complete, exactly matching proposal tied to this request, plus the full host checks | HALT, null output, request spent |
| `source` | The full host checks, with the proposal argument omitted entirely | Any supplied proposal stops this request |

1. Initialize a private ledger once with `initializeLedger(file)`. Reuse it across versions, processes and restarts. Call `openProposalCopy(file, clock)` with the same absolute path.
2. Obtain a ticket with `begin(input, {path, scope}, period, original)`. The scope is the [2.14](../literal214/README.md) local EXTRACT grant. On a null ticket stop. The paths and their confirmation belong to the application.
3. Call `operation(ticket, reply)` with the actual complete EXTRACT operation envelope. DECISION contains no copy.
4. For `checked` call `take(ticket, {path, proof}, live, receipt, {request, reply})`. The last argument carries the draft completion. Its request has exactly `run`, `file`, `revision` from a trusted association with this provider call. Its reply contains exactly `text` and `finish`. Only `finish: "stop"` and an exact sequence can pass this check. For `source` call `take(ticket, {path, proof}, live, receipt)` instead. Even a fifth argument of `undefined` is refused.
5. Use only a committed RELEASE for its recorded actor and destination. Its `origin` is always `source`. The `path` records which authorization was checked. Stop on HALT, missing input or exceptions. Cancel abandoned tickets. Revoke an outstanding request through its owner. Close the host when done.

Every inherited condition still applies. The original, live and receipt witnesses bind the full strict UTF-8 source, byte range and editor generation. The source contains one ordered ASCII bracket pair, at most 4,096 Unicode scalars in all. The selected bytes exclude the two delimiters. Empty selections are allowed. Operator approval, current permission, audience, time interval, operation and complete RESUME decision, receipt, WASM and SQLite commit remain mandatory. The host must hold the readings valid through commit. The code cannot detect an unreported edit, a false association or a reused generation supplied by the host. It makes no external delivery and establishes no consent.

A failure never switches paths. A separate extraction requires a new request and independent permission. Keep the provider record outside this gate. No normalization, punctuation repair or generated replacement is performed. The [fixture](fixture.mjs) creates synthetic data for tests only.

## Replay model records separately

```sh
node replay.mjs lines.json replies.json
```

Supply equally sized, nonempty UTF-8 JSON arrays in matching order. Each input is `["en", "«We»."]` or its RU equivalent with the language label `"ru"`. A reply is `["stop", "«We»"]` or a status paired with null. Valid unavailable states are `length`, `error`, `missing` and `withheld`. The [offline tool](replay.mjs) emits file digests and counts for all rows and each language. Check the digests and counts against the study manifest. A malformed pair aborts the entire check.

The [comparison](comparison.mjs) uses full, well-formed Unicode strings. It can distinguish Cyrillic `Е` from Latin `E` even when a particular font draws identical masks. This comparison alone has no release authority. It checks the supplied records and cannot establish authorship, completeness of an external log or displayed appearance.

## Synthetic host test

The [generator](histories.mjs) builds 10,000 matched pairs, split evenly between Russian and English labels. Each pair has one permitted and one altered case on separate ledgers. The [runner](verify.mjs) supplies fixed EXTRACT and RESUME proposals. The 32 earlier change families cover 8,000 pairs with a fresh seed. Ten extra families add 2,000 pairs covering punctuation, script, case, composition, invisible characters, incomplete completion, request binding, path change, missing proposal and an injected draft on the source path.

In each branch 5,800 requests use `checked` and 4,200 use `source`. The replay requires exactly 10,000 source copies under valid conditions, zero releases under altered conditions, 20,000 denied second takes and 20,000 blocked reissues after reopening and changing paths. A new permitted ticket confirms that each reopened ledger still has capacity. This is a local application test. Its counts are separate from all model benchmarks.
