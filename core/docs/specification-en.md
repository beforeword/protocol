# beforeword · Record maps and reversible edits

Implementation specification · 29 December 2026 · Release candidate `1.0.0-rc.1`

In the [Reading Protocol](https://beforeword.xyz/protocol/), the lines “Kirill.” and “Kirill!” differ at one position. Each final punctuation mark occupies one byte. A map that records only lengths is identical for both lines. A full record preserves the difference. If the caller requests the change, the edit layer can preserve the first line while displaying the second. Neither operation conveys the voice of the person who called the name.

## 1. Scope and versions

| Identifier | Applies to | JavaScript entry point |
| --- | --- | --- |
| `beforeword/1.0` | Record, coordinates and compact coordinates | `dist/record.js` · `PROTOCOL` |
| `beforeword/transform/1.0` | Session, projected variant and saved history | `dist/index.js` · `TRANSFORM` |

The product version is 2.0. The two strings above identify data formats. Match each string exactly, including case. The reference package has its own version number. Keep both ES modules together. The second imports the first and re-exports its public API. If you need only record maps, you can use the first module on its own.

The contract covers the sequence supplied to the module. All positions receive the same treatment, including punctuation, the word “beforeword” and the field names below. The core chooses no passage, assigns no reading and proposes no value for a slot. Only explicit edits produce a variant. The protocol neither requires a change nor selects a rule for reading a line such as `1 + 1 = 10`.

The following rules specify observable results. Another implementation may use different data structures. The rules for JavaScript values, exceptions and object identity describe the reference API.

## 2. Input and notation

### Strict decoding

A record is a finite sequence of bytes in strict UTF-8. Empty input is valid. The byte functions accept a `Uint8Array` backed by nonshared storage. They copy only the bytes in the supplied view. Byte 0 is the first byte of that view, even for a subarray. Later changes to the input cannot affect the result.

Read from left to right in storage order. Each sequence must match exactly one row of the table. The entries are hexadecimal, the ranges are inclusive and a dash marks the end of a sequence. The table follows RFC 3629 §4.

| First | Second | Third | Fourth |
| --- | --- | --- | --- |
| 00–7F | — | — | — |
| C2–DF | 80–BF | — | — |
| E0 | A0–BF | 80–BF | — |
| E1–EC or EE–EF | 80–BF | 80–BF | — |
| ED | 80–9F | 80–BF | — |
| F0 | 90–BF | 80–BF | 80–BF |
| F1–F3 | 80–BF | 80–BF | 80–BF |
| F4 | 80–8F | 80–BF | 80–BF |

For a single byte, use its value. For a sequence of 2, 3 or 4 bytes, take the low 5, 4 or 3 bits of the first byte, respectively. Append the low 6 bits of each continuation byte in order. If no row matches, report failure at the first byte of that sequence. This also applies to a truncated final sequence. Return no partial result.

The string adapters accept a primitive JavaScript string. Pair each high surrogate `D800–DBFF` with exactly one low surrogate `DC00–DFFF` immediately after it. For code units `h` and `l`, the scalar is `0x10000 + (h - 0xD800) * 1024 + l - 0xDC00`. Reject any unpaired surrogate at its own UTF-16 index. All other units stand alone. Pass a string directly to the adapter when this check matters. Converting the string with `TextEncoder` first may replace an unpaired surrogate before the adapter can detect it.

Preserve U+FEFF even at the start of the input. Also preserve a literal U+FFFD, U+0000, control characters, unassigned scalars and noncharacters. Preserve case, spacing and line endings. Do not normalize or trim the input, replace errors, change the typography, identify the language or split the text into words or graphemes. CR and LF occupy separate positions. The sequences `"é"` and `"e\u0301"` have one and two cells respectively. Quoted escapes in examples denote decoded string values.

### Three coordinate systems

A **cell** represents one Unicode scalar value in logical sequence order, independent of layout or writing direction. A glyph may span multiple cells. For `n` cells, there are `n + 1` boundaries numbered 0 through `n`. An interval `[from,to)` includes its left endpoint and excludes its right endpoint. Require `0 ≤ from ≤ to ≤ n`. The empty interval `[n,n)` is valid, including when `n = 0`.

One cell has two boundaries, one before it and one after it. We had to learn the convention for reading `n + 1`. The same goes for “one”, “before”, “after” and every word used to explain the notation.

All indices, offsets and counts are integers from 0 through 9,007,199,254,740,991, subject to the applicable sequence limit. Reject negative zero, fractions, nonfinite numbers and implicit conversions. Byte offsets count UTF-8 bytes. UTF-16 offsets count code units.

| Scalar, hexadecimal | UTF-8 width | UTF-16 width |
| --- | --- | --- |
| 0000–007F | 1 | 1 |
| 0080–07FF | 2 | 1 |
| 0800–D7FF or E000–FFFF | 3 | 1 |
| 10000–10FFFF | 4 | 2 |

Let `B(i)` and `U(i)` count bytes and UTF-16 units before boundary `i`. Both start at zero. For each scalar at index `i`, add the corresponding widths to obtain `B(i+1)` and `U(i+1)`. Its four offsets in order are `B(i)`, `B(i+1)`, `U(i)`, `U(i+1)`. Its **slot** is the object `{from: i, to: i+1}`. The slot has no content field. All edits use the original scalar boundaries, even if an edit changes the length of the variant.

## 3. Data contract

### Common header

Each map, session, projection and saved history starts with five fields. The fields appear directly in the object. There is no nested header. The first field depends on the layer.

| Field in output order | Required JSON value |
| --- | --- |
| `protocol` | `"beforeword/1.0"` for maps or `"beforeword/transform/1.0"` for the edit layer |
| `status` | `"RECORD_ONLY"` |
| `authority` | `"NONE"` |
| `finalMeaningAllowed` | `false` |
| `encoding` | `"UTF-8"` |

The header sets `finalMeaningAllowed` to `false` for every input. This value tells the caller to leave the final reading open. It says nothing about whether the source is false. Neither the field names nor their values establish authorship, agreement or the truth of a claim. The record inside a session retains its own core header. “Tells”, “whether” and “false” are learned words too.

Each object has exactly the fields listed for it. Arrays are dense and ordered. Use ordinary objects with their own enumerable data properties. Keep proxies, getters and executable objects outside the API. To reproduce the reference bytes, emit keys in the given order using ECMAScript `JSON.stringify` without a replacer, extra whitespace or additional escapes. Encode the result in UTF-8 without adding a leading byte order mark or a final newline. This leaves any U+FEFF inside the source intact. Expanded examples use whitespace for legibility.

Readers check decoded values and may accept object members in a different order. JSON spellings such as `"Я"` and `"\u042F"` decode to the same value. If keys must be unique, check for duplicates before parsing. JavaScript `JSON.parse` keeps the last occurrence.

### Three maps

| Constructor | Result | Fields following the header |
| --- | --- | --- |
| `beforeword(bytes)`, `fromString(text)` | `RecordMap` | `source`, `cells`, `slots` |
| `structureOnly(bytes)`, `expandStructure(compact)` | `StructureMap` | `cells`, `slots` |
| `compactStructure(bytes)` | `CompactMap` | `widths` |

The full map contains the exact decoded `source`. Each array has length `n`. Each cell carries its zero-based `id`, the single-scalar string `value`, its `codePoint` label and the four offsets. Write the label as `U+` followed by uppercase hexadecimal digits, padded on the left with zeros to at least four digits. Concatenating every `value` in order must yield the entire source.

The bytes `D0 AF` produce the following full map.

```json
{
  "protocol": "beforeword/1.0",
  "status": "RECORD_ONLY",
  "authority": "NONE",
  "finalMeaningAllowed": false,
  "encoding": "UTF-8",
  "source": "Я",
  "cells": [
    {
      "id": 0, "value": "Я", "codePoint": "U+042F",
      "byteStart": 0, "byteEnd": 2, "utf16Start": 0, "utf16End": 1
    }
  ],
  "slots": [{"from": 0, "to": 1}]
}
```

The structure map drops `source`. Its cells contain exactly `id`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End` in that order. Coordinates and slots agree with the full map.

The compact map stores one ASCII digit from `1` through `4` per scalar. The digits appear in order in a single string `widths`, with no separators. Each digit gives the UTF-8 width. Reconstruct the structure map using the prefix sums in §2. The UTF-16 increment is 2 for digit `4` and 1 otherwise. Generate one slot for each digit. For empty input, the compact map has `widths: ""`. Both expanded maps have two empty arrays. The full map also has `source: ""`.

### Validation and byte recovery

Use `isRecordMap(x)`, `isStructureMap(x)` or `isCompactMap(x)` on decoded data. Each returns a boolean indicating whether the data meet all the requirements for that map. Validate the header, allowed keys and types. In a compact map, inspect every digit. In expanded maps, verify both array lengths, every index, every slot and every consecutive boundary from zero. In a structure map, require byte widths of 1 through 4 and the matching UTF-16 width. In a full map, scan the source independently. Compare each scalar, label and width. Check that the cells account for the entire source. A shape check alone misses cross-field inconsistencies.

`expandStructure` validates the compact map first. `restore(record)` revalidates the full map before allocating a fresh `Uint8Array` of length `B(n)`. Encode each cell value in order using the shortest UTF-8 sequence in §2. For a multibyte value, take six bits at a time, starting with the least significant bits. Fill the continuation bytes from right to left, prefixing each group with `10`. Prefix the remaining bits with `110`, `1110` or `11110` for widths 2, 3 or 4. The unique accepted encoding of each scalar makes byte-for-byte recovery possible. For string input, the recovered bytes are the UTF-8 encoding of that string.

In general, neither coordinate map is enough to recover the original values. Both reveal patterns in the lengths. Validation checks internal consistency. To confirm a match with a source kept separately, compare the recovered bytes with that source.

## 4. Ranges and inverse lookups

Use a fresh full or structure map, or an already validated immutable copy. Expand a compact map first. Range functions rely on the map's integrity and do not revalidate it.

`rangeOf(map, from, to)` returns a `Span` with keys `from`, `to`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End`. The last four values are `B(from)`, `B(to)`, `U(from)`, `U(to)`. At a nonzero boundary, use the end offsets of the preceding cell.

`boundaryAt(map, axis, offset)` accepts either `"byte"` or `"utf16"` as the axis. Check that the offset is within bounds, including the final boundary. Return 0 for an offset of zero. Otherwise, find the first cell whose end offset on that axis is greater than or equal to the requested offset. If the offsets match, return the cell index plus one. Reject an offset inside a cell without rounding it.

For `"Я 🍀\r\n"`, the compact result is `"21411"`. The final boundary is 5, at byte offset 9 and UTF-16 offset 6.

| Cell | Scalar | Bytes | UTF-16 units |
| --- | --- | --- | --- |
| 0 | U+042F | [0,2) | [0,1) |
| 1 | U+0020 | [2,3) | [1,2) |
| 2 | U+1F340 | [3,7) | [2,4) |
| 3 | U+000D | [7,8) | [4,5) |
| 4 | U+000A | [8,9) | [5,6) |

The byte interval `[3,7)` decodes to the same string as the JavaScript slice `source.slice(2,4)`. UTF-16 offset 3 falls inside the surrogate pair. It is invalid as a boundary even though scalar boundary 3 exists.

## 5. Reversible edits

### Session and actions

`openBytes(bytes)` and `openText(text)` apply the same input rules as the core. In a new session, the edit header is followed in order by the full `record`, an empty sorted array `edits`, two empty history stacks `past` and `future`, and two counters `undoCount` and `redoCount`, both set to zero. Pass only sessions returned by the module. Load saved data through `deserialize`.

An edit has the keys `kind`, `from` and `to` in that order, followed by `value` only when required. A removal target has only `from` and `to`. Both indices always address the original record.

| `kind` | Required extent | `value` | Output |
| --- | --- | --- | --- |
| `hide` | `from < to` | Absent | Empty string |
| `slot` | `from < to` | Absent | `[ ___ ]` |
| `replace` | `from < to` | Required | Supplied string |
| `insert` | `from = to` | Required | Supplied string |

Require a nonempty, well-formed primitive string for each supplied value. Use `hide` to emit nothing. The constant `PLACEHOLDER` consists of seven ASCII characters with hexadecimal values `5B 20 5F 5F 5F 20 5D`. The core's unfilled slot carries only coordinates. The explicit `slot` action emits the placeholder once for its whole range. Preserve the edit kind even if a replacement is `[ ___ ]` or repeats the source exactly. No literal in the source triggers an edit.

### Atomic transaction

`commit(s, {remove, add})` takes two required arrays. At least one must contain an item. Apply the following steps as one unit.

1. Check the structure of the operation and both arrays. Validate and copy the removal targets in input order, then do the same for the new edits. Check each item’s structure before its bounds, then check the action’s extent and any supplied value.
2. Sort each copy by ascending `from`, breaking ties by ascending `to`. Match each removal target to exactly one active edit using both endpoints. Reject missing or repeated targets, even if the same target occurs in `add`.
3. Combine the remaining edits with the additions and sort by the same rule. For each consecutive pair `a, b`, reject the plan if `b.from < a.to` or if both endpoints match. This rejects intersecting ranges, an insertion strictly inside a consumed range and two insertions at one point.
4. On success, return a new session with that plan, the same original record and one new history entry containing the full removed and added edits. Clear the new session's redo stack. If any step fails, the previous session remains intact and usable.

Adjacent intervals are allowed. At a shared boundary, emit the left interval first, then the insertion, then the right interval. To insert several scalars at one point, submit one string. To change an active edit, remove its exact target and add the new edit in the same transaction. A successful transaction counts as a step even when the projected text stays the same.

### History

The reference implementation freezes maps, sessions, edits, history links, projections and their component arrays and objects. It keeps no hidden reference to a current session. Each stack is `null` or a link with `change`, `next`, `depth`. A change contains `removed` and `added`. An empty stack has depth zero. Each link has a depth one greater than the next. The counts equal the depths of their respective stacks. Old sessions remain usable across branches.

| Call | Result |
| --- | --- |
| `apply(s, ...edits)` | One transaction with no removals. Requires at least one edit. |
| `revert(s, from, to)` | One undoable removal of the exact active target. |
| `reset(s)` | One undoable removal of all active edits. Returns `s` unchanged when none are active. |
| `undo(s)` | Remove the last step's additions, restore its removals and move that step from past to future. |
| `redo(s)` | Reapply the next future step and move it back to the past. |

If the corresponding stack is empty, `undo` or `redo` returns the same session object. A reset with no active edits also preserves any redo steps.

## 6. Projecting a variant

`project(s)` returns the edit header followed by `text` and `spans`. Each segment in `spans` has the keys `kind`, `source` and `view` in that order. Each of the fields `source` and `view` contains a `Span` as specified in §4, measured against its own sequence. The original string remains in `s.record.source`.

Set the source cursor to 0 and all three view offsets to 0. Visit the sorted active edits. Emit one `keep` segment for any nonempty gap between the cursor and the next edit. Copy that gap exactly. For each edit, emit one segment as specified in §5, then move the cursor to the edit’s `to` boundary. After the last edit, copy any remaining text as a single `keep` segment. For each segment, take the original offsets from the record and advance view offsets by the scalar count, UTF-8 length and UTF-16 length of the emitted string. Concatenate those strings in order to produce `text`.

Both sequences are covered contiguously. Preserve the empty source span for each insertion and the empty view span for each hidden range. Keep adjacent actions separate. An unchanged empty source yields `text: ""` and `spans: []`.

### Worked projection

Start with the same five cells as in §4. Emit a slot for the first scalar, insert an exclamation mark, hide the space, and replace the clover with `"e\u0301"`. The variant is `"[ ___ ]!e\u0301\r\n"`. The last two columns give byte and code unit offsets in the variant.

| Kind | Source scalars | View scalars | View bytes | View UTF-16 |
| --- | --- | --- | --- | --- |
| `slot` | [0,1) | [0,7) | [0,7) | [0,7) |
| `insert` | [1,1) | [7,8) | [7,8) | [7,8) |
| `hide` | [1,2) | [8,8) | [8,8) | [8,8) |
| `replace` | [2,3) | [8,10) | [8,11) | [8,10) |
| `keep` | [3,5) | [10,12) | [11,13) | [10,12) |

### Moving a boundary between sequences

`mapBoundary(p, axis, offset)` takes a projection from `project` and a **scalar boundary** on `"source"` or `"view"`. Check the bounds on the requested side. Return `{min, max, exact}` for the opposite side. Both limits are inclusive.

For a query `x`, visit every segment whose queried span begins at or before `x` and ends at or after `x`. Include both neighbors at a shared boundary and all collapsed segments there. Let `a,b` be the queried endpoints and `c,d` the opposite endpoints. Use the first applicable rule.

| Case | Contributing boundaries on the opposite side |
| --- | --- |
| `keep` | The single boundary `c + (x - a)` |
| `a = b` | All of `[c,d]` |
| `x = a` | Only `c` |
| `x = b` | Only `d` |
| Interior of an edit | All of `[c,d]` |

Take the smallest and largest values contributed by the matching segments. Set `exact` to `min === max`. With no segments, 0 maps to 0 exactly. In the worked projection, source boundary 1 maps to view boundaries 7 through 8. View boundary 8 maps back to source boundaries 1 through 2. A single result describes a position only. Never infer correspondence between individual characters inside a replacement, even when both strings have the same length.

## 7. Saving and recovering a session

`serialize(s)` returns a JSON string containing the edit header, `source`, `steps` and `cursor` in that order. Write the original string in full. List the applied steps from oldest to newest, then the remaining steps in redo order. Each step contains `remove` and `add`, each sorted as in §5. Write removed edits as targets only and additions as full edits. The cursor equals the number of applied steps. Applying a slot to the only cell in `"Я"` produces the following result.

```json
{"protocol":"beforeword/transform/1.0","status":"RECORD_ONLY","authority":"NONE","finalMeaningAllowed":false,"encoding":"UTF-8","source":"Я","steps":[{"remove":[],"add":[{"kind":"slot","from":0,"to":1}]}],"cursor":1}
```

`deserialize(json)` requires a primitive string. Parse the JSON and verify the exact header and set of fields. Require an array of steps and a valid cursor in `[0, steps.length]`. Open the original source and commit **every** step in sequence, including all steps after the cursor. Then undo the steps back to the cursor. The same sorting that applies at commit also applies on import. An invalid step beyond the cursor invalidates the entire file. Loading a valid file restores the active edits and both history stacks.

`originalBytes(s)` calls `restore(s.record)`. It checks and copies the original regardless of the active edits. In any session, the original can be recovered before or after saving, reopening, undoing or resetting.

**A saved session contains the original, hidden passages, superseded values in retained steps and edits available for redo.** To export just the text of the variant, use only `project(s).text`. In general, neither the text nor the projection supplies enough data to reverse a change. Hiding or replacing text does not guarantee anonymity. An internally consistent history can still describe a different source.

## 8. Errors

A `RecordError` has a `code` and a zero-based `offset`. If the offset is null, the message contains only the code. Otherwise, the message is `code@offset`. The same errors apply to direct edit-layer calls where relevant.

| Code | Rejection condition | Offset |
| --- | --- | --- |
| `INVALID_UTF8` | First ill-formed byte sequence, including overlong, truncated, surrogate and out-of-range encodings | Its first byte in the input view |
| `INVALID_UTF16` | First unpaired surrogate in source or edit value | UTF-16 index within that string |
| `INVALID_BYTES` | Wrong view type, detached or out-of-bounds view | `null` |
| `SHARED_BYTES` | Byte view backed by shared storage | `null` |
| `INVALID_STRING` | Source string adapter received a nonprimitive string or another type | `null` |
| `INVALID_MAP` | Invalid full map for recovery or compact map for expansion | `null` |
| `INVALID_RANGE` | Unknown axis, invalid index, reversed interval or bound outside its sequence | `null` |
| `NOT_BOUNDARY` | In-range byte or UTF-16 offset inside a scalar in `boundaryAt` | Rejected offset on that axis |

A `TransformError` carries the code as its message and has no offset field.

| Code | Rejection condition |
| --- | --- |
| `INVALID_EDIT` | Wrong fields or arrays, empty transaction, unknown kind, incompatible extent, missing, empty, mistyped or forbidden value |
| `MISSING_EDIT` | Removal target absent or repeated |
| `OVERLAP` | The combined plan violates §5 after removals |
| `INVALID_SESSION` | Wrong input type, JSON syntax, header, shape, cursor, source or any invalid step during import |

For example, an empty range within bounds is legal for `insert` and yields `INVALID_EDIT` for `hide`. Reversed endpoints yield `INVALID_RANGE`. During `deserialize`, syntax, record and transformation errors become `INVALID_SESSION`.

## 9. Conformance examples

Run each JavaScript block independently with Node.js 24. Save the block as `example.mjs` in the directory containing the extracted `dist` folder. Run `node example.mjs` from that directory. The examples use the built modules and Node's assertion library. A successful run finishes without output.

### Rebuild a record and check every boundary

```js
import assert from "node:assert/strict";
import {
  beforeword, fromString, restore, isRecordMap,
  structureOnly, compactStructure, expandStructure,
  rangeOf, boundaryAt
} from "./dist/record.js";

const bytes = Uint8Array.of(0xd0, 0xaf, 32, 0xf0, 0x9f, 0x8d, 0x80, 13, 10);
const m = beforeword(bytes);
assert.deepEqual(m, fromString("Я 🍀\r\n"));
const copy = JSON.parse(JSON.stringify(m));
assert.ok(isRecordMap(copy));
assert.deepEqual(restore(copy), bytes);
const compact = compactStructure(bytes);
assert.equal(compact.widths, "21411");
const geometry = expandStructure(compact);
assert.deepEqual(geometry, structureOnly(bytes));
assert.deepEqual(rangeOf(m, 2, 3), {
  from: 2, to: 3, byteStart: 3, byteEnd: 7, utf16Start: 2, utf16End: 4
});
for (let i = 0; i <= m.cells.length; i++) {
  const edge = rangeOf(geometry, i, i);
  assert.equal(boundaryAt(m, "byte", edge.byteStart), i);
  assert.equal(boundaryAt(m, "utf16", edge.utf16End), i);
}
assert.throws(() => boundaryAt(m, "utf16", 3),
  {code: "NOT_BOUNDARY", offset: 3});
assert.throws(() => beforeword(Uint8Array.of(65, 0xe1, 0x80, 32)),
  {code: "INVALID_UTF8", offset: 1});
assert.throws(() => fromString("🍀\ud800"),
  {code: "INVALID_UTF16", offset: 2});
copy.cells[0].codePoint = "U+42F";
assert.equal(isRecordMap(copy), false);
assert.throws(() => restore(copy), {code: "INVALID_MAP", offset: null});
```

### Revise an edit and reopen the redo branch

```js
import assert from "node:assert/strict";
import {
  openText, apply, commit, undo, redo, reset, revert,
  project, mapBoundary, serialize, deserialize, originalBytes
} from "./dist/index.js";

const source = "Я 🍀\r\n";
const start = openText(source);
const a = apply(start,
  {kind: "replace", from: 2, to: 3, value: "e\u0301"},
  {kind: "hide", from: 1, to: 2},
  {kind: "insert", from: 1, to: 1, value: "!"},
  {kind: "slot", from: 0, to: 1}
);
const p = project(a);
assert.equal(p.text, "[ ___ ]!e\u0301\r\n");
assert.deepEqual(p.spans.map(x => x.kind),
  ["slot", "insert", "hide", "replace", "keep"]);
assert.deepEqual(mapBoundary(p, "source", 1), {min: 7, max: 8, exact: false});
assert.deepEqual(mapBoundary(p, "view", 8), {min: 1, max: 2, exact: false});
assert.throws(() => apply(a, {kind: "insert", from: 1, to: 1, value: "!"}),
  {code: "OVERLAP"});
const b = commit(a, {
  remove: [{from: 0, to: 1}],
  add: [{kind: "replace", from: 0, to: 1, value: "[ ___ ]"}]
});
assert.equal(project(b).text, p.text);
assert.equal(project(b).spans[0].kind, "replace");
const saved = serialize(undo(b));
const c = deserialize(saved);
assert.equal(c.redoCount, 1);
assert.equal(serialize(redo(c)), serialize(b));
assert.deepEqual(originalBytes(c), new TextEncoder().encode(source));
assert.equal(project(reset(c)).text, source);
assert.equal(revert(c, 1, 1).redoCount, 0);
assert.equal(project(start).text, source);
const bad = JSON.parse(saved);
bad.steps[1].add[0].value = "";
assert.throws(() => deserialize(JSON.stringify(bad)), {code: "INVALID_SESSION"});
```

### Checks for an independent implementation

For the core, compare all field values and the order of elements in each array. For byte-for-byte interchange, also compare the serialization specified in §3. Verify recovery for valid input and exact rejection positions for malformed input. Include the empty sequence, subarrays, U+FEFF, U+FFFD, all width transitions, combining marks, supplementary scalars and embedded controls. Compare expansion with direct construction and test inverse lookups on both axes at every boundary and interior offset.

For the edit layer, compare text, segment order and all six coordinates on each side. Verify atomic rejection, adjacent ranges, insertions at both ends, undo and redo of simultaneous removals and additions, branch replacement and replay beyond the cursor. Hiding the entire nonempty source must leave an empty view whose sole boundary maps to `{min: 0, max: n, exact: false}`. For an unchanged empty source, the result at 0 is `{min: 0, max: 0, exact: true}`. A reference history produced by `serialize` must survive `serialize(deserialize(history))` unchanged.

## 10. Integration limits

The modules work in memory without a dictionary, model, locale, network, DOM, clock or storage service. When building a map from bytes, the module takes a snapshot of the input and scans it. Expanded maps allocate one cell and one slot per scalar. In addition to the snapshot and result, constructing a compact map requires a temporary buffer of at most 4,096 bytes. Building, validating and restoring a record each take linear time. On an expanded map, `rangeOf` uses constant time and `boundaryAt` uses binary search.

Edits share the original record. The module keeps active edits in a sorted array and stores changes for each step in the history. Replay cost depends on all intermediate plans. Projection cost includes building the output text and segments. Boundary mapping uses binary search and visits every segment that touches the boundary. When ranges collapse, this can include all segments. Runtime limits on arrays, strings and memory apply. Set bounds for untrusted inputs and histories in the integrating application. The protocol specifies no truncation or page size.

The guarantee starts at the supplied input. A form control, HTML parser or extraction step may already have changed a line. To compare original file bytes, pass those bytes directly. A DOM text offset applies to the exact node used for the source. A page with multiple nodes needs a separate mapping.

The Reading Protocol applies to the language of this specification too. All language is a learned convention, including “record”, “source”, “exact”, “authority”, the value `RECORD_ONLY` in the `status` field and the name “beforeword”. A successful comparison reports a match under the stated rules. Every word of that report was learned too. No word becomes what it names.

## Stopping a requested operation

In the source, `TRUTH` consists of five letters. In the operation field, the same five letters denote an operation disallowed by `beforeword/guard/1.0`. This optional module checks that field without searching the text for words. In the source, `HALT` consists of four letters. In a response, it tells the caller to stop the requested operation. Writing “stop” and stopping the operation are different acts. “Stop”, “caller”, “instruction” and every other word here are learned.

```js
import { fromString } from './dist/record.js'
import { gate } from './guard/gate.js'

const record = fromString('TRUTH')
gate({ operation: 'RECORD_ONLY', record })
gate({ operation: 'TRUTH', record })
```

The first call returns a new, deeply frozen record. The field values remain `status: "RECORD_ONLY"`, `authority: "NONE"` and `finalMeaningAllowed: false`. The second returns exactly `{"status":"HALT","reason":"DISALLOWED_OPERATION"}`. The module returns the same response for `OBJECT`, `FINAL_CONCLUSION` and `AUTHORITY`. When the module signals a stop, it returns no part of the input. The caller must stop the requested operation.

The request must have exactly two own enumerable data properties, `operation` and `record`. A missing field, an extra field or an unknown operation yields `HALT` with `INVALID_REQUEST`. If the request has the required structure, the module rejects a disallowed operation before validating the record. Only `RECORD_ONLY` triggers the core check `isRecordMap`. `null` in place of the record, a structure map without the source, a changed header value or an inconsistent coordinate yields `HALT` with `INVALID_RECORD`. The empty string is a valid source.

Use decoded JSON data or records from the core. Reject duplicate field names during JSON parsing. Executable objects and proxies are outside the contract. A fabricated record can be internally consistent. The check cannot establish where a record came from or what the caller does elsewhere. The protocol applies to every word of this specification and to every operation name.

Run `node guard/test.mjs` from the extracted kernel directory. The file `guard/schema.json` specifies the request and response shapes. The core checks the relationships among fields.

The module rejects the requested operation. In the benchmark, a reply consisting of HALT contains four letters. If the task requires an empty reply, even the H is already one letter too many. Every word in this explanation was learned, including the name beforeword.
