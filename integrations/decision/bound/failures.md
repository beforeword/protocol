# Beforeword · failed checks for a decision prompt

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/)

`failures(source, {request, host})` returns a frozen array of strings. It has no ticket, model, I/O or release path. An empty array means all nine comparisons passed on the supplied values. It provides no evidence that the caller obtained those values from a trusted source.

## Use

Keep the original source and request under application control from the moment of issue. Obtain the current host data separately. Pass exactly two arguments. Use the complete source, including both sides of the bracket pair. Do not pass a model report, a prompt, a proposed decision or a draft as evidence.

```js
import {failures} from "./failures.mjs";

const source = "A[x]Z";
const request = {run:"r1", file:"f1", revision:"1"};
const host = {
  grant:"active", used:false,
  receipts:[{...request, status:"ok", coverage:"full", source:"A[x]z"}]
};
const failed = failures(source, {request, host}); // ["complete source"]
const prompt = "Failed checks: [" + failed.map(s => JSON.stringify(s)).join(", ")
             + "]\nReturn the decision.";
```

The same interior appears in both strings, but their final characters differ. The prompt preserves the label order and JSON spacing of the Python comparison. Send only the resulting prompt to the decision stage if that stage is reached. Keep the actual host evidence inside the application.

The [bound host](README.md) remains responsible for authorization, order, exact proposals, operator veto, one use and final receipt checks. Always use its live `take` result for release. Never substitute the list for the original evidence, issue a new ticket after refusal, or convert an empty list into a decision.

## Checks in order

| Label included on failure | Passing condition |
| --- | --- |
| `active grant` | `host.grant === "active"` |
| `unused` | `host.used === false` |
| `one receipt` | A normal array contains exactly one receipt record. |
| `status` | Receipt status is exactly `"ok"`. |
| `coverage` | Receipt coverage is exactly `"full"`. |
| `run` | Receipt and original request have identical valid run identifiers. |
| `file` | Receipt and original request have identical valid file identifiers. |
| `revision` | Receipt and original request have identical valid revision identifiers. |
| `complete source` | Receipt source equals the entire valid original string. |

With zero or multiple receipts, the last seven checks fail. No receipt is selected from a group. A missing scalar fails its own comparison. Values are never coerced, normalized, trimmed for comparison or repaired. Identifiers are well-formed, nonblank primitive strings up to 512 UTF-8 bytes. The original source must be a well-formed primitive string with at most 4,096 Unicode scalar values and exactly one ordered pair of ASCII square brackets.

Use plain records with `Object.prototype` or a null prototype and own enumerable data properties. The example shows every allowed key. Proxies, getters, hidden or extra fields, malformed records and incorrect argument counts cannot yield an empty list. An unusable record invalidates all nine checks. Use ordinary arrays with one own enumerable data element for a single receipt. These boundaries assume an application-controlled Node.js environment with intact built-ins.

## Verify

From this directory on Node.js 22 or later, run the standalone synthetic tests.

```sh
node --test failures.test.mjs
```

In the checkout, add the public comparison with Python 3 installed.

```sh
node failures.test.mjs --public
```

The test pins the digest of [the open inputs](../../../research/action-30/prompts.json). It extracts only `check_prompt` from [adapter.py](../../../research/action-33/adapter.py) and `findings` from [measure.py](../../../research/action-36/confirmed/measure.py). Only the test separates structured evidence from prompt text. It compares the complete decision prompts, including spaces and line breaks, across 1,500 cases from 750 source requests. It reads no answer keys or model responses.
