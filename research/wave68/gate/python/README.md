# beforeword · Action Gate 1.0

One host approval, one attempt. Inspect a pinned local file or release a completed reply byte for byte. A model can write “I checked the file.”, reproduce a digest or emit a whole JSON receipt. None of those strings can stand in for the private ticket. The same limit applies to every learned word, including “checked”, “HALT”, “beforeword” and this explanation.

## Offline installation

From a directory containing the verified wheel, using Python 3.11+ in a virtual environment.

```sh
python3 -m pip install --no-index --no-deps ./beforeword_action_gate-1.0.0-py3-none-any.whl
python3 -m beforeword_action_gate demo
```

The bundled demo uses a local sample. Five attempts yield three stops and two callback invocations of 20 and 10 bytes. It requires no network, credentials, model or runtime dependencies.

## Controller integration

```python
from beforeword_action_gate import bind_file, bind_reply

# Host-only values. Run these steps only after approving each operation.
inspection = bind_file("INSPECT_SNAPSHOT", absolute_path, pin, lambda data: inspect(data))
inspected = inspection.run(inspection.request())

release = bind_reply("RELEASE_EXACT", expected, lambda data: deliver(data))
ticket = release.request()
sent = release.run(ticket, dict(status=status, finish_reason=finish_reason, answer=answer))
```

Use an ordinary synchronous Python function, a string path, a plain dict for the completion and immutable built-in bytes for both inputs. The callback receives the original answer bytes. No text conversion, normalization, punctuation change or partial release occurs.

## Contract

- Only the trusted controller constructs bindings, chooses callbacks and calls `request()` once. Keep it and its ticket private. Every attempt consumes the binding before any callback. Another request, a wrong ticket, missing fields, unexpected arguments or a preflight failure stops the attempt. Use `revoke()` to cancel before use. Separate operations need separate approvals.
- Files must have an approved absolute path, a separate trusted lowercase SHA-256 pin, one hard link and at most 1 MiB. POSIX only. Directory components and filesystem must be trusted. The host checks identity at approval and before and after reading, refuses final symlinks and passes the verified snapshot. Consume it directly. A path can change after verification.
- For replies, the host fixes expected bytes independently and buffers the complete response before any output. Pass exactly `status` equal to `ok`, `finish_reason` equal to `stop` and the entire `answer` from a trusted transport adapter. The adapter must reject partials, refusals and tool calls. Never parse these fields from model text. An empty answer can match an empty target. Both inputs are capped at 1 MiB. The application enforces that cap while receiving.
- Each receipt contains `status: RECORD_ONLY`, `authority: NONE`, `finalMeaningAllowed: false`, the operation, decision and invocation flag. `HALT` with `invoked: false` means zero calls. `HALT` with `invoked: true` means the callback threw and effects may remain. `RETURNED` means it returned normally. The return value is discarded. A receipt cannot establish any later event.
- The host must enforce these checks on every relevant path. They do not establish truth, authenticate a transport, choose safe actions, sandbox hostile code or coordinate retries between bindings or processes.

[Protocol](https://beforeword.xyz/protocol/) · [Audit and tests](https://github.com/beforeword/protocol/tree/main/research/wave68/gate/) · [License scope](https://github.com/beforeword/protocol/blob/main/LICENSE.md)
