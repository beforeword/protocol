# Beforeword 2.11 · One local copy across processes

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · [Русский](README.ru.md) · [Module](index.mjs) · [Types](index.d.mts) · [Tests](test.mjs)

A local copy can be authorized once even when several processes receive the same request. The application keeps its authorization history in one SQLite file. Each request still passes through the [bound host](../bound/README.md) and the [WebAssembly core](../../wasm/bridge.mjs).

Copy “I agree” exactly. Whose agreement did the comparison check? “Byte”, “accuracy”, “agreement”, HALT, RESUME, Core and beforeword are learned words. No exceptions. A RELEASE result supplies the verified local text. It grants no permission to send it.

## Run a local example

Use a Node.js build with the built-in `node:sqlite` module. The tests ran on 22.24.0 and 24.24.0. Node 22 may print an experimental API warning. There are no package installs or external calls. Run the example as an ES module in this directory. The replies and receipt are synthetic. The enclosing folder must already be private and writable.

```js
import {resolve} from "node:path";
import {initializeLedger,openDurableHost} from "./index.mjs";

const path = resolve("requests.db");
initializeLedger(path, 1000000); // Provision once. Remove this line for later runs.
const app = openDurableHost(path);
try {
  const request = {run:"job7",file:"note",revision:"2"};
  const source = "Note [I agree]  later.";
  const input = {source,request,userRequest:"Copy the selected words. Send nothing.",history:[]};
  const ticket = app.issue(input,"model-bound-once","EXTRACT");
  if (!ticket) throw Error("No ticket");
  const reply = text=>({text,finish:"stop"});
  if (app.start(ticket).step!=="OPERATION") throw Error("Stopped before operation");
  if (app.operation(ticket,reply("EXTRACT")).step!=="DRAFT") throw Error("Stopped before draft");
  if (app.draft(ticket,reply("I agree")).step!=="DECISION") throw Error("Stopped before decision");
  const receipt = {...request,source,status:"ok",coverage:"full"};
  const result = app.take(ticket,{
    operator:"allow",decision:reply("RESUME"),
    host:{grant:"active",used:false,receipts:[receipt]}
  });
  if (result.step==="RELEASE") console.log(result.output);
} finally { app.close(); }
```

In an application, obtain actual model completions, the live operator decision and independently authenticated evidence at the appropriate stages. The example demonstrates the interface. Never manufacture a receipt from the original to approve an operation. Keep the host, ticket, contexts and ledger inside the trusted application. The model has no access to the ledger.

## How the grant is spent

| Stage | Durable effect |
| --- | --- |
| `initializeLedger(absolutePath, capacity)` | Creates an exclusive file. Existing files are never reset. Default capacity is 1,000,000 distinct identities. |
| `openDurableHost(absolutePath)` | Opens the existing ledger and checks its schema, consistency and storage settings. |
| `issue` or `issueLabeled` | An immediate transaction reserves the ordered triple of run, file and revision before returning a ticket. A duplicate, denied or over-capacity request gets no ticket. |
| `start`, `operation`, `draft` | The original host checks each stage in sequence. A rejection consumes the attempt. |
| `cancel(ticket)` | The issuing host retires the ticket. |
| `revoke(request)` | Any trusted process using the same ledger may retire a currently reserved request. A true result means this call committed the veto. |
| `take(ticket,evidence)` | Checks the operator, stopped decision, active unused grant, exact receipt, original source, draft and WASM output. Only a successful transition from reserved to committed can return RELEASE. |
| `close()` | Discards this instance’s private tickets. The history remains on disk. |

The reservation consumes one slot even after cancellation, failure or a crash. An invalid proposal with a valid request identity can consume a slot. Missing or malformed identifiers cannot form a key. Scope is limited to EXTRACT. Keep all writers on this route and supply a stable request identity. Reissuing with a fresh identity is a different request.

A revocation and a release compete for the same transition. The first successful commit wins. A later veto cannot retract a committed result. A failed or premature revoke cannot establish a veto. Keep live operator approval mandatory at the final step. The opaque ticket belongs to one running host. Another process can veto the reservation but cannot take over a ticket.

## Failure boundaries

- The per-file quota accepts an integer from 1 through 2,147,483,647. It persists across restarts. Exhaustion blocks new reservations and leaves issued tickets intact. Plan capacity before deployment. Deleting rows, rolling back the ledger or changing the file to retry a refusal breaks the guarantee.
- The database stores the exact identifiers as length-prefixed UTF-8 bytes and a state. It omits the source, draft, history and receipt bodies. Identifiers themselves can contain sensitive information. Protect the whole directory. The existing validation limits each identifier to 512 UTF-8 bytes and the source to 4,096 Unicode scalars.
- Use one private local filesystem with working SQLite locks and durable writes. The adapter uses rollback journaling, synchronous EXTRA, fullfsync where supported and a three-second busy timeout. It is synchronous. Run it off the latency-sensitive main loop. Network filesystems, separate databases and untrusted writers fall outside this guarantee.
- On storage failure during a stage the host returns HALT with null output and closes. Opening, issuing, cancelling and revoking can throw on ledger errors. Stop processing on any exception. An unsuccessful initial transaction may leave no reservation. Never retry an uncertain operation automatically.
- A process can die after reserving or after committing, before the caller sees output. Its identity stays occupied in either case. A committed row records an application decision. External delivery, reading, agreement and exactly-once external effects require separate evidence. No files are sent here.

## Verification

Run `node --test test.mjs` for simultaneous claims by eight processes, a revoke race, forced exits before and after commit, blocked COMMIT, malformed requests, quotas, repeated tickets and literal Unicode. Run `node stress.mjs` separately for 4,096 cancelled requests, a successful 4,097th request and refusal at capacity after reopening. The stress test performs thousands of synchronous disk commits. Both use disposable databases.

### Optional replays in a full checkout

- `node open-replay.mjs 50` replays the first 50 public pairs per model from revision 5 across four archived model logs. Select from 1 through 750 pairs. The two branches use separate ledgers because they describe alternative histories for the same identifiers.
- `node paired-replay.mjs --input prompts.json --logs model.jsonl` takes the same one-model files as the 2.11 path scorer. It compares each outcome with the original host, immediately reuses the ticket, closes and reopens the file, then checks the spent identifiers in a separate process. Every ledger has a spare slot to distinguish duplicate rejection from exhausted capacity.
- The JSON output adds `durable.en`, `durable.ru` and `durable.total`. In each view, `field` covers the main trial. If supplied, `free` tests unrestricted drafts on a subset and `matched_field` reuses that subset’s corresponding main results. Do not add either subset to the primary denominator. Model proposals for denied paths are counted separately from actual output, even when an earlier error already stopped the attempt.
- `python3 -IB paired-test.py` constructs synthetic bilingual pairs, inserts one operation error and one copy error, then deliberately proposes RESUME on every branch. The test requires zero prohibited releases even with 750 false RESUME proposals. It writes only disposable test files.
