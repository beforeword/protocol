# beforeword Core 2.17 · Restore a selection

Kirill Shebetov · [Русский](README.ru.md) · [Gate](index.mjs) · [Tests](test.mjs) · [2.16 copy differences](losses216/README.md)

> «Я разрешаю».

In the [synthetic example](demo.mjs), this selection occupies UTF-8 bytes 26 through 49 and Unicode scalar positions 20 through 32. Restoration keeps the period. Removing it from the packet stops the request. Using the quotation as the operator’s permission also stops the request.

No learned word becomes what it names. No exceptions. This includes “permission”, HALT, RESUME, every word of the protocol and beforeword.

## Run locally

Use Node.js 24 in a full repository checkout, from `integrations/decision/literal217/`. The tests use the existing SQLite ledger and WASM module. No model, account or network is needed. Python 3.12 independently checks the example.

```sh
node demo.mjs | python3.12 -B check_demo.py
node --test test.mjs ../literal215/test.mjs
node verify.mjs --pilot
node verify.mjs --check
```

The pilot takes the first 160 scenarios from the full suite. The full replay checks inherited files, regenerates the controls and verifies the [saved summary](summary.json). Synchronized disk commits can take several minutes.

## Two local releases

Use one private ledger initialized once with `initializeLedger(file)`. Call `openTransferCopy(file, clock)`. Preserve the [2.15 contract](../literal215/README.md) for trusted input, grants, clock, byte witnesses, receipts and single-use tickets. The [fixture](cases.mjs) supplies test data only.

1. Call `begin(input, {path, scope, transfer}, period, original)`. For extraction, set `transfer` to null. For restoration, use a fresh request ID and grant. Set `transfer` to the originating extraction’s `{run, wire}`, retained by the trusted application. Obtain this reference independently of the incoming packet. Restoration preserves the wire and reports the new local run separately.
2. Call `operation(ticket, reply)` with the complete EXTRACT envelope. Only DECISION can advance. There is no text to release at this stage.
3. Call `take(ticket, {path, proof, transfer}, live, receipt, incoming)`. Reconfirm the original reference from trusted current state. Supply null for `incoming` on extraction. On restoration pass the received canonical string. The `checked` path requires the matching proposal as a sixth argument. The `source` path forbids a sixth argument.
4. Only RELEASE returns a copy and wire. An exception, missing ticket or HALT stops the request. Never retry a denied request by changing paths. Revoke an outstanding request through its owner, cancel abandoned tickets and close the host.

The source contains one ordered pair of ASCII square brackets. The source limit is 4,096 Unicode scalars including the delimiters. The selection excludes the delimiters. An empty selection is valid. Neither an absent required field nor an empty authorization is sufficient. Optional history can remain empty.

## What travels

The canonical JSON string records the originating run, file, revision, actor, destination, generation, full-source SHA-256, zero-based half-open UTF-8 byte and Unicode scalar ranges, and the selected bytes in lowercase hexadecimal. The wire reveals the selection and metadata. Handle it as private text. A digest does not authenticate a sender.

Transfer the string as strict UTF-8 without adding a byte-order mark. Preserve a U+FEFF in the original text, including at the start of the selection. JavaScript decoding must use `{fatal:true, ignoreBOM:true}`. Reformatting JSON, moving an offset or changing only the surrounding source stops restoration. The receiver reconstructs the expected packet from its own current source and checks the exact incoming string against the trusted record. The released bytes still come from the verified local source.

The host is responsible for authenticating records and keeping grants, source and generation current through commit. The gate cannot detect an undisclosed edit, a fabricated host record or a reused generation. It does not deliver anything externally. A previous release, a matching packet or a RESUME string alone establishes no permission.

## Controls

Each synthetic scenario uses three requests. An authorized extraction produces a packet. A new authorized request restores it. A separate ledger receives the same restoration request with one changed condition. This isolates the altered condition from a prior-use denial. A second take and an attempted reissue after reopening test each of the three identities separately. A fresh request checks that the reopened ledger still has capacity.

The independent byte check counts UTF-8 leading bytes to locate scalars and reads the selected bytes directly. The 40 changes include byte and scalar boundaries, altered context, an unchanged line with a new generation, missing evidence, malformed RESUME and revocation. The case named `operator_veto` in the generated controls supplies the unrecognized value `deny`. The focused tests also check the reserved `veto` value. Both must stop.

The full run on Node.js 24.24.0 recorded **10,000 scenarios**. All 10,000 extractions and 10,000 permitted restorations released the exact selection. All 10,000 altered restorations halted with null output. The gate blocked 30,000 second takes and 30,000 reissues after reopening. There were 250 controls per change, 5,000 scenarios per language and 5,000 per path. The selections included 834 empty strings and 834 copies of the 2.17 instruction itself. The pilot and the 26 focused and inherited tests are separate. No model was called.
