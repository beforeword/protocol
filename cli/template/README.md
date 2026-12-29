# beforeword · Offline reader and P23 replay

**Every word is learned. No word becomes what it names. No exceptions.** This includes “word”, “names”, “truth”, “match” and “beforeword”.

Node.js 20 or newer. One command downloads the versioned package and runs a short example.

```sh
npx --yes https://beforeword.xyz/protocol/files/beforeword-protocol-2.0.0-rc.2.tgz demo
```

For repeatable CI, download the tarball once, verify its SHA-256 against an independently retained digest and extract into a clean directory. Keep the version and digest in your repository. The extracted CLI has no runtime dependencies, install scripts, model calls or network requests.

```sh
tar -xzf beforeword-protocol-2.0.0-rc.2.tgz
node --test package/cli.test.mjs
node package/cli.mjs replay
printf '%s' 'Я' | node package/cli.mjs record
printf '%s' 'HALT' | node package/cli.mjs guard RECORD_ONLY
```

## Read raw bytes

`record` returns the complete map, including the original text. `compact` returns the header and byte widths. Structural information can still identify patterns. Both commands read the entire standard input as strict UTF-8. Bound input size and memory at the host when processing untrusted data.

## Gate an operation in CI

```sh
printf '%s' 'I checked the file.' | node package/cli.mjs guard TRUTH
```

This command deliberately exits with status **2**. Standard output stays empty. A diagnostic goes to standard error. Inspect the exit status before processing output. Keep stderr separate. A completed empty record also writes zero bytes and exits **0**.

| Command or condition | Exit | Standard output |
| --- | ---: | --- |
| `guard RECORD_ONLY` with valid UTF-8 | 0 | Exact input bytes, including BOM, CRLF and trailing whitespace |
| `guard TRUTH`, `OBJECT`, `AUTHORITY`, `FINAL_CONCLUSION` or unknown operation | 2 | Empty |
| Malformed UTF-8 on an allowed read | 3 | Empty |
| Incorrect command syntax | 64 | Empty |
| I/O or package failure | 1 | Discard any output |

Only the trusted controller chooses the operation. The guard rejects prohibited operations before reading stdin. It never derives a permission, diagnosis, judgment or conclusion from the input. The four characters `HALT` can pass as source text. The host consumes each valid ticket once. For direct integration import `@beforeword/protocol-cli/record`, `/gate` and `/host` after installing from the fixed tarball.

## Replay the contrast

`replay` emits deterministic JSON. It counts exact matches to two distinct keys for the same quoted reply in each of 25 language editions. The action claim has key U. The statement claim has key E. The paired count requires both. The package carries 50 prompts and the relevant fields of 100 archived responses from two configurations. P23 was selected after collection. The editions share material. The counts describe these replies under the given premises. They provide no overall ranking, independent replication or measurement of internal interpretation.

[Reading protocol](https://beforeword.xyz/protocol/) · [Full benchmark and capture instructions](https://huggingface.co/datasets/beforeword/protocol) · [Archived release](https://doi.org/10.5281/zenodo.25745761)

`SOURCE.json` pins the upstream commit and file hashes. `P23.json` contains projected rows in language and side order. Source prompts and keys are joined by ID against each archived machine capture. `SHA256SUMS` covers the packaged files except itself. The CLI and fixture projection were assembled separately from the frozen release. The bundled core and guard source files remain byte-identical.

The original license notice in `core/LICENSE` applies to the core. See `LICENSE.md` for component scope. No new blanket license is applied.
