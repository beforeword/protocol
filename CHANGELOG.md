# Release history

## 2.0.0-rc.1 · 2026-12-29

First standalone GitHub release of the beforeword Reading Protocol. The [25 reading paths](EDITIONS.md) connect each language edition with the reading rules, technical specification, examples, test results, AI evaluation method and local run guide.

- Added an independent Rust implementation of the UTF-8 record contract and byte comparisons against the TypeScript implementation.
- Added a synchronous host demonstration with revocation, stale permissions and a fresh grant. Added a reversible edit example with exact byte recovery.
- Collected the original test material, 15,000 structural maps, historical wave reports and captured model replies with their original component inventories.
- Added two-reader assignments, a local review form, per-edition score tables, a Unicode-safe JSONL adapter and an offline verification command. Independent human ratings are pending.

### Version map

| Identifier | Scope |
| --- | --- |
| `2.0.0-rc.1` | This repository release. The website calls the project beforeword 2.0. |
| `beforeword/1.0` | Strict UTF-8 records, coordinates and compact widths |
| `beforeword/transform/1.0` | Reversible sessions and saved history |
| `beforeword/guard/1.0` | Optional operation gate |
| `1.0.0-rc.1` | Reference kit and Rust crate versions |
| `0.1.0` | Original English and Russian AI pilot, 456 scheduled positions. The opening sections of the evaluation method document this design. |
| `1.1` | Base benchmark documented in the preserved [benchmark README](benchmark/README.md). The multilingual full comparison has 25 × 228 positions per configuration. |
| `1.2.0` | [Benchmark package](benchmark/manifest.json) including the paired-choice module |
| `1.0` | Separate [answer boundary](results/boundaries/) and [every word](results/all-words/) studies |

The identifiers describe different artifacts. A change to the wording of a guide does not change the wire format. Incompatible wire changes require a new format identifier, fixtures and migration notes. Corrections to published materials belong in a new release with links to both versions. Previous captures stay attributable to their original instructions and scoring keys.

An open candidate invites independent implementation, language review and replication. The release does not claim independent certification or adoption as a standard.
