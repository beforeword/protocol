# Single-use edits across local processes

[Русский](DURABLE.ru.md) · [Python host](durable.py) · [Tests](test_durable.py) · [Optional WebAssembly check](../../integrations/wasm/durable_wasm.py)

A local service can accept a grant in one process, finish an edit in another and reject a repeated comparison after restart. The processes share one private SQLite file. The trusted host chooses the session ID and scope, issues the grant and keeps the ticket private. A quote or a request containing the word “grant” has no such authority.

No learned word becomes what it names. This includes Beforeword, “accepted”, “complete” and every word in these instructions.

## Try the restart boundary

Use Python 3.11+ with SQLite 3.37+ on a POSIX local filesystem supporting SQLite locks. Run from the repository root. The example reopens the database before RETURN. The second check after RELEASE has no output.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from core.reading.durable import Ledger

with TemporaryDirectory() as folder:
    path = Path(folder) / "host.db"
    host = Ledger.create(path, capacity=1000)
    session = host.session("request-17", "account-9/turn-4")
    original = b"Archive [beforeword]  copy."
    operation = ("extract", {"left": "[", "right": "]"})
    if not session.halt(original, ttl=300)["accepted"]:
        raise RuntimeError("Original rejected")
    ticket = session.grant(*operation)
    if ticket is None or not session.resume(ticket, original, *operation)["accepted"]:
        raise RuntimeError("No edit available")

    resumed = Ledger(path).session("request-17", "account-9/turn-4")
    local = resumed.take(ticket)
    if not local["accepted"]:
        raise RuntimeError("No local result")
    candidate = b"beforeword"  # Separate synthetic fixture.
    checked = resumed.release(ticket, candidate, "stop")
    again = resumed.release(ticket, candidate, "stop")
    print(checked["step"], again["step"], again["output"])  # RELEASE HALT None
```

Use one stable ID for an upstream request across retries. Bind the scope to an authenticated account and turn. Keep IDs, scope and tickets off the model channel. A ticket is 32 random bytes. An application that must resume after restart must preserve the current ticket in trusted state. Never reissue a grant automatically after a lost reply.

## Decisions and limits

- HALT reserves the ID once. The source is strict UTF-8 up to 4,096 scalar values. GRANT returns a ticket for the exact bytes, operation and operands. RESUME checks that binding. TAKE computes a private RETURN. RELEASE checks a separately obtained completion once, requiring exact UTF-8 bytes and the literal finish reason `stop`. Empty output is distinct from no output. A wrapped result may contain 4,098 scalars.
- A fresh host decision can call `renew(ticket, op, args)` after RETURN or RELEASE. It retains the original and deadline, retires any pending comparison and returns a different ticket. A session permits up to 256 grants including the initial one. Use `cancel()` to close it, including when only local output was requested. The first cancellation returns true. A later cancellation returns false.
- Each call opens a connection and serializes writes with `BEGIN IMMEDIATE`. The host returns a receipt only after COMMIT with synchronous FULL, fullfsync enabled and a rollback journal. One concurrent transition wins. Late duplicates, stale tickets and mismatched scopes get no output and cannot invalidate the winner's next step. A bad proposal or candidate on a live ticket, a premature later step or a failed comparator closes the session. No API authenticates a person or determines where bytes came from.
- Cancellation and execution are ordered by the database. A cancellation that commits first prevents later use. A previous commit cannot be undone. A crash before commit rolls back. A crash after commit can lose the reply while the step remains spent. This provides at most one committed acceptance per step. It offers no guarantee of delivery, remote side effects or atomic network transmission.
- IDs and scopes are each 1–128 UTF-8 bytes. TTL is an integer from 1 to 86,400 seconds from HALT, default 300. Expiration uses the host wall clock. Time earlier than issuance also closes the session. The host must maintain a trustworthy clock. Call `ledger.expire()` to clear expired originals proactively.
- Capacity is fixed at creation, default 10,000 IDs and maximum 100,000. Closed IDs remain reserved to prevent replay. Cancellation and expiry clear logical source, ticket and edit columns. SQLite storage is plaintext. Deletion is not secure erasure. Plan the database lifetime and retention before deployment. Never restore an old copy into a live authorization stream.
- Use a private host-owned directory and a regular owner-only database file. Initialization is exclusive. Reopening never creates a missing database. File, lock, comparator configuration or capacity failures raise `Unavailable`. Stop that request without sending anything. There is no in-memory fallback. The configured lock wait is 0–30 seconds, exclusive at zero, default 2. Multiple machines, independent database copies, hostile processes with file access and filesystem rollback are outside the tested boundary.

## Optional local WebAssembly comparison

With Wasmtime 51.0.0 installed, provide `checker=check` at creation and on every reopen, where `check` is an instance of `integrations.wasm.durable_wasm.WasmCheck`. The host records the checker name and refuses an ordinary reopen without it. The supplied checker validates the pinned module digest and zero imports. Each RETURN starts an isolated, fuel-limited instance, computes the edit again and compares bytes before committing. A trap or disagreement closes the session. Storage, cancellation, turn identity and the final RELEASE decision stay in the Python host. Each worker must load trusted code.

## Reproduce

```sh
python3 -IB core/reading/test_durable.py -v
python3 -IB core/reading/replay_durable.py
python3 -IB core/reading/replay_durable.py --wasm
python3 -IB integrations/wasm/bench.py --count 5000 --disk 100 --wasmtime
```

The first two commands require no third-party Python packages. The suite races eight spawned processes at seven transitions and abruptly exits workers on each side of COMMIT. Each replay checks 1,706 rows and 8,068 steps, reopening the ledger at every session step. The 1,407 successful local returns also run in WebAssembly when selected. Four standalone maps use the Core record function. The fixture reader is for trusted JSONL test data. File synchronization can make these checks take several minutes.
