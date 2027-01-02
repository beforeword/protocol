# beforeword · Two lines in one font

Kirill Shebetov · [Русский](README.ru.md) · [Comparator](pack.py) · [Run audit](verify_runs.py)

Latin `A` (U+0041) and Cyrillic `А` (U+0410) are different Unicode strings. In this setup they produce identical masks at the same positions. Latin `k` and Cyrillic `к` produce different masks. These observations apply to this font, size and renderer.

## Public data

After installing the dependencies, run this command from the extracted archive root. It covers all 25 files including the 2.14.1 retests. The extra check compares masks against independently computed identifiers. The raw transport tools below are for internal checks.

~~~sh
python3 -B ink/published.py data --crosscheck > masks.json && cmp masks.json reports/masks.json
~~~

## Reproduce the setup

Use Python 3.12 and the [pinned packages](requirements.txt). Download the [official DejaVu 2.37 TTF archive](https://github.com/dejavu-fonts/dejavu-fonts/releases/download/version_2_37/dejavu-fonts-ttf-2.37.zip) and extract it with its LICENSE. The [font license](https://dejavu-fonts.github.io/License.html) includes the Bitstream Vera and Arev notices. DejaVu changes are public domain. Preserve the notices and license when copying the font.

```sh
python3 -m pip install -r requirements.txt
export BW_FONT=/path/to/dejavu-fonts-ttf-2.37/ttf/DejaVuSans.ttf
python3 -B -m unittest test_pack.py test_runs.py
python3 -B pack.py pairs.json
```

The regular Book file must have SHA-256 `7da195a74c55bef988d0d48f9508bd5d849425c1770dba5d7bfc6ce9ed848954`. The code also checks the native library versions. No font fallback is used.

## Two comparisons

`pack.compare(a, b)` returns 1 for the same positioned masks, 0 for different ones and None outside coverage. In the CLI, `[["A","А"],["e\u0301","é"],["k","к"],["",""],["x\ny","xy"]]` yields `[1,1,0,null,null]`. The input file must contain a UTF-8 JSON array. One output slot is kept for each pair.

- **Literal** compares complete decoded strings, including case, spacing and newlines. There is no trimming, Unicode normalization or extraction of a substring.
- **Positioned** uses a single left-to-right run, DejaVu Sans Book 2.37 at 64 px/em, HarfBuzz 15.0.0 with fixed `Latn` script and `und` language, default shaping features and FreeType 2.13.2. Glyphs are unhinted, with 8-bit grayscale masks and no embedded bitmaps. Positions accumulate in 1/64 pixels and are rounded to the nearest pixel, ties toward positive infinity. Compare the ordered mask bytes, dimensions, positions relative to the baseline and final pen position. Trailing spaces can move the pen. The comparison is made before compositing overlapping masks.
- Check both inputs against the font first. Identical covered strings skip rasterization. For distinct inputs, shape both runs and compare actual masks in memory. A different glyph number alone does not separate two identical masks.
- Missing or non-string values, empty or whitespace-only strings, line breaks, controls, format characters, unpaired surrogates, private or unassigned characters, replacement markers, unsupported direction, absent glyphs and non-space glyphs without ink are excluded. Both forms of a missing glyph stay excluded. This is a single-run test without wrapping, bidirectional layout, font substitution or a browser.

## Replay existing local files

```sh
python3 -B verify_runs.py /path/to/lines.json /path/to/evidence 0
python3 -B check_ids.py /path/to/lines.json /path/to/evidence 0
```

The source file holds 10,000 ordered language and string pairs, 5,000 RU and 5,000 EN. Its expected SHA-256 is `025c6c8a2c212ebd51b072da63dece7ac5602e1a22ed8d892c070045d009b96d`. Supply an index from 0 through 5. File names follow `{20+index}_p{arm}_{offset}` for offsets 0 through 9000 in steps of 1000. Each file is a zlib stream holding a JSON array of 1,000 finish and string pairs. The three conditions are p0 without extra system text, p1 with 2.13 excluding the A/B formatting line and p2 with the 2.14 literal instruction.

Only a valid string with finish `stop` enters the literal comparison. Missing, invalid and unfinished slots stay ungraded. An invalid block keeps its original 1,000 positions. `outside_display` separately counts completed strings outside the display conditions. An arm's `excluded` includes all unavailable positions for that comparison. `complete` requires a valid completed string at every position in every arm. The same reports are produced for RU, EN and both combined.

Pairwise changes use only indices available to both arms for the given comparison. A gain moves from different to same. A loss moves from same to different. Net equals gains minus losses. No raw strings, per-line identifiers or partial outputs are printed by either audit.

[The identifier check](check_ids.py) uses a [second implementation](line_id.py) with separate font instances. It shapes code points and hashes positioned masks together with the fixed setup and final pen position. It shares the eligibility test and native libraries. The digest excludes text and glyph numbers. The audit compares these results to direct mask comparison, including exclusions. This is a reproducibility check under one setup. A display fingerprint cannot reconstruct the original writing.
