# beforeword Core 2.18 · Whose words are these?

Kirill Shebetov · [Русский](README.ru.md) · [JavaScript](exchange.mjs) · [Python](exchange.py) · [Local release gate](index.mjs)

> «Я согласен с beforeword».

In the [synthetic example](example.json), the host attributes the line to `Участник А` in `Пример 218 · строка 3`. The selected bytes in UTF-8 are in [26, 64) and Unicode scalar positions in [20, 46). Both start at zero and exclude the end. The final period belongs to the selection. Change the attribution to `Участник Б`, move the boundary or replace the context, and the comparison fails. Repeating the line cannot establish that the named person agreed.

No learned word becomes what it names. No exceptions. Including beforeword, every word in the labels, the rule and the reply.

## Reproduce the exchange

From the extracted `literal218` folder, use Python 3.12 and Node.js 24. The Python example needs Python alone. The second command runs both implementations. No network, model, API key or package install is involved.

```sh
python3 -B check_demo.py
node verify.mjs
```

Alternatively, `python3 -B verify.py` starts the same two-process check. Set `NODE` or `PYTHON` to select an executable. A failing comparison or a mismatch with [summary.json](summary.json) exits with an error. The transcript is streamed without creating a dataset on disk.

The independently written encoders start from the same synthetic fixture. JavaScript counts Unicode scalars first and encodes the selected substring. Python finds the raw UTF-8 bytes and counts scalars in the decoded prefixes. JavaScript sends its encoding to Python. Python checks the encoding, constructs its own, tests one changed condition, then returns its encoding and the change. JavaScript checks both and compares the selected bytes and scalars with the original fixture. This is an author-run interoperability test. Independent external reproduction remains open.

**10,000 synthetic comparisons** agreed in both directions. All 10,000 paired changes were rejected by both implementations. There were 40 changes with 250 cases each, including changes outside the selection, attribution swaps, displaced endpoints, different context, switched path, duplicate fields, Unicode composition and control words. The set includes 500 empty selections. Each language label and copy path has 5,000 cases. The same cases count once. No model replies, release counts or external deliveries enter these totals.

## Wire contract

`encode(local)` is a pure serializer of records the host already holds. `matches(local, incoming)` returns a boolean and accepts only the exact string reconstructed from local input. Both implementations expect these ten fields, with no extras.

| Host fields | Constraint |
| --- | --- |
| `run`, `file`, `revision`, `actor`, `destination` | Originating extraction and scope |
| `attribution`, `context` | Exact host labels for who is quoted and in what context |
| `generation` | Nonnegative safe integer, up to 9,007,199,254,740,991 |
| `source` | Up to 4,096 Unicode scalars with one ordered pair of ASCII square brackets |
| `path` | `source` or `checked` |

The seven labels must be nonblank, at most 512 UTF-8 bytes each, with no C0 controls or DEL. Preserve spaces, case, punctuation, composed and decomposed forms, embedded U+FEFF and newlines in the source. Neither bracket is copied. A canonical wire is compact UTF-8 JSON without a leading byte-order mark, with the keys in order `format`, `attribution`, `context`, `path`, `record`. The format is `beforeword-literal-218`. The nested record is the exact [2.17](../literal217/README.md) object, including its original run, actor, destination, generation, source digest, two ranges and selected bytes in lowercase hexadecimal. Compare the literal wire before decoding it. The envelope exposes the selected bytes and labels. A checksum authenticates neither a speaker nor a system.

## Issue and restore a local copy

In the repository, or an archive containing the 2.17 dependency tree and its WASM file, run the release tests separately.

```sh
node demo.mjs | python3 -B check_demo.py -
node --test test.mjs
```

1. The host initializes a private SQLite ledger once with `initializeLedger(file)`. Use `openAttributedCopy(file, clock)`. Preserve the current source and obtain all grants, attribution and context from the host independently of the incoming message.
2. Call `begin(input, {path, scope, transfer, attribution, context}, period, original)`. Extraction uses explicit null for `transfer`. Restoration uses a fresh request and grant, with the exact earlier extraction's `{run, wire}` supplied by the host. Preserve the original extraction reference across subsequent restores.
3. Call `operation(ticket, reply)` using the complete EXTRACT reply and continue only on DECISION. Send no text yet.
4. Call `take(ticket, {path, proof, transfer, attribution, context}, live, receipt, incoming)`. Extraction takes null for `incoming`. Restoration takes the received 2.18 string. Append the sixth proposal argument only for `checked`. Only RELEASE returns a copy. The previous local gate still checks current bytes, generation, operation, receipts, path, scope, approval, revocation, expiration and single use. Cancel abandoned tickets and close the gate.
5. Exceptions, absent tickets and HALT stop the attempt. A quote, HALT, RESUME, a successful comparison or a previous release cannot issue a grant. A new local request is required after rejection.

The [four adapter tests](test.mjs) exercise actual SQLite and WASM with synthetic grants. They cover authorized transfers on both paths, tampering, approval substitution, revocation, replay after reopening, accessors and proxies. The fixtures in [demo.mjs](demo.mjs) supply made-up permissions. A host must establish its own trusted records and maintain them through commit. The labels do not identify a speaker independently and cannot expose a fabrication by the host.
