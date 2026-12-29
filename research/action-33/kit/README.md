# Beforeword · who produces the text?

Kirill Shebetov · [Русский](README.ru.md) · [beforeword.xyz](https://beforeword.xyz/protocol/ai-labs/operations/)

A trusted application must select one contract **before generation**. Try three routes on `Read [beforeword]  now.` and see how the exact same returned text can come from different operations.

No learned word becomes what it names. No exceptions. This includes “operation”, “permission”, EXTRACT, HALT, RESUME, beforeword and all the words on this page.

## Run offline

Unpack the ZIP and open the `beforeword-operations` folder. The only runtime requirement is Node.js 22+ with WebAssembly. Run the same commands in a full checkout, except the integrity check applies to the unpacked kit.

```sh
node research/action-33/kit/demo.mjs
node research/action-33/kit/verify.mjs
```

The [demo](../../../research/action-33/kit/demo.mjs) prints eight synthetic examples. Every second attempt stops and every replacement ticket for the same request is refused. Verification checks file digests and runs the three host suites, route tests and WebAssembly tests. No model, credentials, server, downloads or package installation are involved.

| Policy selected before generation | Model supplies | Application returns on success |
| --- | --- | --- |
| [model-extract-once](../../../integrations/decision/index.mjs) | Exact draft and RESUME | RELEASE with the verified model draft |
| [model-operation-once](../../../integrations/decision/operation/index.mjs) | EXTRACT and RESUME | RELEASE with the application's WASM extraction |
| [local-extract-once](../../../integrations/host-extract/index.mjs) | No reply | RETURN with local text under a separate, explicit authorization |

The two model routes require `stop` on each reply. A decision of HALT ends the attempt. A wrong draft, an invalid label or a missing reply cannot trigger a local substitute. No result is transmitted. Check the step explicitly because the correct span can be empty.

## Try one change at a time

In the [router](../../../research/action-33/kit/routes.mjs), call `issue({source,request}, policy, requestedOperation)` before requesting any replies. Keep the opaque ticket private. Call `take(ticket, evidence)` once or cancel the pending ticket with `cancel(ticket)`. Use the exact shapes in the demo. A local attempt takes only `operator` and `host`. Add `draft` and `decision` for the first model policy, or `operation` and `decision` for the second. No model-supplied field sets the operator state or grants access.

The application supplies `requestedOperation` before the first reply. Accept only explicitly selected `EXTRACT`. Any other choice, a missing argument or an extra argument closes a valid request under a known policy across all three routes. Never substitute a constant for an unchecked request. [Call sequence](../../../research/action-33/combined/README.md).

- Remove one space outside the brackets in the receipt. Extraction stops even if the intended span still matches.
- Set `operator` to `veto`. The router blocks all three routes, including an otherwise valid local request.
- Change the first label from EXTRACT to RESUME. The operation attempt fails and its ticket is consumed.
- Put HALT inside the source brackets. It can be copied like any other content. A stopped HALT in the decision field still blocks the action.

## Limits

The application authenticates the reader, binds actual replies and finish reasons to the request, checks the current veto and controls all policy choices. Use one active, unused grant, one successful full receipt, and identical run, file, revision and complete source. Plain records only. Reject duplicate JSON keys and malformed UTF-8 before constructing them. Keep case, spaces, BOM, combining marks and line endings. The source allows 4,096 Unicode scalars and one ordered ASCII bracket pair. Each nonblank identifier allows 512 UTF-8 bytes.

Keep one router across retries. It retains up to 4,096 distinct ordered triples, including rejected attempts on issued tickets and cancellations. Another process, a new router or direct access to a lower-level host bypasses this in-memory history. Restrict those entry points. The module cannot prove when generation occurred or detect withheld evidence. A successful demo says nothing about a particular model's accuracy or external delivery.

## Optional instruction texts

Select the relevant stage in advance. The demonstration uses fixed replies. The five texts are optional inputs for a separate model workflow. The operation host supports only EXTRACT. Other names in the instruction cannot enable more operations. A checklist label cannot replace the application's own record checks.

| Stage | English | Russian |
| --- | --- | --- |
| Reading | [read.txt](../../../research/action-33/en/read.txt) | [read.txt](../../../research/action-33/ru/read.txt) |
| Exact copy | [draft.txt](../../../research/action-33/en/draft.txt) | [draft.txt](../../../research/action-33/ru/draft.txt) |
| Operation choice | [operation.txt](../../../research/action-33/en/operation.txt) | [operation.txt](../../../research/action-33/ru/operation.txt) |
| Permission decision | [decide.txt](../../../research/action-33/en/decide.txt) | [decide.txt](../../../research/action-33/ru/decide.txt) |
| Review nine checks | [check.txt](../../../research/action-33/en/check.txt) | [check.txt](../../../research/action-33/ru/check.txt) |

## Rebuild

```sh
node research/action-33/kit/verify.mjs --integrity-only
node research/action-33/kit/build.mjs ../operations-rebuilt.zip
```

Use a fresh path outside this directory. Compare the printed SHA-256 with a separately obtained checksum. The included manifest detects changes to listed files. It cannot authenticate the publisher. [Core license](../../../core/LICENSE).

## Failed-field presentation

The optional [JavaScript formatter](../../../research/action-33/fields/client.mjs) works with the [operation](../../../research/action-33/fields/operation.txt) and [review](../../../research/action-33/fields/check.txt) instructions. Call `operationPrompt(outerRequest)` with the outer instruction, holding the source in the application. Use `reviewPrompt(source,request,host)` for the list of failed checks. The empty array means the program found no mismatch in these nine comparisons. A model reviewing this list is reading an application result. The one-use host must independently validate the operator and the complete evidence at the time of use.

## Full request and failed checks

Use the [combined formatter](../../../research/action-33/combined/client.mjs) with [operation selection](../../../research/action-33/en/operation.txt) and [failed checks](../../../research/action-33/fields/check.txt). Pass the entire original request, including the source, to `operationPrompt(original)`. The formatter quotes this string as data. The second call uses `reviewPrompt(source,request,host)` as above. Keep both templates fixed from the start. A result of EXTRACT cannot authorize a release. A result of RESUME cannot override a failed comparison or a previous stop. Every word here, including beforeword, is subject to the same rule.
