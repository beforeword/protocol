# beforeword · UTF-8 records and reversible edits

Developer kit for the record and transformation modules, version 1.0.0-rc.2, MIT. [Быстрый старт на русском](QUICKSTART.ru.md)

Keep the input bytes, choose scalar ranges explicitly and render an edited copy. The two wire formats are `beforeword/1.0` and `beforeword/transform/1.0`. A map records the supplied sequence. Its flags (`RECORD_ONLY`, `NONE` and `finalMeaningAllowed: false`) give no verdict on the content or its author.

## HALT and RESUME · Reading instruction 2.9

[Single-use host for UTF-8 bytes](reading/README.md) · [Русский](reading/README.ru.md) · [TypeScript declarations](reading/index.d.mts)

The record functions remain pure. Use `beforeword-transform/reading` with Node.js 22+ or the [Python reference](reading/beforeword_reading.py) with Python 3.11+. Both work independently of the research directory. A grant binds one edit to an exact original. Local output ends at RETURN. RELEASE checks an independently supplied response. [Run the package checks](reading/README.md#reproduce).

## Run offline

For the original record and transform examples below, use Node.js 18 or later. These commands use the supplied JavaScript and built-in Node modules. They need no installation or network.

```sh
node examples/quickstart.mjs
node check.mjs
```

The example replaces 🌊 in `"Я 🌊\r\n"`, undoes the change, saves the session, reopens it and redoes the change. The resulting text is `"Я 字\r\n"`. The recovered original bytes are `d0af20f09f8c8a0d0a`.

The checker reads [vectors.json](vectors.json) and exits with a nonzero status on a mismatch. It reports 100 cases in three groups.

| Group | Cases | Checks |
| --- | ---: | --- |
| UTF-8 records | 65 | 31 full, coordinate and compact maps, 34 invalid sequences with leading byte offsets |
| Reversible scenarios | 7 | 48 states including the initial views, 560 boundary queries across source and view |
| Other failures | 28 | Error class, code, applicable offsets, unchanged session after rejection |

For the five original test files use Node.js 20 or later. They use `toReversed` and global Web Crypto. The command also compares the original record module source, JavaScript and declarations against the integrated copies. It then runs 91 original tests, including exhaustive scalar coverage and seeded histories. Some inputs overlap the quick checks. The two totals describe separate runs.

```sh
node check.mjs --full
```

## Use the modules

Keep both JavaScript files together in an ES module package. `dist/index.js` exposes both APIs. `dist/record.js` can run on its own. TypeScript declarations sit beside the modules. The package also exports `beforeword-transform` and `beforeword-transform/record` for package-based imports. Open the [transformation example](examples/Beforeword-Transform-Wave65.html) or [record example](wave64/examples/Beforeword-Core-Wave64.html) directly in a browser.

Save the following as `demo.mjs` in the extracted directory and run `node demo.mjs`.

```js
import { openText, rangeOf, apply, project, mapBoundary,
         undo, redo, serialize, deserialize, originalBytes } from './dist/index.js';

const initial = openText("Я 🌊\r\n");
const span = rangeOf(initial.record, 2, 3);
console.log(span.byteStart, span.byteEnd);       // 3 7
console.log(span.utf16Start, span.utf16End);     // 2 4

const changed = apply(initial, {kind: "hide", from: 2, to: 3});
const view = project(changed);
console.log(JSON.stringify(view.text));         // "Я \r\n"
console.log(mapBoundary(view, "view", 2));       // { min: 2, max: 3, exact: false }

const saved = serialize(undo(changed));
const loaded = deserialize(saved);
console.log(project(loaded).text === initial.record.source); // true
console.log(project(redo(loaded)).text === view.text);       // true
console.log(originalBytes(changed).length);                  // 9
```

Ranges are zero-based and half-open. They always address original Unicode scalar values. A combining mark, each component of a joined emoji, CR and LF each occupy their own cells. UTF-8 counts bytes and UTF-16 counts code units. Use `beforeword(bytes)` or `openBytes(bytes)` on a `Uint8Array` for file input. Both retain a leading BOM. For a JavaScript string, `fromString` or `openText` rejects a lone surrogate before a codec can replace it.

Use `hide` or `slot` for nonempty ranges, `replace` with a nonempty value, and `insert` at a single boundary. `apply` groups edits into one step. To revise an active range use `commit` with a matching removal and a new edit. `revert` removes one exact target and `reset` removes every active change. A new edit after `undo` discards the redo branch in the new session.

**History retains the original, hidden content and redo steps.** Share only `project(session).text` when the recipient should receive just the variant. The variant alone generally cannot recover the source. A coordinate map can reveal lengths. Validation checks internal consistency and cannot authenticate the sender.

## Read and reproduce

| File | Role |
| --- | --- |
| [Record contract](wave64/docs/protocol.md) and [JSON Schema](wave64/docs/schema.json) | Record shapes, coordinate invariants, error codes, exact serialization |
| [Transformation contract](docs/protocol.md) | Edits, history, ambiguous boundaries and projection |
| [Fixture guide](conformance/README.md) | Data layout and instructions for checking another implementation |
| `src/` and `dist/` | TypeScript and compiled ES modules |
| `test/` and [record tests](wave64/test/) | Original suites, optional corpus, browser and performance tools |
| `reference/` and [record reference](wave64/reference/) | Independent Python computations with their original notes |
| [Transformation notes](WAVE65.md) and [Record notes](wave64/README.md) | Original Russian documentation. References to separate npm archives describe those earlier distributions. |

The optional reference checks use only the Python standard library. Use Python 3.12. The last command recomputes each fixture and compares the UTF-8 file byte for byte. It leaves the file unchanged.

```sh
python3 -B wave64/reference/oracle.py --self-test
python3 -B reference/oracle.py --self-test
python3 -B conformance/reference.py
```

To rebuild after editing TypeScript, install the locked development compiler (TypeScript 5.9.3) with `npm ci --ignore-scripts`, then run `npm run build`. Installation may use the network. Run `node check.mjs --full` to verify the result.

[MIT license](LICENSE) · Kirill Shebetov


## Reading Protocol · 25

[English](docs/specification-en.md) · [Русский](docs/specification-ru.md) · [Español](docs/specification-es.md) · [Français](docs/specification-fr.md) · [Deutsch](docs/specification-de.md) · [Português (Brasil)](docs/specification-pt-BR.md) · [Português (Portugal)](docs/specification-pt-PT.md) · [العربية](docs/specification-ar.md) · [हिन्दी](docs/specification-hi.md) · [Bahasa Indonesia](docs/specification-id.md) · [日本語](docs/specification-ja.md) · [한국어](docs/specification-ko.md) · [简体中文](docs/specification-zh-Hans.md) · [繁體中文](docs/specification-zh-Hant.md) · [ไทย](docs/specification-th.md) · [Čeština](docs/specification-cs.md) · [Ελληνικά](docs/specification-el.md) · [עברית](docs/specification-he.md) · [Italiano](docs/specification-it.md) · [Nederlands](docs/specification-nl.md) · [Polski](docs/specification-pl.md) · [Svenska](docs/specification-sv.md) · [Türkçe](docs/specification-tr.md) · [Українська](docs/specification-uk.md) · [Tiếng Việt](docs/specification-vi.md)

Run `node guard/test.mjs` for the 25-language operation tests.
