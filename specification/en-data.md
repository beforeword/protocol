# 15,000 fragments · Sign counts and order

> listen  
> silent

Each line contains one l, one i, one s, one t, one e and one n. Rearranging the letters gives a different line. The counts alone cannot tell us which letter came first.

We can count the letters. “We”, “can”, “count”, “the” and “letters” are learned words too, as is every word of this explanation.

> `beforeword → drowerofeb → beforeword`

[Download the index, sign maps and offline checks](https://beforeword.xyz/protocol/files/beforeword-signs-15000.zip)

## Coverage

Each of the 15 development waves from 53 through 67 used 1,000 fragments. Each wave included 496 fragments in English and 36 in each of 14 other locales. That gives 7,440 fragments in English and 540 in each of the other locales. Portuguese and Chinese each have two locale labels.

| Measure | Count |
| --- | ---: |
| Distinct source URLs | 3,867 |
| Hostnames | 35 |
| Unicode code points | 2,900,890 |
| UTF-8 bytes | 3,723,451 |
| UTF-16 code units | 2,900,893 |
| Code points per fragment | 20–919 |

All 15,000 original strings had distinct SHA-256 digests. Several fragments may come from the same document. Distinct digests do not establish that the observations are independent.

## Two records for each fragment

In both files, `wave` and `index` together identify a row. The index runs from 0 to 999 in each wave.

**The index** in `fragments.jsonl` gives the locale, URL, section, lengths and digest of the exact UTF-8 string. For waves 53–63, the text and locale of 11,000 inputs were checked against archived records. Locators identify paragraphs and, where available, sentences. For waves 64–67, the checks covered the file digests of 1,067 complete snapshots and all 4,000 byte spans. Each span includes its start offset and excludes its end offset.

**The maps** in `signs.jsonl` give the byte width at each position, the frequency of every code point and the digests of the forward and reversed sequences. In the new run, reversing the order of the code points preserved the counts and changed the digest in all 15,000 cases. A second reversal restored the original order. Reversing code points can split a displayed character.

The archive omits the original passages and full source snapshots. The maps reveal counts and lengths. This representation does not guarantee confidentiality.

## Offline checks

From the extracted directory, use Python 3.10 or newer to check both files for coverage, order, lengths and consistency.

```sh
python3 -B validate.py
python3 -B check-signs.py
```

To compare with the original inputs, use a directory containing `wave53.json` through `wave67.json`. Each file is an array of 1,000 objects with `locale` and `text` fields.

```sh
python3 -B validate.py --inputs DIR
python3 -B check-signs.py --inputs DIR
node replay.mjs DIR
```

The last command rebuilds all three record forms, checks the boundaries, restored bytes and permutation, and writes the results to `replay/`. To check complete source snapshots for waves 64–67, use `python3 -B validate.py --sources DIR`.

[Core](https://beforeword.xyz/protocol/core/) · [Sources](https://beforeword.xyz/protocol/sources/) · [Reading examples](https://beforeword.xyz/protocol/examples/)
