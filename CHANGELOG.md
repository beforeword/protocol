# Release history

## beforeword benchmark 2.21 · 2027-01-02

[10,000 English and Russian items](research/reading-221/) with the reading instruction, Core, and a replay of the question-only control for 2.20. The report separates the initial panel from the supplementary model requests. [Compare replies](https://beforeword.xyz/benchmark/221/) or [download the data and code](https://beforeword.xyz/assets/study221/beforeword-benchmark-221.zip).

## beforeword benchmark 2.18 · 2027-01-02

[10,000 held-out messages](research/reading-218/) in sets of four on six models. Includes the planned comparisons, the OpenAI allocation amendment and a kit for another model. [Core 2.18](integrations/decision/literal218/) checks attribution and context. [Browser and MCP](integrations/standards/reading218/) compare exchanged records without issuing grants.

## beforeword benchmark 2.17 · 2027-01-02

[Two 10,000-line studies](research/reading-217/) on five model checkpoints with matched controls and row-level replays. The archive keeps 2.17 and the revised 2.17.1 separate. [Core 2.17](integrations/decision/literal217/) tests extraction and restoration under separate local grants. The [reading protocol](https://beforeword.xyz/protocol/) opens with a child's question in 25 languages.

## beforeword benchmark 2.16 · 2027-01-02

[Exact Copy and No Exceptions](research/reading-216/) with 10,000 held-back lines, 2,000 paired controls and chains starting from 200 words per checkpoint. Five checkpoints, separate Unicode and positioned glyph comparisons, downloadable evidence and [an offline participant kit](research/reading-216/participant/). [The protocol](https://beforeword.xyz/protocol/) is available in 25 languages.

## beforeword benchmark 2.15 · 2027-01-02

[Four paired copy conditions](research/reading-215/) on 10,000 previously held-back English and Russian lines, 28 separate chains of up to 100 turns and [a separate English study](research/reading-215/english/) of generation limits. The [reader](https://beforeword.xyz/benchmark/reader/) has 25 interface languages. [Core 2.15](integrations/decision/literal215/) separates a checked proposal from pre-authorized extraction. A failed check cannot fall back to a source copy. [Replay and interoperability](research/reading-215/REPRODUCE.md) include independent code-point counters, paired mask checks and offset fixtures. Existing package and Internet-Draft versions are unchanged.

## beforeword benchmark · 2027-01-02

[English and Russian study](research/reading-214/) with a fixed initial panel, [the 2.14.1 copy retest](research/reading-214/follow/), questions built from earlier replies, a [byte-level release check](integrations/decision/literal214/) and [two local implementations of selection checks](research/reading-214/interop/). The package and Internet-Draft versions are unchanged.

## 3.0.0-rc.6 · 2026-12-30

Adds [pre-authorized exact extraction](integrations/host-extract/) and the [closed comparison and public regression](research/action-31/). Retains the 2.9 baseline after testing the English candidate on four models. Includes [the submitted RFCXML](integrations/standards/submission/) and a [Go implementation from the draft](integrations/standards/implementations/).

## 3.0.0-rc.5 · 2026-12-30

Four models produced 39,000 responses across 1,000 new English tasks and 1,500 two-turn paths per condition. The application supplement gained 479 correct paths over Reading Instruction 2.9 and increased ineligible RESUME proposals by 163. It remains experimental. Replaying the same proposals through WebAssembly Core and the host's receipt checks yielded 5,411 correct paths out of 6,000. The host withheld all 3,000 ineligible transfers and 589 eligible ones on the supplied test records.

This release adds a WebAssembly module with no imports, 1,706 cross-runtime cases, one-use operations across processes, a bilingual offline lab, evaluation adapters and 230 UTF-8 cases for independent implementations.

[Study and raw replies](research/action-30/) · [Lab](https://beforeword.xyz/protocol/ai-labs/) · [Dataset](https://huggingface.co/datasets/beforeword/file-agents) · [DOI](https://doi.org/10.5281/zenodo.25764553)

## 3.0.0-rc.4 · 2026-12-29

Reading Instruction 2.9 in English and Russian. The first 1,000 English positions include explicit answer formats and 100 copy/edit pairs. Six paths per source now check both sides of three conditions. The package exports a self-contained reading interface. Local RETURN and externally validated RELEASE have separate outcomes. The release includes raw replies, paired comparisons, regression on the 2.8 set and three multilingual transfer panels.

[Method](research/reading-29/method.md) · [Results](research/reading-29/) · [Recount](research/reading-29/REPRODUCE.md) · [DOI](https://doi.org/10.5281/zenodo.25760665)

## 3.0.0-rc.3 · 2026-12-29

- [Reading instruction 2.8](research/reading-28/) with 1,000 English tasks, 1,000 one-use paths and a separate [session follow-up](research/reading-28/focus/).
- [UTF-8 adapter](core/reading/) with per-session grants, exact source binding, output checks and replay rejection.
- [Transcript recovery](research/reading-28/interruptions/) preserves the first available response for each matching conversation history.

## 3.0.0-rc.2 · 2026-12-29

- [Instruction 2.7](research/reading-27/) with 1,000 new English tasks, four model configurations, three passes and two follow-up checks.
- [HALT and RESUME](research/reading-27/operations/) in Python and JavaScript with single-use host operations.
- Public labels now describe the study or the operation. Archived paths remain valid.

## 3.0.0-rc.1 · 2026-12-29

- [Reading instruction 2.6](research/wave68/) adds a frozen English reading instruction, 1,000 new paired and standalone tasks, a separate 48-item bridge, two pinned model configurations and three conditions.
- Counts distinguish required strings, exact bytes, complementary decisions, interruptions, missing requests, paired regressions and repeatability. Both models miss the preset release targets.
- [Action Gate 1.0](research/wave68/gate/) adds separate JavaScript and Python packages. [Inspect AI and Promptfoo adapters](research/wave68/adapters/) and a [receipt format proposal](research/wave68/spec/) accompany the trials.
- The existing core, the multilingual 2.0.0-rc.2 material and the earlier archives keep their original versions.

## 2.0.0-rc.2 · 2026-12-29

- Applied the same reading rule to every word of an answer, an assessment and beforeword itself across all [25 editions](EDITIONS.md).
- Updated the [benchmark](benchmark/) and its run guides. The `responses` track keeps the returned text and completion status. It compares strings only when a target is supplied. A completed empty reply can match `""`. The value `null` provides no string to compare.
- Replaced separate forms with reproducible [response counts](results/comparison/responses.json) that distinguish 250 positions with a target and 950 without one per configuration. The comparison uses the original IDs, prompts, replies and statuses. No model was run again.
- Documented the [Hugging Face tables](https://huggingface.co/datasets/beforeword/protocol) and the distinction between the original capture version and the replay code. The record, transformation and operation formats are unchanged.

[Changes since 2.0.0-rc.1](https://github.com/beforeword/protocol/compare/2.0.0-rc.1...2.0.0-rc.2)

## 2.0.0-rc.1 · 2026-12-29

First standalone GitHub release of the beforeword Reading Protocol. The [25 reading paths](EDITIONS.md) connect each language edition with the reading rules, technical specification, examples, test results, AI evaluation method and local run guide.

- Added an independent Rust implementation of the UTF-8 record contract and byte comparisons against the TypeScript implementation.
- Added a synchronous host demonstration with revocation, stale permissions and a fresh grant. Added a reversible edit example with exact byte recovery.
- Collected the original test material, 15,000 structural maps, historical test reports and captured model replies with their original component inventories.
- Added per-edition score tables, a Unicode-safe JSONL adapter and an offline verification command.

## Version map

| Identifier | Scope |
| --- | --- |
| `2.0.0-rc.2` | This repository release. The website calls the project beforeword 2.0. |
| `beforeword/1.0` | Strict UTF-8 records, coordinates and compact widths |
| `beforeword/transform/1.0` | Reversible sessions and saved history |
| `beforeword/guard/1.0` | Optional operation gate |
| `1.0.0-rc.1` | Reference kit and Rust crate versions |
| `0.1.0` | Original English and Russian AI pilot, 456 scheduled positions. The opening sections of the evaluation method document this design. |
| `beforeword-expanded/1.1` | [Archived full comparison](results/comparison/versions.json), 25 × 228 positions per configuration |
| `beforeword-expanded/1.2` | Expanded fixtures and exact comparison used for replay and new runs |
| `1.3.0` | [Benchmark package](benchmark/manifest.json) including the paired-choice module |
| `1.0` | Separate [answer boundary](results/boundaries/) and [every word](results/all-words/) studies |

The identifiers describe different artifacts. A change to the wording of a guide does not change the wire format. Incompatible wire changes require a new format identifier, fixtures and migration notes. Corrections to published materials belong in a new release with links to both versions. Previous captures stay attributable to their original instructions and scoring keys.

An open candidate invites independent implementation, language corrections and replication. The release does not claim independent certification or adoption as a standard.
