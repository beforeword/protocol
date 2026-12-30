# Beforeword 2.13 · A time window for one local copy

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · [Русский](README.ru.md)

A request covers a single local copy of `[I agree]` from time 10 up to time 20. Two requests have distinct IDs and the same time window. The first releases a copy at 19. The second returns HALT at 20. Copying “I agree” establishes no consent.

**No learned word becomes what it names. No exceptions.** This includes “exception”, “permission”, “time”, HALT, RESUME, Core, beforeword and every word here.

## Run locally

From this directory, run `node --test test.mjs` with Node.js 22.24. The [tests](test.mjs) use temporary SQLite files, the WASM kernel, synthetic grants, simulated clock readings and independent worker connections. No network connection is needed.

Run this example with `node --input-type=module` from the same directory.

~~~js
import {mkdtempSync, rmSync} from "node:fs";
import {tmpdir} from "node:os";
import {join} from "node:path";
import {initializeLedger, openTimedCopy} from "./index.mjs";
import {sample, reply} from "../literal212/fixtures.mjs";

const dir = mkdtempSync(join(tmpdir(), "beforeword-demo-"));
const file = join(dir, "ledger.db");
initializeLedger(file);
let now = 10;
const app = openTimedCopy(file, () => now);
try {
  for (const end of [19, 20]) {
    const d = sample("local", "demo-" + end, "I agree");
    const k = app.begin(d.input, d.scope, {from:10, until:20});
    if (!k || app.operation(k, reply("EXTRACT")).step !== "DECISION")
      throw Error("Request stopped");
    now = end;
    console.log(app.take(k, d.proof));
  }
} finally {
  app.close();
  rmSync(dir, {recursive:true, force:true});
}
~~~

## Application contract

- Provision a [persistent private ledger](../durable/README.md) once. Use the same absolute file path across workers and restarts. The example removes only its temporary ledger.
- Use the [local scope and proof fields](../literal212/README.md) with `mode: "local"` and `operation: "EXTRACT"`. Only the application can supply trusted authorization, time, source, receipt and live scope. Keep the ticket private. A model reply alone cannot grant a release.
- Pass exactly `{from, until}` to `begin(input, grant, period)`. Both values and the synchronous clock reading must be nonnegative safe integers in the same unit. The default clock is `Date.now` in milliseconds. The interval is `from <= now < until`. The host snapshots its endpoints at issue.
- The clock is sampled at issue and on entry to `take(ticket, proof)`. A failed or regressing reading stops the attempt. The last valid reading belongs to the open connection. An intermediate `DECISION` contains no output. SQLite commit and any later delivery can occur after the final sample. A strict delivery deadline requires a separate application check.
- On timeout use `cancel(ticket)`. A trusted connection can call `revoke(request)` before commit. Revocation and release compete for one SQLite transition. Only a committed `RELEASE` exposes the local selection. Reject HALT, missing tickets and exceptions. A recognizable request identity can remain occupied after denial or interruption. Authenticate and synchronize application state through commit.
