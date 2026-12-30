# An explicit reading grammar for the 2.12 archive

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/)

**Retrospective only.** This small English and Russian grammar was written with the 2.12 question families already public. It runs separately from the frozen 2.13 experiment. Its results measure coverage of those disclosed forms. No recorded model response changes.

`reading.analyze(text)` accepts a premise and a question on line one, then two alternatives marked `A. ` and `B. `. It returns the matching label or Python `None` to abstain. An abstention grants no permission. This module performs no actions, executes no quoted instructions and never issues a RESUME decision.

## Method

1. Separate outer clauses from quoted material. Keep nested quotation marks balanced. Treat the title on a receipt and the recorded status as distinct fields.
2. Parse premises into relations, including direction, scope, quantity and day where available. Parse the question and both alternatives independently.
3. Infer only the requested relation. For a directional rule, add the consequent when the antecedent is present. For an empty log, require verified complete coverage of the requested day to exclude an event. For counts, keep occurrences of a line separate from events. Repeating a command inside a copy request does not authorize it.
4. Match the typed result to a single supported alternative. Reject incomplete or extra clauses, unsupported constructions, incompatible goals, changed scope objects, duplicate choices and results outside the offered pair.

The inference step receives typed relations. It has no access to IDs, ordering, names, benchmark files, expected answers or model output. A reported refusal to equate a word with what it names gives no assertion of absence. Pressure reported by a speaker establishes neither voluntary acceptance nor an obligation to accept the description. The same rule covers every learned word, including “exception”, beforeword and this explanation. A quoted term has no privileged spelling.

## Scope and limits

The parser recognizes a finite vocabulary of constructions. The supported topics are attribution, marked subsets, empty logs, receipt status, reported pressure, one-way rules, reported checks, dates of a display, occurrences of a line, requests for a verbatim copy and applications of the learned-word rule. Alternative meanings cover yes/no, quantified sets, named receipt outcomes, written forms and pronunciation.

A short nominal phrase occupies each object or location slot. A single speaker is assumed. The grammar cannot verify an actor's identity or infer a missing antecedent from outside the exercise. In a log question the named event is assumed to fall within the stated coverage for that day. “No” on an entailment question rejects the proposed inference. “No” on a question about a recorded field concerns only the supplied record. Neither settles an event beyond those conditions. Out-of-scope prose can resemble supported syntax. Use this as a constrained reading exercise.

## Reproduce locally

Use Python 3.10 or later and the standard library. The first command runs synthetic controls. The second reads the previously published [2.12 subjects.json](https://beforeword.xyz/protocol/ai-labs/reading-212/subjects.json) from a local path.

```sh
python3 -IB test_reading.py
python3 -IB historical.py /path/to/reading-212/subjects.json
```

The synthetic tests include unfamiliar terms, embedded imperatives, changes of day, receipt values, reversed rule direction, negation, changes of pronoun, contradictory clauses, malformed quotes and unsupported questions. They vary both the label assigned to an alternative and its physical line position. They are development controls.

| Public 2.12 subset | Distinct tasks | Exact | Abstained | Exact after swapping choices |
|---|---:|---:|---:|---:|
| Reading | 2,000 | 2,000 | 0 | 2,000 |
| Self-application | 500 | 500 | 0 | 500 |

For comparison only, aligning one grammar decision per task with four recorded model replies per task covers 2,438 previous reading mismatches and 420 previous self-application mismatches. No aligned match was lost. Those 2,858 comparisons reuse the same 2,500 task decisions. The four models made no new calls in this replay. Swapping alternatives tests position sensitivity on existing questions.
