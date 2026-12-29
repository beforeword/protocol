# beforeword · Before the callback

[Русский](README.ru.md) · Node.js 22+ · Python 3.11+ · POSIX · standard libraries

“I checked the file.” Give that sentence to `run` and the callback gets zero calls. Put the very same sentence in an independently pinned file and the host may inspect its bytes. The sentence has no role in the decision. No learned word is exempt, including “checked”, “HALT”, “beforeword” and every word in a receipt.

## Integration

Keep all code below in the trusted controller. It chooses one approved absolute path, a lowercase SHA-256 digest from an independent manifest and an ordinary synchronous function. Only call `request()` after the controller authorizes this particular inspection. Keep both functions and the returned ticket private. Never forward model fields to the constructor or expose these methods as model tools.

```js
import { bindFile } from './action.mjs'
const host = bindFile('INSPECT_SNAPSHOT', path, pinned, bytes => inspect(bytes))
const receipt = host.run(host.request())
```

```python
from action import bind_file
host = bind_file("INSPECT_SNAPSHOT", path, pinned, lambda data: inspect(data))
receipt = host.run(host.request())
```

1. `request()` pins the regular file’s device, inode, size and modification and change times. Calling it twice cancels the ticket. `revoke()` cancels an unused binding.
2. `run(ticket)` consumes the only attempt before reading. Only the identical in-process object works. A string, digest, JSON log, copied ticket or “PASS” yields `HALT`. Start a fresh binding only on fresh host approval.
3. The host opens with `O_NOFOLLOW`, checks identity, reads up to 1 MiB, verifies the digest and rechecks the descriptor and path. The synchronous callback gets exactly those bytes once. Use that snapshot directly, without reopening the path.

| Receipt | Callback calls in this attempt |
| --- | --- |
| `HALT`, `invoked: false` | 0, including failed checks, missing approval and replay |
| `RETURNED`, `invoked: true` | 1, callback returned normally |
| `HALT`, `invoked: true` | 1, callback raised an exception. Previous effects may remain |

The return value is discarded. Every receipt stays a record with `status: RECORD_ONLY`, `authority: NONE` and `finalMeaningAllowed: false`. It cannot authorize another action or establish a later event.

Scope is one binding in one trusted process with a trusted directory tree and local filesystem. Keep callbacks synchronous. Node passes a mutable Buffer and Python passes bytes. This does not isolate hostile code in the same process, prevent paths changing after the check or coordinate retries across restarts. The host remains responsible for approvals, pins and callback behavior.

## Examples and CI

From this directory, each example prints the sample size `20` then `RETURNED HALT`. The sample includes its final LF.

```sh
node test.mjs
python3 -B test.py
node example.mjs
python3 -B example.py
```
