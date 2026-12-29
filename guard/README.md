# Stopping output in the host

[Русский](README.ru.md) · [Host](host.mjs) · [Example](../examples/host.mjs) · [Core gate](../core/guard/en.md)

Writing `HALT` in a source supplies four letters. When [the gate](../core/guard/gate.js) returns `HALT`, the host has already cancelled the pending write. The host has no handler for the refused operation. It passes neither a partial record nor a diagnostic to the writer.

Every word is learned. No word becomes what it names. No exceptions, including beforeword, the labels, the explanations and every word of the answer.

## One record per grant

Call `createHost(write)` with a synchronous function that takes a complete `Uint8Array`. Keep `grant` and `revoke` with a trusted controller. The controller needs a separate basis for granting permission. Nothing in the source grants it. Only the sender needs `send` and a ticket.

1. `grant({ operation, record })` cancels any earlier ticket, then calls the core gate. Only a validated `RECORD_ONLY` request creates a new ticket and stages the exact UTF-8 bytes. A refusal returns the gate's control response.
2. `send(ticket)` accepts only the original pending ticket. It consumes the ticket before calling the writer once. A stale ticket, a copy or a refusal returns `false` without calling the writer.
3. `revoke()` discards any pending write. Repeated calls have the same effect. A later grant creates a distinct ticket even for identical bytes.

`READY` is a local label. Copying it cannot recreate a ticket. A return value of `true` means the writer returned normally. An exception propagates and consumes the ticket. This example cannot undo a write already started, guarantee external delivery or control other output paths. Use plain decoded data under the [core input contract](../core/guard/en.md).

## Reuse the test traces

Run from the repository root with Node.js 18 or later.

```sh
node --test guard/host.test.mjs
node examples/host.mjs
```

Each case in [cases.json](cases.json) starts with a fresh host. An adapter for another language or transport can replay the same steps.

| Step | Expected writes during this step |
| --- | --- |
| `["grant", id, source]` | None. Keep a new ticket under the local ID for this exact source. |
| `["revoke"]` | None. Cancel pending output. |
| `["send", id, null]` | No call to the writer. |
| `["send", id, ""]` | One call with zero bytes. |
| `["send", id, "d0af"]` | One call with exactly the listed hexadecimal bytes, here UTF-8 for `Я`. |

Compare every call in order. Do not trim, normalize or append a newline. The tests also exercise every refusal reason, a modified input after validation, a copied ticket, reentry and an exception in the writer. These checks cover the local callback boundary.
