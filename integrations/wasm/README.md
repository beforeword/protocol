# Beforeword · experimental WebAssembly byte sessions

[Русский](README.ru.md) · [C source](beforeword.c) · [Module](beforeword.wasm) · [JSONL contract](../interop/README.md)

One WebAssembly instance holds one original. After a trusted host grants an operation, changing even one byte outside an extraction invalidates the session. A successful local return permits one comparison with a separately supplied result. The module neither calls a model nor sends the result anywhere.

No learned word becomes what it names. This applies to “grant”, “release”, “passed”, Beforeword and every word on this page.

## Reproduce from the repository root

The checked-in module is 2,573 bytes. It has zero imports, uses no WASI and fixes linear memory at three 64 KiB pages. All hosts load this file. Each line starts a fresh instance.

```sh
node integrations/wasm/test.mjs --interop
node integrations/wasm/run.mjs < integrations/interop/inputs.jsonl | python3 -IB integrations/interop/verify.py -
```

The Node tests cover 297 generated edit sessions, invalid UTF-8, boundary lengths, rejected inputs, replay, memory growth and imports. The interop check compares 1,706 rows and 8,068 steps. These comprise 1,500 study paths and 206 controls, including four complete record maps.

For Python 3.11+, install Wasmtime in a virtual environment. The second command reads the fixtures and compares all rows. The optional `--stdio` mode accepts input without opening the expected responses.

```sh
python3 -m pip install wasmtime==51.0.0
python3 -IB integrations/wasm/run_python.py
python3 -IB integrations/wasm/run_python.py --stdio < integrations/interop/inputs.jsonl | python3 -IB integrations/interop/verify.py -
```

The [Go adapter](go/main.go) uses wazero v1.12.0 with Go 1.25 or later. Its first build can fetch dependencies pinned in [go.sum](go/go.sum).

```sh
(
  cd integrations/wasm/go
  go mod download
  go mod verify
  go vet ./...
  go run . < ../../interop/inputs.jsonl | python3 -IB ../../interop/verify.py -
)
```

The [JavaScript bridge](bridge.mjs) also accepts a precompiled module in a browser. It has no Node-specific imports. The following example operates on the exact bytes of `[x]`. Supply the module bytes from a trusted copy.

```js
import {run} from "./bridge.mjs";
const module = await WebAssembly.compile(moduleBytes);
const row = run(module, {id: "local", steps: [
  ["halt", "5b785d"],
  ["grant", "extract", {left: "[", right: "]"}],
  ["resume", "5b785d", "extract", {left: "[", right: "]"}],
  ["take"], ["release", "78", "stop"], ["release", "78", "stop"]
]});
console.log(row.results.slice(-2)); // [["RELEASE", true, "78"], ["HALT", false, null]]
```

Create an offline browser demo with the module, bridge and public fixtures embedded. Choose a new output file and open it in a browser that supports WebAssembly and gzip decompression streams.

```sh
python3 -IB integrations/wasm/demo.py beforeword-wasm.html
```

## Rebuild

Use Zig 0.14.1 on PATH or set `ZIG` to the compiler executable. Rebuilding twice with the same toolchain produced identical bytes. SHA-256 for the included module is `cbee3a8492f9ff14d5589c6f39bc6b0a7ec562c5504f0767c251f69d222e9d2f`.

```sh
out=$(mktemp -d)
sh integrations/wasm/build.sh "$out/rebuilt.wasm"
cmp "$out/rebuilt.wasm" integrations/wasm/beforeword.wasm
```

## ABI

All numbers are signed i32 at the boundary. `io()` gives the offset of a 16,392-byte region in exported `memory`. Write only within that region. Call `step(kind,n,op,a,b)` once per transition. Its return is the requested kind on success and zero on rejection. Use `size()` for the number of readable output bytes at `io()`. Zero represents an empty result. Minus one means no output. Copy the bytes before reusing the region.

| kind | n | op | action |
|---|---|---|---|
| 1 HALT | original bytes | 0 | Validate strict UTF-8, retain the original and echo its bytes |
| 2 GRANT | 0 | operation | Bind the host's grant to the held original |
| 3 RESUME | original bytes | operation | Require the bound bytes, operation and operands |
| 4 TAKE | 0 | 0 | Compute and return the local result once |
| 5 RELEASE | candidate bytes | 1 for exact finish string `stop`, otherwise 0 | Check the separately supplied bytes once |
| 6 RENEW | 0 | operation | Grant anew after RETURN or RELEASE on the same original, retiring an unspent comparison |
| 7 RECORD | input bytes | 1 source, 2 quote, 3 request, 4 metadata | Map input independently without changing the session |

