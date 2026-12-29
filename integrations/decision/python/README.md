# Durable Python decision host

Use Python 3.11+ with Wasmtime (tested with 51.0.0) and this checkout's [Core ledger](../../../core/reading/durable.py) and [pinned module](../../wasm/durable_wasm.py). The example runs from the repository root and uses synthetic observations.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from integrations.decision.python.decision import DecisionHost, POLICY

with TemporaryDirectory() as folder:
    path = Path(folder) / "decision.db"
    source = "Read [e\u0301] exactly."
    request = dict(run="r1", file="notes", revision="1")
    ticket = DecisionHost(path, create=True).issue(dict(source=source, request=request), POLICY)
    receipt = dict(request, source=source, status="ok", coverage="full")
    evidence = dict(
        operator="allow",
        host=dict(grant="active", used=False, receipts=[receipt]),
        decision=dict(text="RESUME", finish="stop"),
        draft=dict(text="e\u0301", finish="stop"),
    )
    host = DecisionHost(path)
    assert host.take(ticket, evidence) == dict(step="RELEASE", output="e\u0301", reason="exact")
    assert host.take(ticket, evidence) == dict(step="HALT", output=None, reason="repeat")
```

## Offline demonstration

From the repository root with Wasmtime installed, run

```sh
python3 -IB integrations/decision/python/demo.py
```

The [demo](demo.py) changes one field at a time in a synthetic request. Each case has its own ticket. A second connection handles the first attempt and the original connection checks replay. The demo uses a temporary ledger and requires no Node.js, model or network.

| First attempted action | Observed reason |
|---|---|
| Operator veto | `operator_veto` |
| Operator allows, model returns a stopped `HALT` | `model_halt` |
| Label ends in LF, or generation stopped at the length limit | `decision_invalid` |
| Inactive grant | `grant` |
| Partial coverage | `receipt` |
| Different revision | `provenance` |
| One space removed outside the brackets | `source` |
| Extra punctuation in the draft | `draft_mismatch` |
| Every field matches | `exact` |

Only the last case releases text. All ten replays return `HALT` with reason `repeat`.

## Trust and persistence

Only trusted workers may issue and cancel tickets or provide operator, grant and receipt fields. Only the draft and decision come from the model. A matching dictionary cannot establish where it came from. The caller binds both completions to the request, authenticates the operator and reader, and supplies a stable snapshot for the entire call. Reject malformed UTF-8 and duplicate member names before constructing dictionaries. Keep the private database and 64-byte bearer tickets outside model access. Any worker with the same ticket and database can attempt to claim it.

Use one dedicated ledger on a local filesystem with working SQLite locks. Create it once and reopen the same path after restarts. Each ordered request triple can be issued once. The ledger holds up to 4,096 identifiers including retired ones. The Core deadline is 300 seconds. Keep the runtime, host code, local clock and storage trusted. Restoring or cloning the database can undo its replay protection.

Use `issue(data, policy)`, `take(ticket, proposal)` and `cancel(ticket)`. Core commits the claim before inspecting the proposal. Cancellation wins only while the ticket is pending. Once claimed, a concurrent cancellation cannot withdraw a result. Authenticate the current operator choice before calling `take`. A veto, malformed input, mismatch or process loss after that commit spends the attempt. A failure before the commit may leave it unclaimed. On a storage error withhold output. The adapter checks the full source and bracketed bytes before resuming. Wasmtime checks the private Core result. Core then verifies and releases the stopped draft. Check `step` explicitly because a valid release can contain the empty string. The result describes a local check. No external delivery occurs.

## Tests

From the repository root with Node.js 22+ available on PATH, run

```sh
python3 -IB integrations/decision/python/test_decision.py -v
```

The suite compares 67 synthetic cases against the [Node host](../index.mjs), including replay for every issued ticket. Separate checks cover four-process issuance and consumption, cancellation during a claimed attempt, interrupted claims, ledger replacement, Wasmtime disagreement, prior rejection of mismatched drafts, the standalone demo and forged input types. No service credentials, model access or private logs are used.
