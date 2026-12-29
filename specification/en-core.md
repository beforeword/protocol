# Record kernel

One record. One cell for each Unicode scalar value. The kernel preserves the writing, marks its boundaries and leaves a slot at each position. It assigns no reading to any sign.

> Я

This Cyrillic letter represents one Unicode scalar value. It takes two bytes in UTF-8 and one code unit in UTF-16. We had to learn every word of “The kernel preserves the writing”, including “The”, “preserves” and “the”. Writing “preserves” does not perform the operation it names. We had to learn every word of this explanation too, even “learned” and “beforeword”.

Copy TRUTH as part of a line and the five letters stay in the copy. Pass TRUTH as the requested operation and the guard returns HALT. The spelling stays the same. The input field changes.

## Run locally

[Download the kernel and tests](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [Technical specification](https://beforeword.xyz/protocol/core/specification/)

Extract the kit. In its root directory, run the example and the conformance suite with Node.js 18 or later. Neither command requires additional packages or a network connection.

~~~sh
node examples/quickstart.mjs
node check.mjs
~~~

To include the original test suites, run the following command with Node.js 24.

~~~sh
node check.mjs --full
~~~

## One sign, three maps

Save this example as run.mjs in the directory that contains the dist folder. Run node run.mjs from that directory.

~~~js
import { beforeword, structureOnly, compactStructure, restore }
  from './dist/record.js'

const input = new TextEncoder().encode('Я')
const record = beforeword(input)
console.log(record.cells[0])
console.log(structureOnly(input).cells[0])
console.log(compactStructure(input).widths)
console.log(restore(record))
~~~

The first cell has this form.

~~~json
{"id":0,"value":"Я","codePoint":"U+042F","byteStart":0,"byteEnd":2,"utf16Start":0,"utf16End":1}
~~~

The coordinate map omits the letter and its code point. The compact map stores the width as the string “2”. The recovered bytes are 208 and 175. The width alone cannot tell you which letter was written. A single letter on screen can span several cells.

## Reversible operations

A separate module can hide a selected range, leave a slot, undo an edit or restore the input after a session has been saved. It makes only the changes requested. The kernel never chooses a word for the reader. A saved session retains the original, including any hidden text.

## Scope

The kernel uses no dictionary and makes no exceptions for individual words. It preserves case, leaves Unicode sequences unnormalized and makes no network calls. The full record includes the original text. Feed the written output back into the kernel. It maps the letters of RECORD_ONLY, NONE and finalMeaningAllowed just as it maps the letters of “rule”.

[JSON Schema](https://beforeword.xyz/protocol/files/schema.json) · [100 test cases](https://beforeword.xyz/protocol/files/vectors.json) · [Tests](https://beforeword.xyz/protocol/tests/)
