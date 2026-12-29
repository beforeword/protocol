# beforeword · Fragment index for batches 53–67

This release identifies 15,000 input fragments from 15 development batches. It contains public source addresses, section locators, sizes and SHA-256 digests. The passages, source files, judgments and private file locations are excluded. Use the index to check coverage, compare exact inputs and reproduce byte comparisons where the original material is available.

## Coverage

Each batch contains 1,000 positions. English accounts for 496 positions per batch and 7,440 overall. Each of the other 14 locale labels accounts for 36 per batch and 540 overall. Portuguese and Chinese each have two labels. These are the recorded labels. Language identification was not repeated.

| Batch | Rows | Distinct digests | URLs | With byte spans |
| --- | ---: | ---: | ---: | ---: |
| 53 | 1000 | 1000 | 213 | 0 |
| 54 | 1000 | 1000 | 217 | 0 |
| 55 | 1000 | 1000 | 247 | 0 |
| 56 | 1000 | 1000 | 240 | 0 |
| 57 | 1000 | 1000 | 228 | 0 |
| 58 | 1000 | 1000 | 227 | 0 |
| 59 | 1000 | 1000 | 225 | 0 |
| 60 | 1000 | 1000 | 238 | 0 |
| 61 | 1000 | 1000 | 248 | 0 |
| 62 | 1000 | 1000 | 357 | 0 |
| 63 | 1000 | 1000 | 360 | 0 |
| 64 | 1000 | 1000 | 230 | 1000 |
| 65 | 1000 | 1000 | 274 | 1000 |
| 66 | 1000 | 1000 | 303 | 1000 |
| 67 | 1000 | 1000 | 260 | 1000 |

There are 3,867 distinct URL strings on 35 hosts. All 15,000 fragment digests are distinct. No exact fragment digest from an earlier batch recurs in a later one. The inputs contain 3,723,451 UTF-8 bytes in total and range from 20 to 919 Unicode code points. Several fragments can come from one document. Distinct digests do not establish independent observations, distinct ideas, population coverage or suitability for evaluating a model.

## How the index was built

For batches 53–63 the input arrays were joined to the assessment records by position. Both the locale and the full decoded text had to match. For batches 64–67 the source registers had to match on index, locale, fragment digest and byte length. For every batch, the SHA-256 digests of the input file and its metadata file were compared to the saved checksums for that batch. The historical file digests in the batch 67 audit were checked separately. Those references point to the input files for batches 58 and 63 and to the assessment records for the other batches through 63.

The section labels in batches 53–63 identify paragraphs and, where available, sentence positions in extracted material. Offsets inside a fragment or a processed paragraph do not give byte positions in a full source file. For these 11,000 rows the three source byte fields are null. The other 4,000 records refer to 1,067 complete source snapshots. At build time, all 1,067 local snapshots matched their recorded file digests, and all 4,000 byte spans matched the corresponding input digests. No live pages were requested. A URL can later serve different content.

## Files and fields

`fragments.jsonl` has one JSON object per line in UTF-8, with LF line endings. The pair `wave`, `index` identifies a position. The index starts at zero in each batch and follows the order of the input array.

- `locale`, `url` and `section` retain the locale, public address and locator from the source record. URLs are counted as exact strings, including the article identifier when present. An HTML path in a section is a document locator.
- `fragment_sha256` covers the exact decoded input string encoded as UTF-8. No trimming, case change, normalization, line-ending conversion or extra final newline is applied. `utf8_bytes` counts those bytes. `code_points` counts Unicode code points.
- `source_sha256` covers the complete source file where supplied. `byte_start` is zero-based and inclusive. `byte_end` is exclusive. Slice the original bytes before decoding.

`audit.json` contains the two file digests for each batch, the digest of the JSONL file, and overall and per-batch coverage. `input_sha256` and `metadata_sha256` cover complete original JSON files, including formatting. A separate count found 15,000 distinct forms after NFKC normalization, Unicode case folding and retention of alphanumeric characters only, using Unicode 13.0.0. This secondary comparison does not change the released digests.

## Offline validation

Use Python 3.9 or newer with the standard library. From the unpacked directory run the first command for the index alone. The other two commands require separately supplied local material.

```sh
python3 -B validate.py
python3 -B validate.py --inputs INPUTS
python3 -B validate.py --sources SNAPSHOTS
```

The default check compares `SHA256SUMS`, the fixed JSONL digest, row structure, ordering, byte lengths, coverage and uniqueness. It cannot derive a passage from a digest. For `--inputs`, place the 15 original input arrays in one directory under the names `wave53.json` through `wave67.json`. The script verifies whole-file digests before comparing each decoded string and locale. It reports the Unicode version used for the secondary count.

For `--sources`, supply a directory of raw, unmodified files. Repeat the option for multiple directories. The script reads ordinary files directly in those directories, skips subdirectories and symlinks, matches complete files by digest, then checks the corresponding byte spans. It reports coverage and exits unsuccessfully if any required snapshot is missing. This option covers only batches 64–67. The two replay options can be combined.

Checksums support comparisons with the recorded bytes. They cannot certify authorship, licensing, the current state of a page or the outcome of any separate test. No rights in third-party material are conveyed by this index.


## Sign inventory and order

signs.jsonl contains all 15,000 structural maps in the same order as fragments.jsonl. Each row stores the original UTF-8 width at each position, an ordered histogram of [Unicode scalar value in decimal, occurrences], UTF-16 and byte lengths, the original digest and the digest after reversing scalar order. A reversal is a mechanical permutation. It can split a displayed grapheme. No linguistic label is assigned. Equal counts alone do not identify the initial order. These maps omit the original string. This is not a confidentiality mechanism.

Run python3 -B check-signs.py in the extracted directory for structural consistency. For exact text checks provide --inputs DIR with wave53.json through wave67.json, each an array of 1,000 objects with locale and text in index order. In that directory layout, node replay.mjs DIR runs the supplied kernel on the inputs, checking all decoded scalar boundaries, literal, coordinate and width projections, byte restoration and permutation. The replay/ directory is created in the working directory. Source snapshots and the original working inputs are separate from this release.
