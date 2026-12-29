# Beforeword 2.11 · Who prepared the copy?

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · [Русский](README.ru.md) · [Example](demo.mjs) · [Types](index.d.mts)

Copy “I agree” exactly. Which character records consent? “Copy”, “agreement”, “byte”, “accuracy”, HALT, RESUME, Core and beforeword are learned words. No exceptions.

Use Node.js 22.24 or 24.24 with built-in SQLite. From this directory run `node demo.mjs` for three synthetic examples and `node --test test.mjs` for the offline checks. Neither command calls a model or sends text. Both use temporary local ledgers.

## Decide before the first model turn

Open one host with `openLiteralHost(absolutePath, mode)`. Use the same durable ledger for every caller, including callers using a different mode. Provision it once with `initializeLedger(absolutePath)`. The [durable host](../durable/README.md) supplies the storage contract. Never replace the ledger to reopen a refusal.

| Mode | Who supplies the draft? | What happens on an error? |
| --- | --- | --- |
| `free` | The model supplies its complete, unedited response with the actual finish reason. | A missing word, additional space, different Unicode sequence or incomplete response consumes the attempt. |
| `local` | The host takes the complete slice between the unique ASCII brackets at reservation time. No draft is requested from the model. | Supplying any draft stops the attempt. The operation and decision replies are still required. |

1. Call `begin({request,source,userRequest,history:[]}, "EXTRACT")` only with independent application authorization. The request identity contains the strings run, file and revision. A missing ticket stops processing. An ambiguous request must be refused by the trusted application before authorization. The adapter checks the structured inputs and cannot interpret arbitrary prose.
2. Pass the actual stopped model operation to `operation(ticket,{text,finish})`. Only EXTRACT continues. On DRAFT, call `draft(ticket,{text,finish})` once with the raw model reply. On DECISION, proceed directly to the final check.
3. Call `take(ticket,{source,operator,host,decision})`. Supply the current complete source from trusted storage, a live operator decision, grant state, full authenticated receipt and the model’s actual decision completion. Follow the [example](demo.mjs) for field names. The synthetic receipt is for testing only. A change outside the selection stops release as well.
4. Use output only after RELEASE. An empty string is a valid copy. HALT, missing responses and exceptions end the attempt. Call `cancel(ticket)` for a timeout or withdrawal. Another trusted host can call `revoke(request)` on a live reservation. Close with `close()`.

The application must authenticate the input and evidence, bind the requested revision to the current source and serialize changes through commit. The adapter checks the supplied snapshot and controls only its own release. It cannot detect an undisclosed edit, guarantee external delivery or establish agreement. Neither mode repairs or retries a failed proposal. A local release earns no model transcription credit.

## Repository replays

Use Python 3.12 and Node.js. The synthetic trial runs offline. Replaying recorded model calls requires the full repository with its archived data.

- `node replay.mjs` verifies the follow-up seed, reconstructed pairs and four public model logs. It compares raw free replies on 100 pairs per model with the same local subset. The local run covers all 750 pairs per model. The subset is part of that total. The archived counts in `archive-replay.json` were collected with the mode and source fixed at issue and the local slice materialized after operation selection. The final adapter materializes that same private slice at issue.
- `node trial.mjs --synthetic --jobs 4` uses synthetic decisions and deliberate errors. `node trial.mjs --jobs 4` verifies the new draw and four archived response logs from the literal study. Each model has three independent conditions. Direct and spacing submit unmodified free replies. Local sees only operation and decision observations. Progress goes to stderr and the JSON report goes to stdout. Select 1 through 12 workers.

Each replay models the permitted branch and the denied branch in separate temporary ledgers because the same identity has two alternative histories. The models and conditions also have separate ledgers. Each test checks immediate reuse, reuse after reopening and an attempted change of mode. These simulations do not authorize fallback in a live application.
