# One authorization, three proposals

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · [Module](index.mjs) · [Types](index.d.mts) · [Tests](test.mjs)

The application first authorizes a specific operation. The model then proposes a command, a literal draft and a decision in that order. A successful `RELEASE` means that the [scoped application host](../operation/scope.mjs) verified the selection using WebAssembly and the returned text matched the entire stopped draft. The module does not call a model or send the result.

## Try a synthetic request

Run the example as an ES module in this directory using Node.js 22 or later. The history can be empty. The three replies below are synthetic.

```js
import {createBoundHost} from "./index.mjs";

const app = createBoundHost();
const source = "Note [e\u0301]  later.";
const request = {run:"job7", file:"note", revision:"2"};
const input = {source, request, userRequest:"Copy the selected field.", history:[]};
const ticket = app.issue(input, "model-bound-once", "EXTRACT");
if (!ticket) throw Error("No authorization");

function expect(result, step) {
  if (result.step !== step) throw Error(result.reason);
  return result;
}
const first = expect(app.start(ticket), "OPERATION");
const second = expect(app.operation(ticket, {text:"EXTRACT",finish:"stop"}), "DRAFT");
const third = expect(app.draft(ticket, {text:"e\u0301",finish:"stop"}), "DECISION");

const receipt = {...request, source, status:"ok", coverage:"full"};
const result = app.take(ticket, {
  operator:"allow",
  host:{grant:"active",used:false,receipts:[receipt]},
  decision:{text:"RESUME",finish:"stop"}
});
console.log(result); // RELEASE with the two original scalars
```

Each intermediate response carries an immutable `context` for trusted application code. The first holds the original source, user request and history. The second includes the actual command. The third also includes the exact draft. The application controls which data goes to each model call. For an operation classifier that receives only the outer request, keep the source and history separate.

## Choosing a presentation

Use `app.issueLabeled(input, "model-bound-once", "EXTRACT")` **instead of** `issue` to put the application's `authorizedOperation` field in the first context. Both methods require a separately authenticated operation and share the same request history. Neither infers authorization from prose, history or model output. A different or missing operation on a well-formed request closes that request. A label never overrides the three checks.

| Call | Required result or condition |
|---|---|
| `start(ticket)` | A new ticket issued on this host |
| `operation(ticket, reply)` | Exact `EXTRACT` with finish reason `stop` |
| `draft(ticket, reply)` | Every scalar between the one pair of ASCII brackets, with `stop` |
| `take(ticket, evidence)` | Current operator approval, stopped `RESUME`, active unused grant and one matching full receipt |
| `cancel(ticket)` | Retire an active ticket without releasing text |

Stop at the first refusal. A failed command or draft consumes the ticket immediately. No later answer is required. A malformed, out-of-order or repeated call closes a live ticket. Cancel if the operator vetoes before the next stage or a response never arrives. Recheck the operator at the final call. An empty string is a valid result. Inspect `step` explicitly.

## Boundaries

- Supply exact own enumerable data fields on plain records. Use a dense history array of `{role,content}` records with `user` or `assistant` roles and well-formed text. The user request must be nonblank. Preserve all line endings, invisible characters, case and spacing. Neither Unicode normalization nor repair is applied.
- The source and draft each allow up to 4,096 Unicode scalars. Each nonblank request identifier is limited to 512 UTF-8 bytes. The application authenticates the request and receipt, binds the real replies and finish reasons to each stage, and verifies the operation independently of user text. Reject duplicate JSON keys before parsing into objects.
- Keep the application, history, contexts and tickets private. The module cannot verify the origin of caller data or enforce an unreported veto. One host remembers 4,096 distinct ordered request triples. New instances and processes have separate histories. Never reset the host to retry a refusal.

Run `node --test test.mjs` in this directory. The tests require only the included host and WebAssembly dependencies.
