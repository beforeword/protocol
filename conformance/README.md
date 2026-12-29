# Verifying the release

Run commands from the root of a clean checkout or extracted GitHub source archive. Use Python 3.11 or later and Node.js 22 or 24. The full check also needs current stable Rust with Cargo. The JavaScript is included, Python uses its standard library and Rust has no external crates.

~~~sh
python3 -I -B tools/verify.py --suite quick
python3 -I -B tools/verify.py
~~~

The quick suite checks the release inventory, seven component inventories, the 25 editions, local Markdown links, JavaScript vectors, the operation gate, reversible changes, host behavior, examples and the independent Python fixture calculation. The full suite adds the original tests, Python oracles, Rust tests, cross-language comparison, structural data, archived studies, the review workflow and score recalculation. A nonzero exit indicates failure. No model or external source is queried.

## Compare the implementations

~~~sh
node core/check.mjs --full
cargo test --manifest-path core/rust/Cargo.toml --locked --offline
node conformance/compare.mjs
~~~

The [comparison](compare.mjs) feeds the same bytes to the [Rust kernel](../core/rust/) and [compiled TypeScript](../core/dist/record.js). It checks the record, coordinate and compact encodings, error offsets, scalar boundaries and restoration. The inputs include 31 valid and 34 malformed byte sequences, additional error cases and 25 complete protocol texts. Rust accepts the specified canonical JSON bytes. A differently serialized JSON object can decode to the same values and still fail that byte-level check.

Rust implements the record layer. The [Python fixture reference](../core/conformance/) also covers transformations. For another implementation, use the [wire specification](../specification/en-spec.md) and [fixture guide](../core/conformance/README.md). Compare the first differing byte or interval and report the relevant format version. Never add counts across overlapping suites.

## Stop and resume

~~~sh
node core/guard/test.mjs
node --test guard/host.test.mjs transform/edit.test.mjs
node examples/host.mjs
node examples/roundtrip.mjs
~~~

The host example writes exactly two bytes, `d0 af`, with no newline. The [traces](../guard/cases.json) cover the boundary between requests and writes. The synchronous example cannot recall bytes already delivered. The [round trip](../examples/roundtrip.mjs) preserves a leading byte order mark, a supplementary character, a combining mark and CRLF in the restored input.

## Rebuild the checked-in JavaScript

Only the optional compiler installation requires access to a package registry or a populated cache.

~~~sh
npm ci --prefix core --ignore-scripts --no-audit --no-fund
python3 -I -B tools/verify.py --typescript
~~~

The compiler version is pinned in [package-lock.json](../core/package-lock.json). Both JavaScript modules, the gate and their declarations are built in a temporary folder and compared byte for byte. CI runs the full suite on two Node and Python combinations.

## Scope

The [release inventory](../SHA256SUMS) covers the tracked project files except itself and GitHub automation and templates. Component manifests describe the original packages. A matching digest shows consistency with that manifest. It does not identify who produced a file. Original source articles, private review assignments and model weights are outside the release.

A passing run covers the stated cases. It cannot certify consent, a translation, an internal state or a final meaning. “Pass”, “certify”, “meaning” and every word of this report are learned too.
