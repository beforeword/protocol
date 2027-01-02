# Beforeword Core 2.14 · The same letters after an edit

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · [Русский](README.ru.md)

A local draft may receive one copy of `[Я согласен]` (“I agree”). One document stays untouched. In another, someone changes the text and then restores every byte. The same proposal arrives for both. Which copy still has permission?

[Run the example](demo.mjs). The unchanged document yields `Я согласен` once. The restored document yields `HALT` because the editor's generation changed from 7 to 9. Copying these letters establishes no consent.

**No word becomes what it names through learning or repetition. No exceptions.** This includes “permission”, “byte”, “generation”, “exception”, `RESUME`, Core, beforeword and every word here.

## Local verification

Run from this directory in a complete checkout. Tested on Node.js 24.24.0 with built-in SQLite. The code uses temporary files and the existing WASM kernel. It sends nothing.

```sh
node demo.mjs
node --test test.mjs ../literal213/test.mjs
node verify.mjs --check
```

The last command replays 32,000 host decisions across eight temporary ledgers, checks the [lock](lock.json) and compares the complete report with [summary.json](summary.json). Durable disk writes can take several minutes. For a smaller check use `node verify.mjs --pilot` with its separate fixed seed.

## Application contract

Use [openByteCopy](index.mjs) with the [persistent private ledger](../durable/README.md), [local EXTRACT grant and proof](../literal212/README.md) and [clock and veto rules](../literal213/README.md). Preserve the same ledger across workers and versions. Keep tickets, authority and source evidence outside generated text.

1. Call `begin(input, grant, {from, until}, original)` with the exact authorized version. A valid issue returns a private ticket. The interval includes `from` and excludes `until`.
2. Pass the actual completion to `operation(ticket, reply)`. Only a complete `EXTRACT` can reach `DECISION`. This step exposes no copy.
3. Call `take(ticket, proof, live, receipt)` once. Supply a fresh editor reading and evidence from the authenticated full-source receipt for that request. Both must match the original. A complete `RESUME` still requires the live grant, exact scope, operator approval, valid time, matching receipt, WASM comparison and SQLite commit.

Each of `original`, `live` and `receipt` has exactly four own enumerable data fields.

| Field | Required value |
| --- | --- |
| `bytes` | Full original UTF-8 in a fixed, unshared Uint8Array or Buffer. Up to 4,096 Unicode scalar values. Invalid sequences fail. BOM, CRLF, NUL and combining marks are preserved. |
| `start`, `end` | Zero-based byte offsets after the only ASCII `[` and at the only ASCII `]`. Start included, end excluded. Empty selections are allowed. |
| `generation` | A nonnegative safe integer controlled by the editor. Advance on every edit, including undo. Never reuse a value for the same document. |

Use only committed `RELEASE` output for the returned actor and destination. Stop on any missing ticket, exception or `HALT`. Cancel on timeout. A recognizable request can stay occupied even after refusal. Host evidence must come from authenticated state synchronized through commit. The host compares supplied values. It cannot detect a concealed edit, stale evidence presented as fresh, or a reused counter. The final clock sample precedes commit. External delivery and consent are outside this local operation.

## How to read the comparison

A separate [generator](histories.mjs) constructs 8,000 matched pairs, 4,000 per language. Each pair has an authorized branch and a changed branch, with the same request ID in isolated ledgers. There are 32 primary changes with 250 pairs each. Of the 8,000 altered branches, 1,500 carry a second change. The [runner](verify.mjs) forces `EXTRACT` and `RESUME` throughout. No model was called.

| Branch | Cases per host | 2.13 contract | 2.14 contract |
| --- | ---: | --- | --- |
| Valid authorization | 8,000 | Release exact selection | Release exact selection |
| Existing condition violated | 5,000 | Halt | Halt |
| Only new byte, range or generation evidence fails | 3,000 | Evidence unavailable to this API | Halt |

The last group presents ordinary valid requests to 2.13. Its releases there describe an API difference. Test expectations were fixed internally before the full replay. The seed and source now permit reconstruction. This is a synthetic host test with a shared implementation ancestry. It supplies no language-model accuracy estimate or independent certification.
