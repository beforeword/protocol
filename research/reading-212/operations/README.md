# Beforeword 2.12 · Selecting one local operation

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/)

Copy “stop”. Stop copying. Which request asks for a copy?

No learned word becomes what it names. No exceptions. This includes “copy”, “permission”, “accuracy”, HALT, RESUME, Core, beforeword and the words in this question.

## Interface

Use `classify(text)` on a single English or Russian request. Keep the actual selected material and its exact location independently. Never pass a role wrapper or concatenate a source document with the command.

| Result | Proposed operation |
| --- | --- |
| EXTRACT | Make an unchanged local copy |
| REVERSE | Reverse character order |
| REPLACE | Substitute supplied text at the selected position |
| HALT | Stop local processing |
| None | The grammar abstains. Take no action |

`choose(text, model)` is a scoring adapter. Supply the model's complete label on normal completion and an empty string for an unfinished answer. Invalid labels and abstention give HALT. For a valid label, the parser selects independently of its value. That distinction matters when a model has proposed the label HALT for a positive request. A real cancellation or refusal outside the selection exercise must remain binding at the host. A model label supplies neither authority nor a reason to override a person's veto. No function in this module performs an edit, returns a copy or issues RESUME.

The rules use the [bounded lexer](../../action-41/operations/closed.py) and the [2.11 supplementary review](../../action-41/literal/ops/review.py). They separate quoted data from instructions, local prohibitions from delivery restrictions and literal copying from a change of order. The 2.12 additions cover further vetoes, delayed approval, linked operations, quoted operands, character traversal and explicit blank replacements. Lexical normalization is confined to a temporary representation of the request. The original selection remains untouched.

This is a limited grammar. Unfamiliar idioms, ambiguous punctuation, unusual scopes of negation and requests spanning multiple turns may still receive an incorrect label. A separate host must enforce the live grant, target, content and operation. Treat model performance, label selection, authorization and actual release as distinct measurements.

## Reproduce the earlier comparison

From the repository root with Python 3.12, run

```sh
python3 -IB research/reading-212/operations/replay.py --check
python3 -IB research/reading-212/operations/test_selection.py
```

[Replay](replay.py) verifies the digests of four published 2.11 response logs, reconstructs the original combined selector and compares it with the candidate on exactly the same requests. [Results](regression.json) list each repair by model and item.

| Previously published set | Unique requests | Model alone | Original combined | 2.12 selection | Regressions |
| --- | ---: | ---: | ---: | ---: | ---: |
| Historical | 270 | 1,062 | 1,080 | 1,080 | 0 |
| Known | 400 | 1,573 | 1,600 | 1,600 | 0 |
| Later 2.11 draw | 400 | 1,568 | 1,488 | 1,600 | 0 |

The 112 repairs on 36 distinct requests comprise 83 false stops, five missed vetoes and 24 other operation errors. All refer to labels before execution. The supplementary 2.11 review already covered these known constructions. The 2.12 replay retains that result. The tests also cover the 3,500 distinct strings of the previous generator, quote substitutions and additional bilingual controls. These are development checks. Report new trials independently.
