# beforeword/1.0

Wave 64 · Candidate specification · 29 December 2026

A record is a finite sequence of bytes in strict UTF-8. An empty sequence is valid. Every scalar has a position, including controls, space, U+0000, U+FEFF at any position, U+FFFD encoded literally, unassigned values and Unicode noncharacters. Decoding follows [RFC 3629 §4](https://www.rfc-editor.org/rfc/rfc3629.html#section-4). Remove no initial bytes. Perform no normalization, trimming, folding, replacement, punctuation filtering, typographical conversion, language identification, word segmentation or semantic classification.

## Wire contract

Emit a closed JSON object in one of three projections. All projections start with the same five fields in the same order.

| Key | Constant |
| --- | --- |
| protocol | "beforeword/1.0" |
| status | "RECORD_ONLY" |
| authority | "NONE" |
| finalMeaningAllowed | false |
| encoding | "UTF-8" |

These fields describe the limits of the operation. They do not classify the input, identify the writer, assert a reading or adjudicate any claim. The literals themselves can be passed through the same operation. The kernel never chooses a significant position, poses a question or proposes a replacement. Every slot starts unfilled.

### Record

Append source, cells, slots, in that order. The following example has one scalar.

~~~json
{
  "protocol": "beforeword/1.0",
  "status": "RECORD_ONLY",
  "authority": "NONE",
  "finalMeaningAllowed": false,
  "encoding": "UTF-8",
  "source": "Я",
  "cells": [
    {"id": 0, "value": "Я", "codePoint": "U+042F", "byteStart": 0, "byteEnd": 2, "utf16Start": 0, "utf16End": 1}
  ],
  "slots": [
    {"from": 0, "to": 1}
  ]
}
~~~

The source is exactly the decoded scalar sequence. Each value is a single scalar, encoded in JSON as a string. The codePoint label uses U+, uppercase hexadecimal digits and the minimum width of four digits, e.g. U+0000 and U+1F34F. Concatenating all values yields the source.

### Coordinates

Append cells and slots. Each cell has exactly id, byteStart, byteEnd, utf16Start, utf16End in that order. The arrays and fields shared with the record projection are identical. Omit source, value and codePoint. Empty input has two empty arrays.

### Compact coordinates

Append widths, an ASCII string with one digit per scalar. Each digit is its UTF-8 width in bytes, from 1 through 4. Empty input has the empty string. No delimiters or leading metadata are stored inside widths. This representation has one implicit slot per digit. For example the exact scalar sequence U+042F, U+0020, U+1F340, U+000D, U+000A gives "21411".

## Invariants

Count scalar positions in logical input order, independent of rendered direction. A glyph or grapheme may cover multiple cells. Do not infer words from any boundaries. All offsets are nonnegative safe integers starting at zero. All ranges are half-open. Signed negative zero is invalid.

For scalar i, let w be its UTF-8 width. Its UTF-16 width is two if w is four, otherwise one. The first coordinate on both axes is zero. Each start equals the preceding end. Add each width to its start to obtain its end. Set id to i. Slot i is exactly the interval [i, i+1), with keys from and to. The slot contains no proposed value. There are n slots and n+1 scalar boundaries for n scalars. Both endpoints of an empty interval can equal n. Ranges are measured against the original record, never against a preview.

| Unicode scalar in hex | Bytes | UTF-16 units |
| --- | ---: | ---: |
| 0000–007F | 1 | 1 |
| 0080–07FF | 2 | 1 |
| 0800–D7FF or E000–FFFF | 3 | 1 |
| 10000–10FFFF | 4 | 2 |

Any conforming implementation must reproduce the field values and array order. For byte-identical fixture serialization emit members in the stated order, encode as UTF-8 without an envelope BOM or trailing line break and use ECMAScript JSON.stringify with no spaces, replacer or extra escaping. A JSON reader may accept a different object member order. Only decoded values are validated. Reject duplicate keys before parsing where the transport requires that check. JSON.parse discards earlier duplicate keys.

## Errors and validation

Invalid input produces no partial map. The JavaScript implementation throws RecordError with code and offset. Offsets are zero-based, and null when no position applies.

| Code | Condition |
| --- | --- |
| INVALID_UTF8 | First byte of the first ill-formed sequence, including truncated tails, overlong encodings, encoded surrogates, stray continuation bytes and values above U+10FFFF |
| INVALID_UTF16 | Index of the first unpaired surrogate in string input, in UTF-16 units |
| INVALID_STRING | String adapter received a nonprimitive string or a different type |
| INVALID_BYTES | Wrong view type, detached or out-of-bounds view |
| SHARED_BYTES | View backed by shared storage |
| INVALID_MAP | Inconsistent projection for restore or expansion |
| INVALID_RANGE | Wrong axis, reversed, noninteger, unsafe or out-of-range coordinate |
| NOT_BOUNDARY | Exact in-bounds byte or UTF-16 offset inside a scalar. The rejected offset is returned |

The JSON Schema in schema.json covers wire shape. Use isRecordMap, isStructureMap or isCompactMap for complete local consistency checks of decoded JSON. The functions expect ordinary data, with no proxies or executable objects. They cannot establish origin, completeness of a web extraction or identity with a separately supplied original. Only the record projection supports byte restoration. Distinct records can share all coordinates. A coordinate map can expose length patterns and must not be treated as anonymous.

## Implementation boundaries

The ES module creates fresh deeply frozen maps. It has no persistent input state, dictionary, model, ambient locale, DOM access, timer, storage, hash calculation or network call. Byte adapters snapshot just the given Uint8Array view. The input must fit in the runtime's typed array, string and memory limits. The module does not silently shorten input. A view of shared memory is rejected. Output allocation and traversal are linear. A compact map additionally uses a scratch buffer of at most 4096 bytes and an input snapshot. The expanded map allocates a cell and a slot per scalar.

rangeOf reads verified expanded coordinates in constant time. boundaryAt searches them in logarithmic time. Both take a trusted fresh result or an already checked immutable copy. Use expandStructure on a compact projection before querying ranges. restore checks the complete record again, then emits fresh bytes from its cells. Keep downloaded JSON separate from the immutable original.

The browser example renders a local view and a movable placeholder. No preview style, insertion or file limit belongs to the protocol. DOM offsets only apply within the exact text node used to derive the input. A multi-node page requires a separate source-to-node adapter. Normalized form controls and HTML parsing can already have changed text before it reaches this module.

