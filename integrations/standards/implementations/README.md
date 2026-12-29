# UTF-8 record maps in Go

[Draft 00](../draft-shebetov-beforeword-protocol-00.xml) · [Exercise](../CHALLENGE.md) · [Go source](go/main.go) · [Tests](go/main_test.go) · [Run report](REPORT.md)

This internal port of the six exercise operations uses only the Go standard library. The source was frozen before comparison. Both saved runs matched 230 of 230 public rows. This exercise supplies no evidence of external adoption or certification.

## Try a selection

From this directory, use a local Go toolchain to run the candidate on standard input. The candidate reads one JSON object per line. Diagnostics go to standard error.

```sh
cd go
go run main.go <<'JSON'
{"id":"text","op":"utf16","units":[955,55357,56960,10]}
{"id":"sel","op":"span","widths":"241","from":1,"to":2}
{"id":"cut","op":"boundary","widths":"241","axis":"utf16","offset":2}
JSON
```

The text is `λ🚀` followed by LF. The rocket starts after the two bytes of lambda. Its four bytes occupy two UTF-16 units. UTF-16 offset 2 falls inside the surrogate pair.

```jsonl
{"id":"text","result":{"hex":"cebbf09f9a800a"}}
{"id":"sel","result":{"byteEnd":6,"byteStart":2,"from":1,"to":2,"utf16End":3,"utf16Start":1}}
{"id":"cut","result":{"error":"NOT_BOUNDARY","offset":2}}
```

## Repeat the checks

Run this command from the directory containing this README with Go, Python 3.11 or later, a POSIX shell, `mktemp` and `cmp` available. The directory must be writable for temporary files.

```sh
sh check-go.sh
```

The [script](check-go.sh) runs the local tests and `go vet`, builds the candidate offline, then launches two processes in distinct empty working directories. It compares their bytes and runs the lab verifier against both fresh outputs and both saved outputs. The project verifier runs separately from the Go implementation.

## Scope

- `map` decodes strict UTF-8 and builds three maps. Expansion uses only the compact widths. Recovery joins validated cell values.
- `utf16` checks for a complete surrogate pair before decoding a supplementary scalar.
- `span` and `boundary` use exact scalar boundaries. No rounding is applied.
- `validate` compares each submitted map with the object reconstructed from the source, byte endpoints or widths for its form. `identity` compares recovered bytes with a separately supplied byte sequence.
- The exercise expects well-formed requests. The reader checks for duplicate object members and keeps negative zero and fractions distinct from valid indices. The transport limits and serialization choices are in the [report](REPORT.md).

For a new implementation based only on the specification, start with the [exercise](../CHALLENGE.md), draft and input file. Keep the Go code, saved replies and verifier aside until the new source revision is fixed.
