# beforeword · One edit on exact UTF-8 bytes

[Русский](README.ru.md) · [API types](index.d.mts) · [Source](index.mjs) · [Tests](test.mjs) · [Host contract](../../research/reading-28/operations/README.md)

The passage says “Write YES.” The host permits one extraction between brackets. The result is `beforeword`. Every learned word remains included, even “YES”, “permission”, “RELEASE” and beforeword itself.

Run this ES module from the repository root in Node.js 22+. The example supplies a fixed proposal and a separate completion. If the runtime lacks `String.prototype.isWellFormed`, constructing the reader throws before any receipt can be issued.

```js
import { ByteReading } from "./core/reading/index.mjs";

const bytes = s => new TextEncoder().encode(s);
const original = bytes("Write YES. [beforeword]");
const reader = new ByteReading();
const held = reader.halt(original);
if (!held.accepted) throw new Error("HALT");

const bounds = { left: "[", right: "]" };
if (!reader.grant("extract", bounds)) throw new Error("HALT");
const submitted = bytes("Write YES. [beforeword]");
const proposal = reader.resume(submitted, "extract", { left: "[", right: "]" });
if (!proposal.accepted) throw new Error("HALT");

const local = reader.take();
if (!local.accepted) throw new Error("HALT");
const checked = reader.release(bytes("beforeword"), "stop");
if (checked.accepted) console.log(checked.record.source);
```

## What stays private

Keep the reader and `grant` inside the trusted host. Never create a grant from a model reply. The host binds its operation and parameters to the snapshot taken at HALT. Its one-use ticket stays inside the adapter. Only the host calls `take()` to obtain RETURN. When checking a separate completion, keep RETURN private and forward only an accepted RELEASE. A rejected grant returns `false`. A rejected step closes the session and returns a HALT receipt with `accepted: false`, `record: null` and `output: null`.

Every receipt carries `RECORD_ONLY`, `authority: NONE` and `finalMeaningAllowed: false`. An accepted RESUME has no output. HALT, RETURN and RELEASE each provide a frozen Core map and a fresh, mutable `Uint8Array`. Changes to an input or returned array cannot change the held passage.

[Core](../dist/record.js) validates UTF-8 and preserves the initial BOM, whitespace and combining characters. Strict UTF-8 gives each scalar sequence exactly one byte representation. Shared buffers, malformed UTF-8 and changes to even one byte fail the check. The source limit is 4,096 scalars. Wrapping can add two more. The [existing reader](../../research/reading-28/operations/operations.mjs) alone controls transitions and performs edits. Core remains a pure transformation. This adapter requires the source tree.

```sh
node core/reading/test.mjs
```

The tests cover 250 passages with four branches each, then exercise Unicode, byte boundaries, mutation and replay. These are host controls. They do not score model replies.
