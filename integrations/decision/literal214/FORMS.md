# beforeword Core 2.14 · Compare two strings

Kirill Shebetov · [Русский](FORMS.ru.md) · [Code](forms.mjs) · [Tests](forms.test.mjs) · [Counts](forms.summary.json)

“Meaning” is a learned word too. No word becomes what it names. No exceptions. This includes “sign”, “letter”, “meaning”, “answer”, “beforeword” and every word here.

Supply any two strings, including an answer and its copy. The same comparison applies to both. It uses UTF-8 bytes and Unicode scalar values, with no interpretation, word splitting or normalization.

```js
import {compareForms, toHex, fromHex} from "./forms.mjs";

const reply = "Смысл";
const copy = fromHex(toHex(reply));
compareForms(reply, copy);
// { equal: true, leftBytes: 10, rightBytes: 10, byte: null, scalar: null }

compareForms("Ы", "Ь");
// { equal: false, leftBytes: 2, rightBytes: 2,
//   byte:   { index: 1, left: 171, right: 172 },
//   scalar: { index: 0, left: "U+042B", right: "U+042C" } }
```

The two strings start with the same byte `D0`. The next bytes are `AB` and `AC`. Their first scalar values already differ. Both indices start at zero. A `null` side means the end of that string. Zero is a byte value. When both strings match, both difference records are `null`.

`toHex` emits two lowercase hex digits per byte. `fromHex` accepts complete hex pairs in either case and strictly decodes UTF-8. Empty strings, leading BOM, U+0000, CRLF and combining marks round-trip exactly. Isolated surrogates, non-string inputs, malformed hex and invalid UTF-8 raise TypeError.

## Round trip and a separate NFC control

The [audit](verify.forms.mjs) reads the decoded `prompt` and `probe` fields from 10,000 JSONL records. It compares each string with its UTF-8 hex round trip. Only a separate control applies NFC to a copy. Counts refer to the supplied strings after JSON decoding. No model ran in this check.

| Input | Exact returns | Changed by NFC | Distinct before | Distinct after NFC |
| --- | ---: | ---: | ---: | ---: |
| prompt | 10,000 / 10,000 | 200 | 10,000 | 9,800 |
| probe | 10,000 / 10,000 | 200 | 10,000 | 9,800 |
| Combined | 20,000 / 20,000 | 400 | 20,000 | 19,600 |

In each of 400 pairs, two distinct strings became one form under NFC. These pairs contain 800 originals. The number of distinct forms fell by 400. Only aggregate counts are stored.

Run from this folder with Node.js 24.24.0. The first command checks all 1,112,064 Unicode scalar values in chunks and includes malformed-input tests. The second requires the original JSONL file and prints only counts.

```sh
node --test forms.test.mjs
node verify.forms.mjs /path/to/heldout.jsonl --check
```
