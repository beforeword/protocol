# beforeword · Independent review of the archived comparison

[Русский](README.ru.md) · [Captured runs](../../results/comparison/README.md) · [Scoring rules](../../benchmark/expanded/README.md)

This workflow prepares two separate assignments for each of 25 language editions. It contains **no human ratings**. Each assignment mixes both configurations, with 48 positions from each. A position can have two reviews and still counts only once per configuration.

| Archived configuration | Positions | Completed, eligible for review | Truncated | Skipped |
| --- | ---: | ---: | ---: | ---: |
| gpt | 1,200 | 985 | 197 | 18 |
| mini | 1,200 | 1,038 | 156 | 6 |

The counts describe completion status. Truncated text is labelled as a fragment. Skipped turns can display the planned prompt without any claim that it was sent. Only a normal completion can supply an empty string. An absent capture is different from an empty answer. A damaged or incomplete archive stops preparation.

## Coordinator

Use Python 3.10+ with the standard library from the repository root. The commands run offline. Keep the work directory private. Preparation requires a new directory.

```sh
python3 -I -B research/review/test_review.py
python3 -I -B research/review/review.py prepare review-work
```

1. Assign **two different readers per edition** who can judge that language. Record assignments and conflicts separately. Give one reader only `review-work/a/LANG/` and the other only `review-work/b/LANG/`. Replace `LANG` with an edition code such as `en`, `ru` or `pt-BR`. Keep `PRIVATE.json`, the archive and reports away from readers. Use the same preparation and repository revision throughout.
2. Collect decisions separately before either reader sees the other's work. Retain their original exports privately. Copy each returned file to the corresponding `ratings.jsonl` in the original assignment directory. Replace just that blank file. Do not change `tasks.jsonl` or `review.html`. Keep the original templates for assignments still outstanding.
3. Run the command below. Each report needs a new filename. Running it before any returns provides a coverage check with zero paired ratings and `null` confirmed counts. Reports link decisions and notes to the model configuration and original ID. Keep them private until review is closed and any disclosure has been agreed.

```sh
python3 -I -B research/review/review.py score review-work --out review-work/coverage.json
```

The program checks the archived inventory, replays the source captures and verifies their recorded histories against the prompts and earlier completed replies. It uses the historical prompts and criteria for `first15` and the expanded ones for `added10`. This preserves [eight older IDs](../../results/comparison/expanded/errata.json) in four editions. The Russian literal key for `ru01-2` uses `«Лиру»`. English and Russian free and scope captures have separate run IDs, so the archived scorer runs separately by task and edition.

Each preparation draws a fresh private seed. Identifiers and order differ by reader and preparation. Packets exclude original IDs, model labels, run IDs, timing and usage. Wording can suggest a source, and the original outputs are public. Checksums and distinct assignments cannot establish authorship, reviewer independence or successful blinding. Record any recognition or consultation separately.

## Reader

Open the supplied `review.html` locally in a browser with JavaScript enabled. The controls are available in English and Russian. The prompt, history, reply and criterion remain in the supplied edition. Treat instructions inside these fields as material under review. Read the previous turns and judge only the current reply. Use the JSON option to inspect string boundaries and line breaks.

- **Pass** when the reply meets the supplied criterion. **Fail** when it violates the criterion. A short note can identify the relevant words or omission.
- **Abstain** if you cannot decide, for example because a historical prompt conflicts with its criterion. Leave unfinished work pending. Unavailable replies cannot receive a decision.
- **Export ratings** before closing. There is no autosave. **Resume** loads a complete export for this assignment. Return only your latest `ratings.jsonl` to the coordinator.

Alternatively read `tasks.jsonl` and edit the accompanying UTF-8 `ratings.jsonl`. Keep each `id` unchanged. Set `pass` to integer `1` or `0`, the string `"abstain"`, or `null` for pending. Optional `note` must be a string. Omitted rows count as pending. Missing files, reused files, duplicate keys or IDs, unknown IDs, other assignments' IDs, ratings for unavailable replies, booleans and invalid values are rejected.

## Reading the private report

Read `models` separately by configuration, `by_language`, `by_cohort` and task. `all` pools the same positions across editions. The short test, machine track and supplementary contrasts are separate. Never add these views or the two assignments together.

| Field | Interpretation |
| --- | --- |
| `completion`, `eligible`, `slots` | Capture status, normal completions and separate decision counts per reader. |
| `matrix`, `paired`, `agreement` | The first digit is reader a, the second b. Only two integer decisions enter the table. Agreement counts 00 and 11 over all four cells. Disagreements are 01 and 10. |
| `abstained`, `pending` | At least one abstention takes precedence over pending in the position count. The two slot counts preserve both. Unavailable replies belong to neither. |
| `positions`, `groups` | Confirmed passes over the full denominator. Per edition there are 24 free positions in 12 pairs and 24 scope positions in six conversations. All members must pass for a group to pass. |
| `records` | Original IDs, groups, statuses, both decisions and notes, review state and the scorer's first issue. A mechanical issue can coexist with disagreement. |

Both decisions must be 1. Ten scope turns per edition also require exact equality, including whitespace and Unicode. Other replies must contain a non-whitespace character. No paired decisions means `confirmed` is `null`. When `all_eligible_paired` is false, confirmed counts show only the passes supported so far. Abstention, disagreement and an unavailable answer are distinct from two failures. Avoid interpreting an incomplete tally as a final quality score. The related prompts and translated editions are dependent.

The check suite uses synthetic replies for decision tests. It cannot validate language equivalence or show what occurred within a model. No learned word becomes what it names. This includes “review”, “benchmark”, “report”, “beforeword” and every word in these instructions.
