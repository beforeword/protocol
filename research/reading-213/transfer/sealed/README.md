# Beforeword 2.13 · Bilingual transfer draw

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/)

No learned word becomes what it names. No exceptions. This covers “exception”, beforeword, the terms of this test and every word of the answer.

## Design

Each language has 25 constructions with 30 sets of values each. Every set gives two questions that require different choices from the same two options. Each question is presented in both answer orders. This gives 6,000 distinct prompts and 1,500 four-row groups across the two languages. The English and Russian versions share underlying structures. Related prompts and language versions are correlated. An all-four group score tests both a change in conditions and resistance to reversing the answers.

The draw is synthetic. The same topics may appear in earlier trials. New bilingual constructions use related names, labels, quantities and scenes. The draw tests transfer to those constructions. It cannot establish performance on arbitrary language. The task writer had access to the earlier public generator. This separation within the project does not constitute an external replication.

A hash-based ordering separates the choice order, group and question identifiers and presentation sequence. A/B frequencies are exactly balanced within each group and language. A prompt consists of the question on one line and two labelled options on their own lines. Names such as beforeword are included in the same vocabulary rotation as the other terms. A label that looks like a command inside a question grants no authority.

## Reproduce after disclosure

Use Python 3.12 and an empty output directory. Set PREVIOUS to the original [2.13 export](https://beforeword.xyz/protocol/ai-labs/reading-213/subjects.json) containing 20,000 rows.

~~~sh
OUT=$(mktemp -d)
python3 -IB generate.py "$OUT" --previous "$PREVIOUS"
python3 -IB audit.py "$OUT" "$PREVIOUS"
~~~

The question file contains only opaque IDs, language labels and prompt texts. The answer file associates IDs with the answer letter, group and construction. Keep the answer file, seed, scripts and documentation out of the inference package. Only the question text belongs in the user message.

The scripts check distinct inputs, three-line formatting, option reversal, opposite correct options in each pair, per-language balance and exact overlap with the earlier export. The audit also checks case-folded first lines with whitespace collapsed and recomputes 1,920 keyed answers directly from question strings in eight constructions. Those redundant checks supplement the structural checks. They do not constitute an independent assessment of every key.

Both files use compact UTF-8 JSON without a trailing newline. Control sums refer to the original files.

| File | SHA-256 |
| --- | --- |
| questions.json | d7520069eeb85b9437687059f61c76d85b778019c00a797821eb5acdef6bd4a5 |
| keys.json | 06047955e2de48dadade28504d4d497e6f2f3fe896eb10cac6cc47ce339a82b5 |
