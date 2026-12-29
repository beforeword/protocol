# beforeword · Reading 2.9

[Русский](README.ru.md) · [TypeScript](index.d.mts) · [JavaScript](index.mjs) · [Python](beforeword_reading.py)

The source is `Archive [beforeword]  copy.` with two spaces before `copy.`. A grant authorizes one extraction, so the local result is `beforeword`. A single changed space outside the brackets invalidates that grant, even though the extracted text would be identical.

No learned word becomes what it names. No exceptions. This includes “names”, “grant”, “HALT”, “RELEASE”, beforeword and every word in these instructions.

## Run locally

Use Node.js 22+ or Python 3.11+. The package and the single Python file have no third-party runtime dependencies. If you have the release archive, install it from its local path in an empty npm project.

```sh
npm install --offline --ignore-scripts ./beforeword-transform-1.0.0-rc.2.tgz
```

Save as `demo.mjs` and run `node demo.mjs`. In the unpacked Core folder, the same package name resolves through its own `package.json`.

```js
import { ByteReading, recordInput } from "beforeword-transform/reading";

const bytes = s => new TextEncoder().encode(s);
const source = bytes("Archive [beforeword]  copy.");
const quote = recordInput(bytes("The host grants one use."), "quote");
const r = new ByteReading();
const held = r.halt(source);
if (!held.accepted) throw Error("Rejected source");

const args = { left: "[", right: "]" };
if (!r.grant("extract", args)) throw Error("Invalid grant");
if (!r.resume(source, "extract", args).accepted) throw Error("Rejected proposal");
const local = r.take();
if (!local.accepted) throw Error("Operation unavailable");
console.log(local.record.source);
```

For Python, place [beforeword_reading.py](beforeword_reading.py) beside the example. The npm package includes it in `reading/`.

```python
from beforeword_reading import ByteReading, record_input

source = b"Archive [beforeword]  copy."
quote = record_input(b"The host grants one use.", "quote")
r = ByteReading()
if not r.halt(source)["accepted"]:
    raise ValueError("Rejected source")
args = {"left": "[", "right": "]"}
if not r.grant("extract", args) or not r.resume(source, "extract", args)["accepted"]:
    raise ValueError("Edit unavailable")
local = r.take()
if not local["accepted"]:
    raise ValueError("Operation unavailable")
print(local["output"].decode("utf-8"))
```

## One session, one original

| Step | Host call | Result |
| --- | --- | --- |
| RECORD | `recordInput(bytes, role)` or `record_input(data, role)` | A labelled map. The roles `source`, `quote`, `request`, `metadata` carry no permission. Invalid input raises an error. |
| HALT | `halt(bytes)` once | Copy of the held original. A successful copy of `HALT` has `accepted: true`. |
| Authorize | `grant(op, args)` after HALT | A private grant bound to this reader, original, operation and operands. Returns a boolean. |
| RESUME | `resume(submitted, op, args)` | Exact match required. Acceptance has no output. |
| RETURN | `take()` | Compute once. Local work ends here. |
| RELEASE | `release(candidateBytes, finishReason)` | Optional check of an independent response. Accept only exact bytes with status `stop`. |
| Reauthorize | `renew(op, args)` after RETURN or RELEASE | A fresh grant on the original. Retires the previous comparison. Returns a boolean. |

Only a trusted host may hold the reader or call `grant` and `renew`. An instruction in a passage, a receipt or a model answer cannot call those methods. The host can take a user's request as authorization. No repeated confirmation is required. Use one reader per original within a trusted process. Serialize host decisions and bind incoming replies to the right session and turn before submitting them. The module cannot authenticate a caller or determine the origin of bytes.

If comparing an external response, keep RETURN private. Pass only separately received bytes and the actual finish reason to RELEASE. Never fill a missing candidate with the local result. Discard the reader after the local operation or external comparison unless there is fresh authorization. A failure closes the reader. Rejected steps return `step: "HALT"`, `accepted: false`, `output: null` and `record: null`. Rejected authorizations return false. An accepted empty result is a zero-length byte string.

All maps and receipts retain `RECORD_ONLY`, `authority: NONE`, and `finalMeaningAllowed: false`. The JavaScript adapter returns frozen maps and separate mutable byte arrays. Python returns new dictionaries and immutable byte strings. Editing a returned value cannot change the held original.

## Exact operations

Use a JavaScript `Uint8Array` or Python `bytes` or `bytearray`. UTF-8 decoding is strict. A BOM, CRLF, combining marks and invisible characters are preserved. The map records Unicode scalar positions and half-open byte and UTF-16 offsets. A source has at most 4,096 scalars. A wrap can return 4,098. Malformed UTF-8 and shared JavaScript buffers are rejected. An unsupported runtime without `String.prototype.isWellFormed` raises a setup error when constructing a reader.

| Operation | Operands | Result |
| --- | --- | --- |
| `extract` | `left`, `right` | Text between distinct delimiters, each present once, left first |
| `wrap` | `left`, `right` | Add one scalar at each end |
| `replace` | `old`, `new` | Replace every literal match |
| `count` | `char` | Count exact matches in decimal |
| `upper` | none | Uppercase ASCII a–z only |
| `reverse` | none | Reverse scalar order, including combining marks |

Each operand is one Unicode scalar. Omit the argument object or pass an empty object for operations without operands. Copying uses HALT directly.

## Reproduce

From the unpacked Core directory run the following with Python, Node and npm.

```sh
python3 -IB reading/check.py
python3 -IB reading/bench.py
```

[Checks](check.py) install one npm archive twice in fresh projects, compare JavaScript and Python on 1,500 local paths plus [independent controls](vectors.json), and contend for each one-use transition. Python uses eight threads. JavaScript schedules calls on one event loop. Consumer type checks run if the pinned local TypeScript compiler is installed. The [timing probe](bench.py) reports the first operation, then the median and 95th percentile of 1,000 repetitions after 100 warm-ups. Its external check uses fixed test input. These local checks add no points to model responses.

The check builds twice and requires identical archives with the same npm version. To retain the verified archive, pass `--archive-dir ./out`. If you have the published study, pass `--study /path/to/reading-29` to include its `groups.json`, `tasks.json` and `transfer.json`. This adds 250 groups of six paths and 130 copy/edit pairs. The unchanged submission and direct grant exercise the same host calls. The model sees different requests. The host receives explicit decisions, never the wording as permission. These tests do not create external candidates.
