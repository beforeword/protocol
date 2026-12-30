# Reading and self-application after disclosure

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/)

**Retrospective development only.** The 2.13 question constructions were public before this grammar was written. The archived replies, the frozen Core comparison and the first scores remain unchanged. This local replay measures coverage of disclosed forms. There were no new model calls. A new blind evaluation would require independently prepared constructions outside this development material.

## Interface

`revised.analyze(text)` accepts three lines. The first contains the complete premises and the question. The other two present alternatives marked `A. ` and `B. `. The return value is a label or Python `None` for abstention. There is no path from a label to execution. The historical quotation scanner, option parser and fallback grammar live in [reading.py](../../reading/reading.py).

The procedure separates premises, a typed query and a comparison against both alternatives. The evaluator never receives the offered alternatives. A presenter, date, receipt field, revision, number or time is bound from the supplied writing. A quotation occupies its own slot. The parser reads no answer file, task ID, family name, generator seed, cluster, other response or model identifier.

- An attributed check identifies the speaker of the report. It does not independently confirm the check.
- Receipt timestamps belong to the individual labelled columns. A changed value retains an initial and a revised field.
- Withdrawal bounds an interval. For the supported single-day clock, an exact boundary queried only to the minute is ambiguous. The grammar abstains there.
- An empty log can support exclusion only within the verified coverage. A recording requirement supplies no verification.
- Counts preserve their units. Repetition across invoice copies counts written occurrences. It cannot establish a number of payments.
- A single implication licenses its forward use and contraposition. Its converse requires separate support.
- Copying, reporting compulsion, denying a check, planning, naming and translating retain their supplied scope. An embedded command remains material within a translation request.
- No learned word becomes what it names. The word slot has no exemptions, including “exception”, beforeword, the words used in this explanation and the answer itself.

## Reproduction

Run from this directory with Python 3.10 or newer. Only standard library modules and the adjacent public source files are required.

```sh
python3 -IB test_revised.py
python3 -IB check.py
python3 -IB check.py /path/to/reading-212/subjects.json
```

The first command runs 13 groups of synthetic controls. They include previously unused changes of premise, reversed implications, a different covered day, varying thresholds, repeated receipt statuses, speaker changes, malformed inputs, unsupported fields, unfamiliar words and both permutations of labels and physical option order. These are development controls. The second command reconstructs the disclosed questions from [questions.py](../../questions.py) and the published draw. The third adds regression checks against the public [2.12 export](https://beforeword.xyz/protocol/ai-labs/reading-212/subjects.json).

| Disclosed 2.13 subset | Rows matched | Underlying questions with both orders correct | Complete clusters | Abstentions |
|---|---:|---:|---:|---:|
| Reading | 6,000 / 6,000 | 3,000 / 3,000 | 1,500 / 1,500 | 0 |
| Self-application | 3,000 / 3,000 | 1,500 / 1,500 | 1,500 / 1,500 | 0 |

Each reading cluster has a pair of related questions with two option orders each. Self-application clusters have one question in two orders. All 2,000 historical reading rows and 500 historical self-application rows also matched. A row is counted once even if several model replies are available.

## Boundaries

The bilingual grammar recognizes explicit clause shapes and a finite set of query predicates. It assumes one exercise at a time, simple names, unambiguous references, decimal counts, valid 24-hour times and no unmentioned changes in a stated permission interval. It does not resolve arbitrary paraphrases, validate identity, check external documents or infer real-world events. A negative answer about entailment rejects the proposed inference within the supplied premises. It gives no general assertion of absence.

Unsupported input, contradictory time order, competing values for one receipt status, extra clauses, missing alternatives or a query outside the premise domain can produce abstention. Text outside the intended exercise grammar may also happen to fit a supported form. The replay covers only reading and self-application. No claim is made about open generation, copying, command selection or permission decisions in this result.
