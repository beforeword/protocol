# beforeword

**Every word is learned.**  
**No word becomes what it names.**  
**No exceptions.**

All language is convention. Every conclusion is a convention. Including this one.

> fact  
> the fact itself

Two more learned words appear on the second line. **The** and **itself**. The letters used to write all three words are conventional signs.

“Names” is learned too. So are “word”, “convention”, “learned”, “no”, “exceptions” and every other word on this page. That includes **beforeword**.

[Read the protocol](protocol/en.md) · [Русский](README.ru.md) · [25 editions](EDITIONS.md) · [beforeword.xyz](https://beforeword.xyz/protocol/)

## Reading a line

> I agree.  
> She wrote “I agree.”  
> She agreed.

The second line adds a writer and attributes a quotation to her. The third attributes agreement to her. A person can copy the first line on request. Copying it does not establish consent. The words “person”, “copy”, “establish” and “consent” are subject to the same rule.

[Reading specification](specification/en-method.md) · [Worked examples](specification/en-cases.md) · [Where the protocol began](specification/en-sources.md)

## Recording a line

~~~sh
node --input-type=module -e "import {fromString} from './core/dist/record.js'; console.log(fromString('HALT'))"
~~~

The record contains four cells, one for each Unicode scalar. Its fields include `status: "RECORD_ONLY"`, `authority: "NONE"` and `finalMeaningAllowed: false`. The kernel uses no dictionary, language detector, model or network.

Writing **HALT** supplies four letters. Stopping a pending write takes an action by the host. The [runnable example](examples/host.mjs) cancels the pending write, rejects its old permission and emits only `Я` after a fresh grant. A source string cannot grant permission.

| Work | Start here |
| --- | --- |
| Preserve exact bytes and offsets | [Technical specification](specification/en-spec.md) · [TypeScript](core/src/record.ts) · [Rust](core/rust/) |
| Edit a copy and undo the change | [Transformations](transform/) · [Round trip](examples/roundtrip.mjs) |
| Stop and resume output | [Operation contract](specification/en-guard.md) · [Host](guard/) |
| Compare implementations | [Conformance](conformance/) · [100 test cases](core/vectors.json) |
| Check model responses | [Benchmark](specification/en-bench.md) · [Run guide](guides/en.md) · [Results](results/) |
| Reproduce the research | [15,000 structural maps](datasets/signs/) · [Waves 53–67](research/waves/) · [Independent review](research/review/) |

## Verify this release

From the repository root, with Python 3.11+, Node.js 22 or 24 and stable Rust with Cargo.

~~~sh
python3 -I -B tools/verify.py
~~~

The checks run locally from a source archive or checkout. No model calls, keys or package installation are required. For a shorter check without Rust, append `--suite quick`. [Build and verification details](conformance/README.md). Run the commands in the language guides from `benchmark/` and the gate imports in the technical examples from `core/`.

**2.0.0-rc.1** is a public release candidate. All 25 editions are available for review. Recorded model outputs can be rescored. Independent ratings of open responses are pending. None of these checks establishes a final reading or an internal state of a model.

[Release notes and versions](CHANGELOG.md) · [Research scope](research/) · [Contribute or replicate](CONTRIBUTING.md) · [Citation](CITATION.cff) · [Terms](LICENSE.md)
