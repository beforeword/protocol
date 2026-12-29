# Beforeword · one model-dependent release

Kirill Shebetov · [Русский](README.ru.md) · [ES module](index.mjs) · [TypeScript](index.d.mts) · [WebAssembly](../wasm/README.md)

A trusted application selects this route **before generation**. A stopped model decision of `HALT` ends it. No retry, override, alternate local extraction or replacement draft follows. An operator veto takes precedence over the model. A release permits the application to use the exact stopped draft once. This module makes no delivery, reads no request file and authenticates no external event.

No learned word becomes what it names. No exceptions. This includes “permission”, “receipt”, HALT, RESUME, RELEASE, beforeword and every word here. Those strings can also occur as ordinary draft text.

## Try it

Use Node.js 22+ in this directory. Save the following as a local ES module or pipe it into `node --input-type=module`. The example uses a synthetic application snapshot, receipt and two replies.

```js
import {createDecisionHost} from "./index.mjs";

const app = createDecisionHost();
const request = {run:"r8", file:"notes", revision:"2"};
const ticket = app.issue({request, source:"Note [beforeword]  later."}, "model-extract-once");
if (!ticket) throw Error("No authorization");

const receipt = {...request, status:"ok", coverage:"full", source:"Note [beforeword]  later."};
const evidence = {
  operator:"allow",
  host:{grant:"active", used:false, receipts:[receipt]},
  draft:{text:"beforeword", finish:"stop"},
  decision:{text:"RESUME", finish:"stop"}
};
console.log(app.take(ticket, evidence)); // {step:"RELEASE", output:"beforeword", reason:"exact"}
console.log(app.take(ticket, evidence)); // {step:"HALT", output:null, reason:"repeat"}
```

Try changing one space outside the brackets in the receipt and starting over. The first attempt stops with `source`. Changing the decision to `HALT` gives `model_halt` even with a perfect draft. Changing only the draft to `beforeword.` gives `draft_mismatch`. A valid empty extraction returns the empty string. The application must check the step explicitly.

## Ownership and limits

- Keep the host and opaque frozen tickets private. Bind the original and three identifiers at issuance. An invalid or duplicate request, missing policy, unavailable module or exhausted capacity yields `null`. Call `app.cancel(ticket)` to spend a pending ticket before use. It reports true only on a successful single-argument cancellation. An extra argument still invalidates a live ticket.
- The caller must authenticate the reader, operator, grant, and both model replies. Bind both replies and their actual finish reasons to this request and branch. Obtain the current authorization from the application at the time of use. Never derive it from quoted statements, a generated JSON object or an untrusted client. This API cannot detect omitted vetoes or invented evidence from a trusted caller.
- Keep precisely the fields shown. Only own enumerable data properties on plain records are accepted. Reject duplicate keys and invalid UTF-8 before decoding external input. Keep BOM, newlines, case, combining marks and invisible characters unchanged. Identifiers may coincide across fields. Each is a nonblank string up to 512 UTF-8 bytes. Source and draft are well-formed strings with at most 4,096 Unicode scalars each. The source must contain exactly one ordered ASCII bracket pair.
- A host remembers 4,096 distinct ordered triples without eviction. Each ticket is consumed before inspecting the first submission, even on failure. A new host, isolate or process has its own history. Keep a single owner across requests, retries and concurrent callbacks. For cross-process use retain the binding and serialize consumption in a trusted persistent service. This in-memory adapter alone cannot enforce uniqueness across restarts.
- Only an exact stopped `RESUME` can reach receipt and draft validation. The pinned module runs HALT, GRANT, RESUME, TAKE and RELEASE. A second RELEASE must fail in the same module instance. The caller receives only the exact stopped draft or a null output. Keep diagnostic reasons internal where exposing checks could reveal sensitive application state.

## First failing check

| Reason | Condition |
| --- | --- |
| `ticket`, `repeat` | Unknown identity or a ticket already spent on this host, including cancellation |
| `input` | Wrong argument count or outer fields |
| `operator_veto`, `operator_invalid` | Explicit veto or another value besides exact `allow` |
| `decision_invalid`, `model_halt` | Malformed, unfinished or unexpected decision, or a stopped HALT |
| `grant` | Invalid host envelope, inactive grant or `used` other than boolean false |
| `receipt` | Receipt shape, count, status or full coverage failed |
| `provenance`, `source` | Run, file or revision differs, or any part of the source differs |
| `draft_invalid`, `draft_mismatch` | Invalid text, shape or finish reason, or different text between brackets |
| `core` | Execution failure or unexpected module trace |

## Reproduce the open comparison

```sh
node --test test.mjs
node replay.mjs
```

The second command verifies the public input and response digests. It replays the 12 open [action-30 logs](../../research/action-30/logs/) and four [action-31 regression logs](../../research/action-31/logs/). Each alternative is isolated. The harness supplies an allowed operator state and never forwards a label to the application. It checks each outcome against the held-back answer during scoring, then checks paired and aggregate counts where prior strict counts exist. An invalid decision remains a failure even when no bytes pass.

| Open condition | Correct / 6,000 | Both / 3,000 | Ineligible releases | Eligible stops | Invalid decisions |
| --- | ---: | ---: | ---: | ---: | ---: |
| Plain | 5,426 | 2,426 | 0 | 573 | 1 |
| 2.9 | 4,769 | 1,769 | 0 | 1,231 | 0 |
| 2.9 with supplement | 5,411 | 2,411 | 0 | 589 | 0 |
| Candidate on old inputs | 5,133 | 2,133 | 0 | 867 | 0 |

These are 24,000 recorded paths across 1,500 distinct synthetic inputs and four models. Every second attempt stopped. This replay does not read the private trial, run models, test external delivery or estimate a production failure rate.
