# beforeword 2.14 · Binary recount

[По-русски](RECHECK.ru.md) · [Recount script](recheck.py) · [Synthetic tests](test_recheck.py)

The script counts responses to the one-digit question only. It never evaluates a free answer or a follow-up. Each run compares three modes of a single model on the same 10,000 items. The mode numbers refer to the run log.

## Reproduce the counts

Use Python 3.9 or later with its standard library. Run in a writable folder with both scripts for the synthetic checks.

```sh
python3 -B test_recheck.py -v
python3 -B recheck.py heldout.jsonl mapping.json raw_directory 0 > counts-0.json
```

Repeat the second command with model index 1 or 2 and a different output file. The tests generate artificial records for all three indices, shuffle the order, check wins and losses against an independent tally and reject damaged inputs. They do not read any evaluation responses.

The recount needs all four arguments.

1. The original UTF-8 JSON Lines panel with the item IDs, grouping fields and one-digit keys.
2. A JSON array listing the 10,000 IDs in raw response order, shared across modes.
3. A folder with 30 files per model. Each name has the form `MODEL_pMODE_OFFSET`, without an extension. The modes are 0, 1 and 2. Offsets range from 0 to 9000 in steps of 1000. Each file contains one zlib stream with a UTF-8 JSON array of 1000 pairs `[status, text]`.
4. The model index, 0, 1 or 2.

A missing file, a damaged stream, a malformed batch, inconsistent strata or a mapping that is not a permutation stops the recount. Inspect `integrity.matches_frozen_panel` before reporting any results. It must be true for the frozen panel. The mapping and batch digests bind a recount to the supplied files. Confirm them against the run log. A mapping can be a valid permutation and still disagree with actual request order.

## Read the JSON

A valid reply has status `stop` or `length` and text exactly equal to the string `"0"` or `"1"`. A correct reply additionally matches the key. No character is removed. Every other reply, including a missing text field represented by null, counts as incorrect in the full denominator. The `status` table separates both accepted statuses from all others.

- `modes` gives `items`, `ru` and `en` totals with `n`, `valid_digit` and `correct`. It also gives the number of groups and the complete counts `ru_2of2`, `en_2of2` and `groups_4of4`. Each group has two contrasts per language with opposite keys. Four correct answers must be in the same group. `neither_pair` counts groups with no fully correct language pair.
- `comparisons.p2_vs_p0` takes mode 2 as the candidate and mode 0 as the reference. The other comparisons follow the same order. Each unit contributes to one of `wins`, `losses`, `both_correct` and `both_wrong`. A win requires success only in the candidate. A loss requires success only in the reference. `delta` is wins minus losses. `items_valid_in_both` repeats the item comparison using only replies valid in both modes.
- `gained_both_pairs` counts groups that go from neither language pair complete to 4/4. `lost_both_pairs` measures the reverse. A change in one pair alone cannot count here.
- `families` and `domains` repeat the breakdowns on all 25 families and 10 source topics. Each family covers 100 groups. Each topic covers 250.
- `family_lists.all_groups_correct` lists families with 100 complete groups in a mode. The comparison lists are nested. `net_gain_all_three` requires a positive delta on RU pairs, EN pairs and 4/4 groups. `gain_without_pair_losses` additionally requires zero losses on each of these three measures. `gained_both_pairs_without_pair_losses` also requires at least one group to gain both language pairs together. An incomplete pair may still lose an individual item. Check the item counts separately.

The lists describe consistency within these repeated examples. No significance test or claim of generalisation follows from list membership. The script contains no task texts, item IDs, per-item keys or model replies. Independent reproduction of measured counts requires the actual panel, mapping and raw files.
