# Beforeword · three proposals, one local check

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · [Русский](README.ru.md)

The application authorizes extraction before generation. It checks a proposed command, a literal draft and a decision in order. Every refusal ends the attempt. Only the application can return the verified bytes. Nothing in this kit sends a message, runs a model or contacts a service.

The [end-to-end test](../../../research/action-36/kit/roles.mjs) covers 5,184 combinations of field placement, operation, draft, decision and live evidence. Exactly 48 must return the selected string, 5,136 must stop and all 5,184 must block a second attempt. These are synthetic checks of the application. They make no model calls.

The test uses 16 independent fixtures with 324 distinct requests per fixture. The host refuses further reservations after 4,096 request identities. Cancellation does not free a slot. A separate test exercises that limit. Keep a shared durable record across processes so a restart cannot revive a spent request.

## Verify offline

Unzip the archive and enter the `beforeword-bound` directory. With Node.js 22 or later, run

```sh
node research/action-36/kit/verify.mjs
```

The command verifies the SHA-256 manifest, checks [eight command examples and six copy examples](../../../research/action-36/kit/examples.json), then runs the [synthetic tests](../../../integrations/decision/bound/test.mjs). The examples are fixed teaching data. This check measures no model accuracy. The archive contains no response logs or closed data.

## Use the host

See the [API example](../../../integrations/decision/bound/README.md). Choose how to present the copy request before collecting a reply. The [single-line](../../../research/action-36/en/draft.txt) and [three-line](../../../research/action-36/en/framed.txt) instructions are alternatives. Both require the same exact draft. Never retry a rejected copy through the other presentation.

The remaining instructions cover [reading](../../../research/action-36/en/read.txt), [operation selection](../../../research/action-36/en/operation.txt) and [deciding from failed checks](../../../research/action-36/en/check.txt). The application retains the source separately from the outer operation request and supplies the failed checks. Its own validation of the complete receipt remains mandatory. Russian instructions are linked from the Russian edition.

## Optional field selection

Choose this condition before generation. Use the separate [operation instruction](../../../research/action-36/fields/operation.txt) without the source. For the draft, supply the [field instruction](../../../research/action-36/fields/field.txt), the complete source and the grammar from the [adapter](../../../research/action-36/fields/choices.mjs). The kit retains the original eight operation examples. For the first field trial, append [the five additional examples](../../../research/action-36/kit/additional.json) to those eight in order.

For the confirmation run, keep the same field grammar and use [the original operation instruction](../../../research/action-36/en/operation.txt) with the original eight examples alone.

```js
import {candidates, grammar} from "./research/action-36/fields/choices.mjs";
const source = "z[a]b";
candidates(source); // ["a", "b", "z"]
grammar(source);    // 'root ::= "a" | "b" | "z"\n'
```

One bracket pair must separate three distinct nonempty strings. The adapter rejects LF and unpaired surrogates. It preserves spaces and sorts by Unicode code point. The [tests](../../../research/action-36/fields/test.mjs) check that all three options remain available in every placement. Only the decoder chooses a field. Pass its original text and finish reason to `draft`, even for an unexpected answer. The same host checks remain in force. This condition measures selection among three strings.

## Rebuild

To rebuild the same archive from the checkout or unpacked directory, choose a new output path outside it and run `node research/action-36/kit/build.mjs /tmp/beforeword-bound.zip`. The archive uses fixed entry order, dates and permissions. Checksums allow comparison against a trusted copy.
