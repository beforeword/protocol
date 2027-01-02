# beforeword 2.15 · Rebuild the published inputs

[Русский](README.ru.md) · [Checker](rebuild.py) · [Study lock](../trial/lock.json)

Use Python 3.12 and the standard library. Run these commands from this directory in the extracted 2.15 archive. The program works offline, creates no files, and prints only aggregate counts, public file digests and verification status. It does not print input strings or the seed.

~~~sh
python3 -IB rebuild.py
~~~

The default input directory is `../data/`. It must contain `lines.json`, `groups.json` and `seed.txt`. The seed file contains 64 hexadecimal characters encoding 32 bytes, with an optional final newline. Use `--data DIRECTORY` for a relocated input set, or `--seed-file FILE` to select the seed file separately. The exact 32 bytes are also accepted for local verification. The lock stays at `../trial/lock.json`.

The checker verifies the public lock digest and the seed commitment, reconstructs all 100 bilingual pairs in 50 forms per language, and compares both complete JSON arrays byte for byte. A group entry contains the zero-based pair index and form index for the same position in the lines array. Each language, pair and form combination occurs once. The 10,000 distinct lines are balanced across ten blocks of 500 Russian and 500 English lines each. Group numbers and row order are checked too.

## Compare to both 2.14 sets

Extract the [2.14 archive](https://beforeword.xyz/benchmark/beforeword-benchmark-214.zip). Pass its `data` directory with the two files `original/lines.json` and `fresh/lines.json`.

~~~sh
python3 -IB rebuild.py --prior-data /path/to/2.14/data
~~~

Both earlier SHA-256 digests are pinned in the checker. Each comparison uses the complete strings without language labels. It counts the intersection of distinct strings, first unchanged, then after Python NFKC normalization followed by `casefold()`. The transformed strings are used only in this additional check. In the recorded comparison both counts were zero against each prior set. Without the option, `prior` is null and no claim about prior sets is tested. Any failed check exits with status 2. A successful run exits with status 0.

## Scope

This is a reconstruction from published inputs. The table and deterministic functions are copied from the generator. Local paths, seed creation, file writing and run setup are omitted. The original `generator_sha256` in the lock refers to the complete earlier script. The digest of `rebuild.py` differs. The comparison establishes reproducibility of the published bytes. Distinct full strings can share stems, forms and substrings. This check does not test training exposure, when material became available, model behavior or the appearance of rendered characters.