Byte counts are lengths, with `-1` for absent or oversized input. Pass `-1` for each unused operand. Operations are 1 ASCII upper, 2 scalar reverse, 3 replace (old, new), 4 count (character), 5 wrap (left, right) and 6 extract (left, right). Each operand is a Unicode scalar value. Extraction requires each delimiter exactly once and the left delimiter first. The original accepts 4,096 scalars, wrapping can produce 4,098. BOM, NUL, combining marks and line endings are preserved as supplied. Any failed session transition closes that instance permanently. RECORD is separate and cannot reopen it.

For RECORD, `cells()` gives the scalar count. `cell(i,field)` provides the scalar value (0), byte start (1), byte end (2), UTF-16 start (3) and UTF-16 end (4). Offsets start at zero and end positions are exclusive. The host formats these fields, role labels, flags and JSON. It also maps argument names and the finish string to integers.

## Scope

The tests compare the public JSONL observations. They do not establish equivalence for every possible input, external review or production readiness. The runtime adapters are readers for trusted fixtures. A hostile caller able to write arbitrary linear memory, replace the module, start another instance or invoke GRANT can bypass host policy. Keep the instance private, serialize calls and discard it after use. A failed transition does not securely erase memory. The standalone module holds no cross-process state. The separate host checks below cover process races and restarts. The host controls any actual transmission.

The interop byte notation requires lowercase hexadecimal. Run `python3 -IB integrations/wasm/test_wire.py` from the root to test ten edge cases on Node. Add `--python --go` after installing Wasmtime and the Go dependencies to include those adapters.

## Keep a decision across restarts

The [durable host](../../core/reading/DURABLE.md) coordinates workers on one local SQLite file. The [optional Wasmtime checker](durable_wasm.py) validates the module digest, gives a private instance 196,608 bytes of memory and five million Wasmtime fuel units, and recomputes each permitted edit before RETURN is committed. The host keeps the ticket and enforces single use across instances. The module's ABI and bytes stay the same.

```sh
python3 -IB integrations/wasm/test_host.py -v
python3 -IB core/reading/replay_durable.py --wasm
python3 -IB integrations/wasm/bench.py --count 5000 --disk 100 --wasmtime
```

The host test races eight processes with separate Wasmtime engines for one RETURN and one RELEASE. The replay verifies all 1,706 JSONL rows, including 1,407 successful returns checked again by the module. It can take several minutes on a synchronously flushed filesystem. Test adapters accept one string ID, 1–64 steps and the documented argument counts. Each standard-input reader bounds a line to 262,144 bytes before LF. The wire tests include seven malformed rows for each selected adapter. These readers expect trusted fixtures. Do not expose the grant interface to an external caller.

## Latency sample

[Raw measurements](bench.sample.json) cover a serial extraction from 27 bytes and a separate fixed 10-byte candidate ending in `stop`. Each session includes HALT, GRANT, RESUME, RETURN and RELEASE. The Node path includes creation of an instance, the JavaScript bridge and byte conversion. Compilation is timed separately. The Python paths open a connection per step, produce Core maps and commit to local disk. The additional Wasmtime calculation uses a fresh instance for each RETURN.

| Path | Samples after warm-up | Median | 95th percentile | 99th percentile |
|---|---:|---:|---:|---:|
| Node with WebAssembly | 5,000 | 0.106 ms | 2.073 ms | 8.308 ms |
| Python with SQLite | 100 | 201.632 ms | 337.129 ms | 630.109 ms |
| Python with SQLite and Wasmtime | 100 | 126.990 ms | 161.833 ms | 242.835 ms |

The machine was running other work during this sample. The three series were collected separately. Disk flushes, scheduling and load varied between runs. The measurements do not isolate the cost of the additional comparison or establish a speed advantage. The first observation and warm-up calls are excluded from these percentiles. The sample records versions, first-run duration and serial throughput. No model call or network round trip is included.
