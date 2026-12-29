# Implement a UTF-8 record map from the draft

[Русский](CHALLENGE.ru.md) · [RFCXML draft 00](draft-shebetov-beforeword-protocol-00.xml) · [Input vectors](lab/inputs.jsonl) · [Report form](REPORT.md)

**Can a byte reader and a UTF-16 editor recover the same selection without sharing code?** Implement the three maps in the author's draft using any language. Check 230 public cases. A single reproducible counterexample is useful even if the rest of the implementation is unfinished.

The bytes `d0af20f09f8d800d0a` encode `Я 🍀\r\n`. The clover occupies bytes [3,7) and UTF-16 units [2,4). Byte 4 and UTF-16 offset 3 both lie inside it. A second test asks whether `!` and `.` can have identical widths yet different bytes.

No learned word becomes what it names. This includes Beforeword, “valid”, “identity” and every word of this challenge.

## Lab procedure

1. Save this text, the XML and [inputs.jsonl](lab/inputs.jsonl). Record the revision, date and file digests from [SHA256SUMS](lab/SHA256SUMS). No project library, network, model, account or submission is required. The XML is source material for implementers. The JSONL framing and reply labels below belong to this exercise.
2. For a run without project code, give the implementer just those materials. Keep the [expected rows](lab/expected.jsonl), project sources and prior output away from the candidate until its source revision or executable digest is fixed. Public vectors are available to everyone, so this procedure cannot establish blindness by itself. Describe any prior access.
3. Run in an empty working directory with the input file on standard input. Write responses to standard output and diagnostics separately. For example, `./candidate < inputs.jsonl > run-a.jsonl 2> run-a.log`. Repeat in a fresh process as run B. Retain both outputs, build instructions, exit codes and hashes. Never dispatch on the ID or read the expected answers in the candidate.
4. Compare decoded JSON values for A versus B and each run versus the expected rows. Record differences before making changes. Keep a corrected run under a new revision. If possible, choose one new input and have a second person calculate its boundaries by hand before running it. Report that case separately.
5. Fill in [REPORT.md](REPORT.md). Keep private text and credentials out of examples. Results can remain local. Sharing a report is optional.

## Conformance protocol

One input or output object per UTF-8 line, terminated by LF. No transport BOM, blank lines, duplicate member names, NaN or infinities. Preserve order and echo each string `id` exactly once. Each reply has exactly `id` and `result`. The result contains only the fields specified below. Use lowercase hexadecimal, two digits per byte, including leading zeroes. An empty byte sequence is `""`. The lab reader limits each **reply** to 65,536 bytes including LF. The draft sets no such line limit.

| Input operation and fields | Required result | Rows |
|---|---|---:|
| `map` with `hex` | `record`, `structure`, `compact` as specified in the XML, `expanded` as the structure reconstructed from the compact map, and `recovered` as hexadecimal from the validated record's cells. Malformed bytes give only `error="INVALID_UTF8"` and `offset` at the first byte of the first ill-formed sequence. | 39 |
| `utf16` with `units` | Decode the integer array as ordered UTF-16 code units. Return `hex` of strict UTF-8, or only `error="INVALID_UTF16"` and `offset` of the first unpaired surrogate in code units. | 11 |
| `span` with `widths`, `from`, `to` | Expand widths. Return `from`, `to`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End` for the half-open scalar span. Invalid endpoints give only `error="INVALID_RANGE"`. | 45 |
| `boundary` with `widths`, `axis`, `offset` | Exact inverse lookup on `byte` or `utf16` returns `index`. An in-bounds interior offset returns `error="NOT_BOUNDARY"` and the supplied `offset`. Other invalid requests give only `error="INVALID_RANGE"`. | 45 |
| `validate` with `form` and `map` | Check against the named form `record`, `structure` or `compact`. Return boolean `valid`. Include `recovered` only for a valid record. Check exact members, constants, slots, scalar labels, widths and continuity. | 84 |
| `identity` with `record` and `hex` | All supplied records in this group are valid. Recover the bytes from the cells, compare them with the separately retained hex and return boolean `same`. | 6 |

Preserve the sign of negative zero in input numbers until validation. Booleans and strings cannot substitute for indices. Reject fractions, reversed spans, unknown axes, unsafe integers and offsets beyond the last endpoint. Preserve the initial U+FEFF inside text, CR and LF separately, NUL, combining signs and direction controls. Never normalize or round. JSON member order and equivalent string escapes do not affect the comparison. Types, array order, exact code points and all member names matter.

Example input and output, in that order, outside the scored file

```json
{"id":"try","op":"boundary","widths":"21411","axis":"utf16","offset":3}
{"id":"try","result":{"error":"NOT_BOUNDARY","offset":3}}
```

## Compare and report

A complete match requires 230 correct responses in order in each run, both processes exiting successfully and no extra rows. Report the six counts separately. Missing, unrun or undecodable cases stay visible. A partial report may identify the first divergence without claiming a full match. This exercise confers no certification, adoption or standards status.

A laboratory may use its own comparator. The optional [standalone verifier](lab/verify.py) needs only Python 3.11+ and the files in their published layout. From this directory use the following commands, with the candidate files saved here or their paths adjusted.

```sh
python3 -IB lab/verify.py --self-test
python3 -IB lab/verify.py run-a.jsonl
python3 -IB lab/verify.py run-b.jsonl
```

For a separate exercise on grants, edits and external completions see [the session suite](../interop/README.md). Its 1,706 rows have a different scope and score. [Project](https://beforeword.xyz/protocol/) · [Draft context](README.md)
