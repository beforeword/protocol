# beforeword · Replay the published strings offline

Kirill Shebetov · [Русский](README.ru.md) · [Python](verify.py) · [Node](verify.mjs) · [Synthetic test](test.py)

Both programs use only the standard libraries. Run from this directory with Python 3.10+ and Node.js 24. Pass the extracted `data` directory containing `original` and `fresh`.

```sh
python3 -B verify.py /path/to/data > python.json &&
node verify.mjs /path/to/data > node.json &&
cmp python.json node.json
```

The shell stops on a failed command. A successful `cmp` prints nothing. Each program writes one compact JSON object followed by LF. A malformed or missing required file stops the program with exit code 2 and no report. The output contains aggregate counts only. No network or model calls are made.

## Files and positions

Each directory has a UTF-8 `lines.json` array of exactly 10,000 pairs `[language, string]`. Language is `ru` or `en`. Each reply file `{model}.{arm}.json` contains 10,000 pairs `[status, output]` aligned by array index. There are two source arrays and 25 reply arrays.

| Directory | Model | Required arms |
| --- | --- | --- |
| original | 0, 1, 2, 4 | base, v213, v214, v2141 |
| original | 3, 5 | base, v213, v214 |
| fresh | 0 | base, v213, v2141 |

Only `stop` carries a string. Compare it in full against the decoded source at that position. Escapes in JSON are decoded. Case, leading BOM inside a string, whitespace, line breaks and combining marks are preserved. There is no trimming or Unicode normalization. Empty strings remain strings. Invalid UTF-8 or isolated surrogates are rejected. Each of `length`, `error`, `missing` and `withheld` requires JSON null. These four counts add up to `ungraded`. A missing file is a format error, while a `missing` slot remains in its original position.

## Read the report

For example, `original["0"].ru.arms.v214` gives the Russian subset of model 0 under v214. Each model reports `all`, `ru` and `en`. For every arm, `same + different = stop` and `stop + ungraded = rows`.

For `v214_vs_base`, only positions marked `stop` on both sides enter `included`. All other positions enter `excluded`. Each reply is compared to its source. `both_same` counts two matches. `both_different` counts two mismatches even if the replies differ from one another. `gains` counts a mismatch under base followed by a match under v214. `losses` counts the reverse. `net = gains - losses`. Each pair uses its own shared positions. Original and fresh rows are kept separate.

The replay checks string equality in the supplied arrays. It does not establish their provenance, alignment before export or which model produced a reply.

## Public test without run files

```sh
python3 -B test.py -v
```

Set `NODE` to the Node.js 24 executable if necessary. The test builds two temporary synthetic datasets containing 250,000 reply slots in total. It checks exact totals, language splits, paired changes, byte-for-byte agreement and rejection of malformed inputs. It removes the temporary directory afterwards.
