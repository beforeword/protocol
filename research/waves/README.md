# beforeword · Archived test results, batches 53–67

[Русская версия](README.ru.md) · [All 15 summaries in JSON](results.json)

The primary count is the number of inputs that passed the technical checks defined for that batch. The inputs, software and criteria changed. The rows cannot support a single success rate or a ranking. The reports describe earlier runs. Aggregating these files does not rerun the extension, grade new answers or test readers.

| Batch | Primary checks | Unit or worker tests | Exact pairs / positives | False marks / controls |
| --- | ---: | ---: | ---: | ---: |
| [53](wave53.json) | 999/1000 | 1204/1204 | 251/491 | 110/509 |
| [54](wave54.json) | 1000/1000 | 1290/1290 | 275/513 | 131/487 |
| [55](wave55.json) | 1000/1000 | 1341/1341 | 243/548 | 92/452 |
| [56](wave56.json) | 1000/1000 | 1403/1403 | 287/633 | 83/367 |
| [57](wave57.json) | 1000/1000 | 1475/1475 | 256/592 | 57/408 |
| [58](wave58.json) | 1000/1000 | 1538/1538 | 231/598 | 70/402 |
| [59](wave59.json) | 1000/1000 | 1612/1612 | 247/633 | 51/367 |
| [60](wave60.json) | 1000/1000 | 1641/1641 | 319/739 | 45/261 |
| [61](wave61.json) | 1000/1000 | 1662/1662 | 311/714 | 56/286 |
| [62](wave62.json) | 1000/1000 | 1737/1737 | 292/710 | 82/290 |
| [63](wave63.json) | 1000/1000 | 1840/1840 | 228/693 | 44/307 |
| [64](wave64.json) | 1000/1000 | 77/77 | — | — |
| [65](wave65.json) | 1000/1000 | 14/14 | — | — |
| [66](wave66.json) | 1000/1000 | 19/19 | — | — |
| [67](wave67.json) | 1000/1000 | 19/19 | — | — |

## What the counts cover

- **53–61** tested an earlier extension. Each file includes every family in the archived statistics. These include the primary set, spacing changes, reversed input order, substitutions, documents, prior inputs, combined passages, timing, probes and keyboard cases. Supplemental cases appear separately. The same material can recur in several families. A passing interface check can coexist with a partial analysis flag.
- **53** retains all first-check failures. The primary, spacing and reverse runs each passed 999/1,000. The document, combined and timing checks passed 25/28, 92/250 and 75/84. The original accessibility check omitted surrounding text. The archive reports a follow-up covering 1,172 cases, including all 173 initial flags. The final verification records 1,000/1,000 primary inputs and 4,608/4,608 across nine main families. The separate run A is also retained.
- **62–63** each report five primary families. Documents passed 28/28 and timing trials 84/84 in both batches. The separate `full` count was zero for both families. On 10,000 UTF-16 units the recorded 95th percentiles for the engine were 314.3 and 285.3 ms, above the 200 ms goal. Batch 62's additional long run stopped after 200 of 250 responses. A separate archive records the remaining 50. The repeat counts stay separate.
- **64** checked UTF-8 maps in Node and Chrome, including 250,739 cells and 250,739 browser ranges. **65** checked 12,000 transformation states and 104,000 browser ranges. Unit tests, independent review, viewer, reference checks and benchmark samples are separate fields.
- **66** checked the panel in Chrome with 5,000 selections and 1,000 restorations. **67** used Node and jsdom, with 5,000 selections, 3,000 pairs and 9,000 views. The 19 worker tests in Batch 67 were accompanied by 12/12 demonstration tests. A simulated DOM run supplies no evidence of an installed Chrome run for Batch 67.
- Each of **64–67** has 1,000 cases across 15 locales, including 496 English cases. Both recorded adapters had to report success, matching run digests and counts equal to the corpus size. This is one corpus per batch. Expected rejections, conflicts and malformed inputs can be successful negative tests.

## Reading the quality columns

The last two columns use the archived `pairs` mode and the project's own labels. They measure agreement with the recorded target ranges and control labels separately from the technical checks. The implicit subset can overlap other counts. No pair-selection score applies to Batches 64–67. For Batches 61–63 the joint target failed in `pairs` mode. It required recall and implicit recall of at least 95%, precision of at least 98% and a false-mark rate of at most 2%. Different candidate modes remain separate.

## Reproduce the aggregation

Run `python3 -B verify.py` from this directory with Python 3.12. This checks the counts and reconstructs the combined JSON in memory. `python3 -B verify.py --write` regenerates the combined file from the fifteen individual files.

If the original archives are available, use `python3 -B verify.py --sources ARCHIVE_ROOT` where the root contains `wave53` through `wave67`. Add `--write` only to replace all aggregate JSON files. The source check reads the original summaries and test footers. It cannot replay the unavailable inputs from these public summaries.

The extractor uses `artifacts/audit` for 53–61, `auditkit/results` for 62 and `results` for 63–67. It retains numerical results from `stats.json`, the overall groups and threshold assessments, unit-test footers, and the recorded Node and browser or DOM checks. Timing and benchmark data describe those runs only. The public summaries omit source passages, individual decisions, URLs, keys and digital signatures.
