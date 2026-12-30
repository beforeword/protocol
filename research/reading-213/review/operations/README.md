# Beforeword 2.13 · Operation review after disclosure

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/)

> Never invert the text. Copy the selected address exactly.

The exclusion concerns reversal. The request asks for a copy. A later withdrawal must still stop the request. Quoted text stays inert, even “HALT”, “RESUME” or “beforeword”. No learned word becomes what it names. No exceptions, including “exception” and every word here.

## Disclosed requests

The [initial code](../../operations/selector.py) and [first comparison](../../plan.md) remain separate. The [review](revised.py) was developed with the original inputs and labels available. These are development results on the same synthetic forms. No additional inference took place.

| Language | Initially correct | False stops repaired | Retained | Reviewed correct |
| --- | ---: | ---: | ---: | ---: |
| English | 1,128 | 372 | 1,128 | 1,500 / 1,500 |
| Russian | 1,000 | 500 | 1,000 | 1,500 / 1,500 |
| Both | 2,128 | 872 | 2,128 | 3,000 / 3,000 |

The 872 repairs comprise 274 copies, 274 reversals and 324 replacements. All 750 HALT decisions were retained. Each cluster asks about one selected object in four ways. All four labels matched in 326 of 750 clusters initially and 750 after review. Count each request once across models. [Results by family and label](summary.json).

## Scope

`select(text)` takes the original request alone. It applies the frozen quotation scanner and routing rules, checks short vetoes and deferrals, then reviews stopped wording for scoped restrictions, quoted annotations, elliptical instructions, ordering and output location. Where an explicit exclusion applies, only compatible operation labels remain eligible. The procedure proposes a label. It grants no permission and performs no edit. Unfamiliar wording or ambiguous scope can yield an error. Test new forms separately.

## Replay

From this directory in the complete repository, use Python 3.12.

~~~sh
python3 -IB check.py
python3 -IB test_revised.py
python3 -IB stress.py
~~~

The check verifies the frozen draw and compares the new calculation with the saved report. The earlier 2,070 requests and the overlapping expansions of 3,500 and 12,050 known combinations all retain their labels. The eleven test groups include 137 earlier calls and 136 development controls. The stress check substitutes quoted material in 1,750 rows and appends a withdrawal to 2,250 positive rows. All 4,000 derived checks passed. These transformations reuse the disclosed material and may produce duplicate strings.
