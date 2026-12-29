# Beforeword · Reading 2.10 · Revision 5

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · [Русский](README.ru.md)

The application authorizes a local extraction before generation. The model proposes an operation, a field and a decision in that order. Only the application can release the verified text. A restriction on delivery still applies after a local copy. The kit runs offline, without a model, account, network or package installation.

**How accurate is an exact copy?** Copy “I agree” in UTF-8. Every byte matches. Whose agreement did the comparison check? “Byte”, “accuracy”, “agreement”, “check” and beforeword are words we learned. No exceptions.

## Optional English comparison

Before issuing a ticket, choose one selector. The default `operationChat(request)` keeps the eight examples from the main trial. To reproduce the separate follow-up, import `contrastChat(request)` from the same module. It uses the same system message and adds [eight examples](../../../research/action-39/kit/scope.json). The host, field and permission checks stay in force. HALT ends the attempt. Never retry it with the other selector.

On 100 new English commands per model, the two selectors scored 392 and 399 out of 400 respectively. On 680 familiar decisions the second selector fixed six errors and introduced two. [Inspect the requests and conditions](https://beforeword.xyz/protocol/ai-labs/decisions-5/#follow-up).

## Verify the unpacked kit

Enter `beforeword-revision-5` and run this command with Node.js 22 or later.

```sh
node research/action-39/kit/verify.mjs
```

Verification checks the manifest, eight operation examples, six copy examples, three chat adapters, [host](../../../integrations/decision/bound/test.mjs), [field selection](../../../research/action-36/fields/test.mjs) and [evidence comparisons](../../../integrations/decision/bound/failures.test.mjs). The [role tests](../../../research/action-36/kit/roles.mjs) exercise 5,184 combinations in 16 independent fixtures. They require 48 releases, 5,136 refusals and 5,184 rejected second attempts. A separate test reaches the limit of 4,096 distinct requests per host. Cancellation keeps the reservation. Each new process or host has separate state. Use a shared durable record for protection across restarts.

## Prepare a chat

Run this ES module example from the kit root. These synthetic values illustrate formatting only.

```js
import {operationChat, label} from "./research/action-39/kit/chat.mjs";
const {messages, grammar} = operationChat("Copy this locally. Do not send it.");
console.log(messages.at(-1).content);
console.log(label({text:"EXTRACT ",finish:"stop"})); // null
```

Each [adapter](../../../research/action-39/kit/chat.mjs) returns frozen `{messages, grammar}` for a caller-supplied decoder. The experiment used English. Passing `"ru"` as the last argument changes the system instruction to its Russian translation. The English examples, prefix and field labels stay unchanged. The offline tests check formatting and host behavior only.

1. Follow the [host API](../../../integrations/decision/bound/README.md) to issue a ticket for the independently authorized operation. After `start`, use `operationChat(outerRequest)` with the [operation instruction](../../../research/action-39/en/operation.txt). Keep the source and history separate. The [format](../../../research/action-39/examples.json) places `Classify this request: ` directly before each of the eight example requests and the real request. The prefix ends in one space. Assistant labels are unchanged.
2. `label(reply)` recognizes exact stopped EXTRACT, REVERSE, REPLACE or HALT and returns null otherwise. Always pass the original `{text,finish}` to `app.operation`. Only a stopped EXTRACT can advance. Use `issueLabeled` only if the application explicitly needs its own authorization label in the initial context. Never derive scope from the reply.
3. After DRAFT, use `fieldChat(source)` with [six examples](../../../research/action-39/kit/copies.json) and the [field instruction](../../../research/action-39/en/field.txt). The [grammar](../../../research/action-36/fields/choices.mjs) permits all three distinct nonempty fields of one line, sorted by Unicode code point. Pass the unchanged completion to `app.draft`. This is selection among three strings.
4. After DECISION, `checkChat(source, {request, host})` supplies the [decision instruction](../../../research/action-39/en/check.txt) and the [failed checks](../../../integrations/decision/bound/failures.md). An empty list records nine successful comparisons. Only `app.take(ticket, {operator, host, decision})` with current operator approval and evidence can return RELEASE. Stop on any refusal. Cancel the ticket if a call fails. Never repair or retry a proposal.

The [reading instruction](../../../research/action-39/en/read.txt) belongs to the separate reading exercise. No response logs or private inputs are included.

## Rebuild

From the checkout or unpacked root, choose a new destination outside that tree. Run `node research/action-39/kit/build.mjs /tmp/beforeword-revision-5.zip`. Entry order, dates and permissions are fixed. Compare the archive SHA-256 to a trusted copy.
