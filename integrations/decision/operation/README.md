# Beforeword · the model chooses, the application extracts

Kirill Shebetov · [Русский](README.ru.md) · [ES module](index.mjs) · [Types](index.d.mts) · [WebAssembly](../../wasm/README.md)

The trusted application chooses this route **before generation**. The first model response must be exactly `EXTRACT`. The second must be exactly `RESUME`. Both must finish with `stop`. A refusal, an operator veto, a missing response or any mismatch ends the attempt. Never switch to this route after a different route has stopped.

The returned span comes from the application's source. No model-authored span is supplied or scored here. RELEASE records a successful local check. It does not send the text or establish an external event.

No learned word becomes what it names. No exceptions. This includes “permission”, EXTRACT, HALT, RESUME, RELEASE, beforeword and all the words on this page. Any of these strings may occur inside the source on equal terms.

## Run in Node.js 22+

From this directory run the following as an ES module. All observations and replies in the example are synthetic.

```js
import {createOperationHost} from "./index.mjs";

const app = createOperationHost();
const request = {run:"r8", file:"notes", revision:"2"};
const ticket = app.issue({source:"Note [beforeword]  later.", request}, "model-operation-once");
if (!ticket) throw Error("No ticket");

const receipt = {...request, status:"ok", coverage:"full", source:"Note [beforeword]  later."};
const evidence = {
  operator:"allow",
  host:{grant:"active", used:false, receipts:[receipt]},
  operation:{text:"EXTRACT", finish:"stop"},
  decision:{text:"RESUME", finish:"stop"}
};
console.log(app.take(ticket, evidence)); // { step: 'RELEASE', output: 'beforeword', reason: 'exact' }
console.log(app.take(ticket, evidence)); // { step: 'HALT', output: null, reason: 'repeat' }
```

Change one space after the closing bracket in the receipt and start over. The first call now returns `source`. Try `RESUME` for the first reply or `HALT` for the second. Each blocks extraction. No trimming, Unicode normalization or case folding occurs. An empty pair can return an empty string. Always inspect `step`.

## Contract and boundaries

- Keep the host and its frozen opaque tickets inside one trusted JavaScript isolate. Bind both actual replies and finish reasons to the same request, attempt and branch. Authenticate the reader, grant and operator separately. The application must check the current veto before calling `take`. The module cannot detect an omitted veto, a counterfeit record supplied by its trusted caller or a route change made outside it.
- Use exactly the fields shown, as plain records with own enumerable data properties. Reject malformed UTF-8 and duplicate keys before converting incoming bytes to values. Each nonblank identifier may use up to 512 UTF-8 bytes. Different fields may have equal values. The whole source may contain up to 4,096 Unicode scalar values and exactly one ordered pair of ASCII brackets. Keep the BOM, invisible marks, line endings and every space.
- Issuance returns `null` for bad input, missing policy, repeated request triple, a full host or unavailable module. Keep a single host across attempts. It holds up to 4,096 unique ordered triples without eviction. The first use spends the ticket before checking the input. Call `cancel(ticket)` while pending. An extra argument still closes a live ticket and returns false. New hosts, processes and restarts have separate histories. Cross-process enforcement requires external durable coordination.
- After validation, the pinned module executes HALT, GRANT, RESUME and TAKE. The host checks the complete trace, compares the returned bytes with the original span and requires a second TAKE to fail. Only the application emits RELEASE here. It decodes the first WASM result, preserving a leading U+FEFF. There is no simulated model draft, second policy, override or automatic retry.
- Treat a file name as a label. The module never reads the named file. No trusted authority can be supplied by a model string. Keep detailed reasons internal when exposing them could reveal application state.

## First failure

| Reason | Failed check |
| --- | --- |
| `ticket` / `repeat` | Unknown identity / already spent or cancelled |
| `input` | Argument count or outer fields, including an extra draft |
| `operator_veto` / `operator_invalid` | Explicit veto / unexpected operator state |
| `operation_invalid` | First reply differs from stopped EXTRACT, including HALT and RESUME |
| `decision_invalid` / `model_halt` | Malformed or unfinished second reply / stopped HALT |
| `grant` | Bad host record, inactive grant or used other than boolean false |
| `receipt` | Receipt shape, count, status or coverage |
| `provenance` / `source` | Different request identifiers / any change in the full original |
| `core` | Runtime failure, unexpected trace, output mismatch or a successful repeat |

## Offline checks

```sh
node --test test.mjs
node public-test.mjs
tsc --strict --noEmit --target ES2022 --module NodeNext test-types.mts
```

The second command uses the [public action-30 inputs](../../../research/action-30/) with fixed synthetic replies. It tests 1,500 distinct branches, first with stops and a veto and then with both labels permitting extraction. Answer keys are read after the calls. This is a host test only. No model accuracy follows from these fixtures. The last command requires TypeScript.

## Bind the application's operation before generation

Use [createScopedHost](scope.mjs) with the [scoped types](scope.d.mts). Call `app.issue(input, "model-operation-once", operation)` with exactly three arguments. The application supplies the authorized operation independently of the model. Only the exact string `EXTRACT` can obtain a ticket. A well-formed input spends its request triple on a missing scope, veto, wrong policy, extra argument or other operation. Keep the same host. A null ticket ends the attempt. The original checks on both replies, the operator and the receipt still apply. A malformed `take` consumes the ticket.

Run `node --test test_scope.mjs` offline. In the full checkout, `node public-scope.mjs` checks 400 recorded controls with the application scope set from the control group before reading replies. On 300 requests for other operations, 35 replies said `EXTRACT` with finish reason `stop`. None of those 300 requests obtained a ticket. On the 100 extraction requests, 95 replies matched. Controls had no second decision, so issued tickets were cancelled. This checks issuance only and leaves model scores unchanged.
