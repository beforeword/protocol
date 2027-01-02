# beforeword 2.14 · Reproduce a selection

[Русский](README.ru.md) · [Public cases](vectors.json) · [Local results](report.json) · [External run template](REPRODUCE.md)

In `Я 🍀\r\n`, the clover occupies scalar interval `[2,3)`, UTF-8 bytes `[3,7)` and UTF-16 units `[2,4)`. Cutting at UTF-16 offset 3 would split a surrogate pair. Both programs reject that cut. A cut between a base letter and a combining mark can be valid. A boundary in the encoding can fall inside the shape seen on a page.

No learned word becomes what it names. “Boundary”, “rule”, beforeword and the words of this check have no exception.

## Run offline

Use Node.js 24 and Python 3.9 or later in this directory. Each implementation works on its own with the built-in libraries. The combined check runs both as separate processes.

```sh
node check.mjs
python3 -IB check.py
python3 -IB crosscheck.py
```

Each of the first two commands should print `{"matched":98,"rejections":33}`. Of the 98 expected results, 65 return exact selections and 33 reject the input. A discrepancy exits with a nonzero status. The [combined check](crosscheck.py) also exchanges input arrays in both directions, compares the resulting bytes and tests malformed submissions.

Both programs were written within beforeword. [Python](check.py) uses strict decoding, prefix lengths and binary search. [JavaScript](check.mjs) reads UTF-8 sequences directly and indexes boundaries in two reverse maps. They share public cases and expected results. This run records internal agreement. External reproduction remains open.

## Select from a file

Read UTF-8 bytes from standard input. Supply the coordinate system and two endpoints. The raw output contains exactly the selected bytes, including any selected line terminator. On invalid input the program writes no selected bytes and exits with a nonzero status. Check that status before using a redirected file.

```sh
printf 'Я 🍀\r\n' | node check.mjs --extract utf16 2 4
printf 'Я 🍀\r\n' | python3 -IB check.py --extract byte 3 7
printf 'A\r\nB\rC\n' | node check.mjs --extract line '[1,0]' '[2,1]'
```

The first two commands return the four bytes `f0 9f 8d 80`. The third returns `42 0d 43`. For all coordinates and an optional comparison use `--one`. Both programs take the same inputs.

```sh
printf '%s' '{"source":"e\u0301","axis":"scalar","from":0,"to":2,"repeat":"é"}' | python3 -IB check.py --one
```

Here `same` is false. The two selected scalars encode as `65 cc 81`, while the supplied repetition encodes as `c3 a9`. A match compares the selected sequence only. It establishes nothing about a reading, authorship or the rest of the file.

## Request and result

Use unique JSON member names. Choose one source field, `source` for a string or `hex` for lowercase hexadecimal UTF-8 bytes. Provide `axis`, `from`, `to` and optionally the string `repeat`. Positions are zero-based. Include the start and exclude the end. Empty intervals are valid, including the end of empty input. Use nonnegative safe integers through 9007199254740991. Negative zero, fractional values and implicit conversions are rejected. JSON numbers follow the runtime's number representation. Preserve `-0` when exchanging the negative-zero case.

| Axis | Endpoint | Rule |
|---|---|---|
| `scalar` | Integer | Count Unicode scalar values in storage order. |
| `byte` | Integer | Count UTF-8 bytes. Reject a cut inside a scalar. |
| `utf16` | Integer | Count UTF-16 code units. Reject a cut inside a surrogate pair. |
| `line` | `[line,column]` | Count UTF-16 units from the logical line start. Clamp columns past the line end. Reject missing lines and split pairs. |

Logical lines use CR, LF or CRLF. CRLF is one line separator and two scalar positions. The other three axes can address its interior. U+0085, U+2028 and U+2029 remain ordinary positions for this editor adapter. An empty interval produces an empty slice here. The editor separately requires a nonempty selection to create an annotation.

A success has `span` with scalar `from`, `to`, UTF-8 `byteStart`, `byteEnd` and UTF-16 `utf16Start`, `utf16End`, followed by `exact`, `hex` and, only for a supplied repetition, `same`. The wrapper is specific to these checks. Only `span` implements the range shape from [Core §§2, 4, 8](https://github.com/beforeword/protocol/blob/d83b90d535ba21d3ccfb63be31a1ebde17e6beba/core/docs/specification-en.md).

A rejection returns only `code` and `offset`. Validate the source, start, end, order and then the optional repetition. In JSON modes this is an ordinary result.

- `INVALID_UTF8` points to the first byte of the malformed sequence. `INVALID_UTF16` points to the unpaired surrogate in the affected string, in UTF-16 units.
- `NOT_BOUNDARY` gives the rejected byte or UTF-16 offset. For a line coordinate it gives the absolute UTF-16 offset.
- `INVALID_RANGE`, `INVALID_STRING` and the wrapper's `INVALID_INPUT` and `INVALID_HEX` carry a null offset.

No trimming, case folding, normalization or line conversion is applied. Public cases include an initial BOM, NUL, decomposed accents, isolated marks, bidirectional controls, a joined emoji, a split flag and malformed byte sequences. Language labels describe the supplied examples. The programs never infer a language.

## Repeat and compare

```sh
node check.mjs --requests | python3 -IB check.py --batch | node check.mjs --verify
python3 -IB check.py --requests | node check.mjs --batch | python3 -IB check.py --verify
```

`--requests` emits one JSON array without expected results. `--batch` takes that array and returns answers in order. `--verify` checks an answer array against the public cases. JSON object order and escape spelling may differ. `--emit` prints the built-in run's complete answer array. Use UTF-8. Some JSON readers reject escaped unpaired surrogates before a string adapter can inspect them. Report such transport failures separately. The tools read the complete file into memory.

The local run covered 32 locale labels with 30 distinct primary language codes. A separate sweep exercised all ordered scalar intervals through three axes over 59 distinct sources, plus invalid interior cuts at either endpoint. Together these made 10,319 requests, including 674 invalid cuts. The sweep derives additional expected coordinates from Python prefix encodings. Counts overlap and are not independent trials.

With a local Git clone containing revision `d83b90d535ba21d3ccfb63be31a1ebde17e6beba`, also run the following command from the installed directory `research/reading-214/interop`.

```sh
python3 -IB crosscheck.py --repo ../../..
```

This reads public data with `git show` without executing repository code. It compares 26,610 requests derived from [31 record maps and 34 invalid byte inputs](https://github.com/beforeword/protocol/blob/d83b90d535ba21d3ccfb63be31a1ebde17e6beba/core/vectors.json), seven further errors and the [editor example](https://github.com/beforeword/protocol/blob/d83b90d535ba21d3ccfb63be31a1ebde17e6beba/integrations/editor/example.json). The check covers coordinates and selected values. Edit histories, permissions and model replies are outside its scope.

For an outside run, replace the middle command with another implementation. Share the [run details](REPRODUCE.md) in [GitHub Issues](https://github.com/beforeword/protocol/issues/new). Use public examples only.
