# beforeword/1.0 in Rust

This independent implementation covers the [record layer, sections 1–4](../../specification/en-spec.md). It uses Rust’s standard library and has no external dependencies. The [JavaScript implementation](../src/record.ts) runs separately in the comparison tests. Reversible edits and history belong to `beforeword/transform/1.0` and are outside this crate.

No learned word becomes what it names. That includes “beforeword”, “record”, “authority”, and the words in this sentence. The program records the supplied sequence. A successful comparison establishes agreement on the tested bytes and positions. It cannot establish a final reading, truth, authorship or consent.

## Example

```rust
use beforeword_record::{beforeword, compact_structure, Axis, RecordError, RecordMap};

fn main() -> Result<(), RecordError> {
    let bytes = "Я 🍀\r\n".as_bytes();
    let map = beforeword(bytes)?;
    assert_eq!(map.len(), 5);
    assert_eq!(compact_structure(bytes)?.widths(), "21411");

    let leaf = map.range_of(2, 3)?;
    assert_eq!((leaf.byte_start, leaf.byte_end), (3, 7));
    assert_eq!((leaf.utf16_start, leaf.utf16_end), (2, 4));
    assert_eq!(map.boundary_at(Axis::Utf16, 3), Err(RecordError::NotBoundary(3)));

    let reopened = RecordMap::from_wire(&map.to_wire())?;
    assert_eq!(reopened.restore(), bytes);
    Ok(())
}
```

## API

| Rust | Contract |
| --- | --- |
| `beforeword(&[u8])` | Strict UTF-8. An error points to the first byte of the first invalid sequence within the slice. |
| `from_string(&str)`, `from_utf16(&[u16])` | Rust strings already contain valid scalars. The code unit adapter rejects an unpaired surrogate at its own UTF-16 offset. |
| `record.source()`, `record.cells()`, `record.slots()` | Original text, scalar cells and their half-open slots. Each cell exposes its value, coordinates and `code_point()` label. |
| `structure_only(bytes)`, `record.structure()` | Scalar boundaries on both axes. The standalone structure contains no text. |
| `compact_structure(bytes)`, `CompactMap::from_widths(digits)` | One ASCII digit from 1 through 4 per scalar. `expand_structure()` reconstructs the coordinates. |
| `range_of(from, to)`, `boundary_at(axis, offset)` | Methods on both expanded maps. A range takes constant time. An inverse lookup uses binary search and rejects interior offsets. |
| `to_wire()`, `from_wire(bytes)` | Canonical UTF-8 JSON for each of the three maps. `Span` also has a writer. |
| `record.restore()` | Fresh copy of the validated original bytes. |
| `HEADER` | The five shared fields, including `RECORD_ONLY`, `NONE` and `finalMeaningAllowed: false`. |

The Rust reader accepts **canonical JSON bytes only**, with the field order and escaping of ECMAScript `JSON.stringify` in §3. Extra whitespace, a trailing LF, duplicate keys, reordered keys or equivalent alternative escapes fail validation. JavaScript also provides validators for decoded objects. For a full record, Rust reads the source, rebuilds the entire map and compares every byte before exposing it. Private fields keep the validated map immutable through the public API.

A full map contains the text. Either shorter map still reveals width patterns. For example, `Kirill.` and `Kirill!` share all offsets. Only the full map distinguishes the punctuation.

## Reproduce the checks

With a current stable Rust toolchain and Node 18 or later, run from the repository root.

```sh
cargo test --offline --locked --manifest-path core/rust/Cargo.toml
node conformance/compare.mjs
```

[Ten integration tests](tests/record.rs) and the crate documentation example exercise the Rust API. One test processes all 1,112,064 Unicode scalar values in bounded batches, checking byte recovery, cell values, the expanded compact map and terminal offsets.

The [comparison runner](../../conformance/compare.mjs) builds the [Rust test adapter](examples/conformance.rs) offline. Each input goes to both implementations. The 65 record cases in [vectors.json](../vectors.json) supply 31 valid and 34 invalid UTF-8 sequences. Seven additional error cases cover UTF-16, ranges, boundaries and corrupted maps. Checks specific to JavaScript object types and shared buffers remain in [check.mjs](../check.mjs).

The runner also reads the 25 complete [protocol files](../../protocol/) as bytes. For each valid input it compares all three canonical maps, tests recovery and expansion, checks the whole span, every empty span and every one-scalar span. It compares inverse lookups at every byte and UTF-16 offset, including interior positions and one offset past each end. The original run covered 208,748 valid bytes, 140,331 scalars, 280,774 span comparisons and 349,316 inverse lookups. Totals depend on the exact files checked.

[MIT license](../LICENSE)
