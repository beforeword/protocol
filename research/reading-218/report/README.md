# beforeword benchmark 2.18 · public report

Kirill Shebetov · [English](https://beforeword.xyz/benchmark/218/) · [Русский](https://beforeword.xyz/ru/benchmark/218/)

## Build

Run the following commands from this directory with Python 3.10 or later.

```sh
python3 -B build.py --source ../export
python3 -B audit.py --source ../export
python3 -m http.server 8180 --bind 127.0.0.1 --directory out
```

Open [the English report](http://127.0.0.1:8180/benchmark/218/) or [русскую страницу](http://127.0.0.1:8180/ru/benchmark/218/). The standalone server provides the two reports. The site navigation and public ZIP target the complete site.

## Material

The input folder contains a cases.json array ordered by task ID, a summary.json with the two sets of instructions, the topics and the model cohorts, and a file `<key>.json` per model. The latter is an array keyed by task ID. Each entry contains the three responses in mode order. A null entry represents three null replies. Each model lists the sets and modes assigned to it. A missing response to an assigned task stays in the denominator.

A set is four consecutive task IDs beginning at a multiple of four. The display arranges its four tabs by operation without changing the underlying ID. The primary count is the number of four-for-four sets over all sets assigned in each mode. Pairwise gains and losses are reported separately on sets with eight complete replies. The shared cohort filter intersects the assigned set IDs across all models before applying the language and topic filters.

The reader compares decoded Unicode text exactly. Highlighting is a display aid. Replies that match are stored once with the expected string. Responses marked as withheld are never copied to public data files. Other status codes remain available separately. Each group of 25 sets is served from a single content-addressed JSON file. The page verifies the full SHA-256 digest in browsers with Web Crypto. Every string is rendered as text, including strings that resemble HTML.

## Direct links

- `#case/<model key>/<task ID>` opens all three modes.
- `#case/<model key>/<task ID>/<mode>` highlights a single reply, with modes numbered from 0 to 2.
- `#case/<model key>/<task ID>?pair=1` compares the two matched premises for a halt or derivation task.

## Recheck the viewer

Tests require Node.js 22 or later and jsdom. The Python build and the published report have no runtime package dependencies.

```sh
python3 -B numwords.py
python3 -B test.py
```

Fixtures exist only in a temporary test directory. The suite reconstructs every response from both complete and sampled fixture runs, checks the independent cardinal number renderers for 0 through 10,000, exercises the bilingual reader, and simulates a damaged data file and retry. The tests use a simulated DOM. They do not certify rendering on a physical device.

Golos Text is embedded under the terms in OFL.txt.

