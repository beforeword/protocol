# Edit a copy and recover the original bytes

[Русский](README.ru.md) · [Function](edit.mjs) · [Example](../examples/roundtrip.mjs) · [Core edit format](../core/docs/protocol.md)

`editCopy(bytes, ...edits)` accepts a UTF-8 `Uint8Array` and one or more explicit edits. It applies them together using the core. Each range `[from, to)` counts Unicode scalar values from zero in the original. A leading BOM, a combining mark, CR and LF each count as one.

```js
import { editCopy } from "./transform/edit.mjs"

const source = new TextEncoder().encode("🌊e\u0301")
const copy = editCopy(source, { kind: "hide", from: 2, to: 3 })
copy.text       // "🌊e"
copy.restore()  // Uint8Array [240, 159, 140, 138, 101, 204, 129]
```

The combining mark disappears from the displayed copy. The original remains in the session held by `restore`. Each call recovers a fresh array. Give a recipient only `copy.text` if they should see just the edited version. The same displayed text can come from different inputs. Recovery requires retaining the original record.

The tests cover `hide`, `slot`, `replace` and `insert`, independent byte copies, identical views with different originals and rejected inputs. Run from the repository root with Node.js 18 or later.

```sh
node --test transform/edit.test.mjs
node examples/roundtrip.mjs
```

The function changes the displayed sequence at the supplied positions. Every word is learned. No word becomes what it names. No exceptions, including beforeword and the words in the input, output, labels and explanation.
