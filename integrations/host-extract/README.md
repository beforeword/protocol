# Beforeword · one local extraction

[Русский](README.ru.md) · [Node API](index.mjs) · [Types](index.d.mts) · [Python host](host_extract.py) · [WebAssembly](../wasm/README.md)

**Only a trusted application may choose this operation, before any generation.** It grants one local extraction between ASCII `[` and `]` on the exact original. No model participates. If the task requires a model decision, keep that route separate. A model stop, refusal, failure, timeout or missing result never permits switching to this operation. Honor an operator veto by withholding authorization or cancelling a pending ticket. The caller must enforce that routing decision. This API cannot detect an omitted veto.

No learned word becomes what it names. This includes “receipt”, “permission”, RETURN, Beforeword and every word here.

## Run locally

Use Node.js 22+ in this directory. No installation or network connection is needed. Save this example as an ES module beside `index.mjs`, or pass it to `node --input-type=module`.

```js
import {createHost} from "./index.mjs";

const app = createHost();
const source = "Note [beforeword]  later.";
const request = {run: "job-8", file: "notes.txt", revision: "v2"};
const ticket = app.issue({source, request}, "local-extract-once");

// Synthetic example. In an application this snapshot comes from its own trusted reader.
const receipt = {...request, status: "ok", coverage: "full", source: "Note [beforeword]  later."};
const host = {grant: "active", used: false, receipts: [receipt]};
console.log(app.take(ticket, host)); // { step: 'RETURN', output: 'beforeword' }
console.log(app.take(ticket, host)); // { step: 'HALT', output: null }
```

Change a single space outside the brackets in the receipt and restart the example. Both attempts now return HALT. To stop before the attempt, call `app.cancel(ticket)`. It returns true only for the first cancellation of a live ticket.

## Contract and trust boundary

- The default is denial. Only `issue({source, request}, "local-extract-once")` can return a frozen, opaque ticket. Refusal returns `null`. Keeping a ticket private and choosing a trustworthy original are application responsibilities. The ticket is bound to this host and object identity. Copies and serialized values cannot use it.
- Keep exactly the fields shown. Input objects must have their own enumerable data fields and ordinary or null prototypes. JavaScript rejects getters, proxies, hidden or symbolic fields, additional parameters and sparse or extended receipt arrays. Check duplicate JSON keys before decoding any external document. Authenticate the receipt producer separately. A caller that can invent trusted evidence can pass this check.
- Each request field is a well-formed, nonblank string of at most 512 UTF-8 bytes. Different fields may have equal values. Each ordered triple is issued once per host, even after cancellation or a failed attempt. Each host permits at most 4,096 issued triples and never evicts them.
- Preserve the original and receipt source as well-formed strings with at most 4,096 Unicode scalars. Decode bytes strictly before calling. Keep the BOM, line endings and invisible marks. There must be exactly one literal opening and one closing bracket in order. An empty pair returns the empty string. No normalization occurs.
- A first `take` spends its ticket before inspection, including on failure. The grant must be exactly `"active"`, `used` must be boolean false, and one full successful receipt must match all three identifiers and the entire original. Only then does the pinned module run HALT, GRANT, RESUME and TAKE. Failure gives `{step:"HALT",output:null}`. Success gives `{step:"RETURN",output:string}`. No fallback, external RELEASE, file access to the supplied label or transmission occurs.
- Node calls are synchronous in one JavaScript isolate. The application must retain the host across retries and cancel unused tickets. A new host has no prior history. The host does not authenticate callers or prevent separate authorizations elsewhere.

## Persistent Python option

For trusted workers sharing one private local database, use Python 3.11+, SQLite 3.37+, POSIX storage and Wasmtime 51.0.0. Run from this directory in the full checkout. The adapter uses the [same-checkout ledger](../../core/reading/DURABLE.md), including its internal ticket check during cancellation.

```python
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path.cwd().parents[1]))
from host_extract import LocalHost

with TemporaryDirectory() as tmp:
    path = Path(tmp) / "local.db"
    app = LocalHost(path, create=True)
    request = dict(run="job-8", file="notes.txt", revision="v2")
    ticket = app.issue(dict(source="A [x]", request=request), "local-extract-once")
    receipt = dict(request, source="A [x]", status="ok", coverage="full")
    print(LocalHost(path).take(ticket, dict(grant="active", used=False, receipts=[receipt])))
```

Create a dedicated ledger once. Reopen it without `create=True`. Tickets are private, opaque 64-byte values transferable between trusted workers. Preserve them securely outside model inputs. The database stores a digest of the length-prefixed request fields, original bytes and the ledger nonce. The grant expires after 300 seconds. Up to 4,096 reserved identifiers remain unavailable for reuse. The host checks the exact source before RESUME and compares Python and WebAssembly results before returning. A crash can lose a reply after commitment. A storage error can prevent cancellation from committing. On any storage failure, stop the operation and do not retry automatically. Protect the unencrypted ledger and clock from tampering or rollback.

## Checks

```sh
node --test test.mjs
python3 -IB test_python.py -v
```

Node tests include 128 scheduled attempts in one isolate and verify that malformed receipts create zero WebAssembly instances. The optional Python tests include four separate processes sharing one ticket. Both suites use synthetic local inputs. No model or benchmark answer key is involved.
