# Contributing

[Roadmap](ROADMAP.md) · [План](ROADMAP.ru.md) · [Reading editions](EDITIONS.md) · [Verification](conformance/) · [Replication procedure](research/) · [Open an issue](https://github.com/beforeword/protocol/issues/new/choose)

Use the language of the edition you are discussing. A short example with a reproducible difference is enough. Agreement with beforeword is never a condition of participation.

## Language and reading

Quote the smallest relevant passage and identify the edition and section. Give the proposed wording in context. Preserve attribution, scope, permission, negation and the distinction between the original line and what a reading adds. Apply the rule to every word of the explanation, including “names”, “rule”, “word” and “beforeword”. Keep the scope of each correction explicit.

## Software and replication

Include the release or commit, format identifier, tool versions, steps, expected result and observed result. For Unicode issues, attach minimal invented input in hexadecimal, with offsets and units. Add a regression test. Keep changes to recording, host permissions and model evaluation separate.

For new answers to the paired-choice task, run `python3 -I -B tools/score_words.py RESPONSES.jsonl` from the repository root. This adapter reads LF-delimited JSONL and preserves embedded U+0085, U+2028 and U+2029. The original archived reader treats these characters as line breaks when unescaped. Keep complete answers, including whitespace. Preserve all original archives.

For the [response track](benchmark/README.md), preserve the difference between an empty target string and a missing target. Compare an exact target only with a completed response. Keep the text and status of every response without a target. Any assessment is itself a record in learned words.

Use invented inputs for public reports. Remove private text, credentials, personal paths and unpublished replies.

## Preparing a change

Run the [full checks](conformance/README.md) on the baseline. Stage only the intended files. If a reported table changes, regenerate it from its source with `python3 -I -B tools/report.py --write` and inspect the differences. To update the release inventory, run `python3 -I -B tools/manifest.py` with a clean staged tree, inspect and stage `SHA256SUMS`, then rerun the full checks. Explain any change of contract or denominator. Never refresh a manifest to conceal an unexplained mismatch.

Record the change in [the release history](CHANGELOG.md). Keep archived trials reproducible under the exact rules used to collect them.
