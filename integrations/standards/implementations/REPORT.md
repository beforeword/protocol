# Internal Go run against draft 00

[Exercise](../CHALLENGE.md) · [Source](go/main.go) · [Run A](evidence/run-a.jsonl) · [Run B](evidence/run-b.jsonl) · [Repeat the checks](README.md#repeat-the-checks)

Both processes returned 230 matching rows. This result concerns the public record map exercise only. It does not establish external implementation, independent review, adoption, certification or standards status.

## Scope and sequence

On 29 December 2026 UTC, an internal coding agent used only the [XML draft](../draft-shebetov-beforeword-protocol-00.xml), the exercise description and [inputs](../lab/inputs.jsonl) as project material for writing the Go candidate and its local tests. The XML and description include worked examples. No project implementation was reused. Three local test functions passed and `go vet` emitted no diagnostics.

The agent recorded the Go source and test digests at 18:39:40 UTC and communicated them before comparison. It ran the candidate twice in separate empty directories, then inspected the [verifier](../lab/verify.py) and ran it with Python 3.12.2. The verifier read the expected rows. The candidate had no file dependencies and read the requests from standard input. The Go files stayed unchanged. Public availability of the vectors and the shared project environment limit any claim about prior access.

The machine reported macOS 15.0, arm64, Go 1.27.5, and Go Unicode tables 17.0.0. The candidate uses the standard library UTF-8 and UTF-16 codecs.

## Results

Each cell lists **matched / different / unreadable / unrun**. Both candidate processes and both comparisons exited with status 0. Each output held 51,349 bytes in 230 LF-terminated lines, with zero bytes on standard error. No missing, extra or reordered IDs were observed. A byte comparison found no difference between A and B. The verifier compared decoded JSON values with the reference. Its self-test accepted two equivalent outputs and rejected twelve corrupted outputs.

| Operation | Size | A | B |
|---|---:|---|---|
| map | 39 | 39 / 0 / 0 / 0 | 39 / 0 / 0 / 0 |
| utf16 | 11 | 11 / 0 / 0 / 0 | 11 / 0 / 0 / 0 |
| span | 45 | 45 / 0 / 0 / 0 | 45 / 0 / 0 / 0 |
| boundary | 45 | 45 / 0 / 0 / 0 | 45 / 0 / 0 / 0 |
| validate | 84 | 84 / 0 / 0 / 0 | 84 / 0 / 0 / 0 |
| identity | 6 | 6 / 0 / 0 / 0 | 6 / 0 / 0 / 0 |
| **Total** | **230** | **230 / 0 / 0 / 0** | **230 / 0 / 0 / 0** |

## SHA-256 at the time of the run

The two source digests identify the frozen revision. The executable digest identifies the local build and may change with the build path or toolchain. The exercise digest refers to the version read before implementation.

| Material | SHA-256 |
|---|---|
| go/main.go | `b32b5fd60b00adcbdbb0e85c9e076eb3c3588c6470df7e8a69f7d298a2ce1d72` |
| go/main_test.go | `efb508371e83c5058238e3d1a012ba121cd0118df625d9f2ba6cd1d5da9cf2f1` |
| Local executable | `9913ee71427cd9fda57c4cf28b712898683f6d5d31c17412ee3eb2d7f18b7f4f` |
| draft-shebetov-beforeword-protocol-00.xml | `d96437a01fce35788643a40b2c26e3d58dd583fd4fd484c67f3a433269aaf811` |
| CHALLENGE.md | `9f9c904bde97b2ec6009f7b3615895230405f855cba22885ed86d460a08db891` |
| lab/inputs.jsonl | `f461bb1ab065e784afc23efea98c9849d24c624c79ee562f7090ac54cdae7c4a` |
| lab/expected.jsonl | `75a6a3e25921037b4f97259179e3771277ec8fd7a3cf7bec7f225fdcfd2b4281` |
| lab/verify.py | `e60a3a4f1ef71d89c0d020001d3e579d257c64448504ef58e010b03aecd43dd0` |
| Run A | `730b72f790ca3d2bacc21842fa921f174117e15e4fa64f3e3d143d075218af59` |
| Run B | `730b72f790ca3d2bacc21842fa921f174117e15e4fa64f3e3d143d075218af59` |

## Reproduction commands

Run from the directory containing this report. The following commands use temporary output paths to preserve the saved evidence. The [check script](check-go.sh) also checks both archived outputs.

```sh
set -eu
export GOTOOLCHAIN=local GOWORK=off GOPROXY=off GOENV=off
work=$(mktemp -d "$PWD/.replay.XXXXXXXX")
trap 'rm -rf "$work"' EXIT
(
    cd go
    go test -v main.go main_test.go
    go vet main.go main_test.go
    go build -buildvcs=false -o "$work/candidate" main.go
)
mkdir "$work/a" "$work/b"
(cd "$work/a" && ../candidate) < ../lab/inputs.jsonl > "$work/a.jsonl" 2> "$work/a.log"
(cd "$work/b" && ../candidate) < ../lab/inputs.jsonl > "$work/b.jsonl" 2> "$work/b.log"
cmp "$work/a.jsonl" "$work/b.jsonl"
python3 -IB ../lab/verify.py --self-test
python3 -IB ../lab/verify.py "$work/a.jsonl"
python3 -IB ../lab/verify.py "$work/b.jsonl"
```

## Additional case and limits

For [the local example](README.md#try-a-selection), lambda, rocket and LF have byte widths 2, 4, 1 and UTF-16 widths 1, 2, 1. Adding these widths from zero gives byte boundaries 0, 2, 6, 7 and UTF-16 boundaries 0, 1, 3, 4. The observed scalar span [1,2) mapped to [2,6) bytes and [1,3) UTF-16 units. The candidate returned `NOT_BOUNDARY` at UTF-16 offset 2. This local calculation had no second-person review and contributes no rows to the score.

The lab reader caps input lines at 1 MiB including LF and limits nesting to 32 levels. It rejects replies over 65,536 bytes including LF and stops early on valid `map` inputs above 512 scalars, which cannot fit in a reply. These are implementation and exercise limits. The draft does not impose them. The JSON writer uses Go member ordering and escaping. The comparison tests decoded values and does not test identical ECMAScript serialization. No session operations, permissions or external completions were evaluated.
