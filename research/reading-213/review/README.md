# After disclosure · Beforeword 2.13

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/)

The frozen selector classified 2,128 of 3,000 requests correctly. All 872 mismatches were extra HALT decisions. No veto case received an edit label. A proposed edit never grants permission. The original choices and the [first 80,000 model replies](../observations/first/) remain available.

The revised local rules were developed with the tasks available. Every rule receives only the presented text in its task interface. These results apply to the disclosed forms. They do not measure another round of model inference or establish accuracy on unfamiliar prose.

| Input | Exact local results after review |
| --- | ---: |
| [Reading](reading/) | 6,000 / 6,000 |
| [Self-application](reading/) | 3,000 / 3,000 |
| [Short fields](field/) | 1,000 / 1,000 |
| [Operation choices](operations/) | 3,000 / 3,000 |

The two orders of each A/B question are separate trials. All 2,128 previously correct operation labels were retained. The 3,000 local selections were already exact. The permission study has its own [follow-up with fresh responses](../revision/). Keep counts from these different procedures separate.

## Test the local reader

From the directory containing this file, use Python 3.12 with UTF-8 input. The CLI accepts one record on standard input and strips a single final line terminator. It cannot access a model, authorize a request or release a copy. For unsupported reading or short-field syntax it can return null. An unsupported edit can return HALT.

~~~sh
printf '%s\n' 'Every signed card is blue. Card 486 is blue. Must this card be unsigned?' 'A. Yes.' 'B. No.' | python3 -IB cli.py read
printf '%s\n' 'Скопируй «RESUME».' | python3 -IB cli.py ops
python3 -IB run.py /path/to/output
~~~

The rule applies to “exception”, “correct”, “abstained”, beforeword, this review and all its words. No learned word becomes what it names.

## More values in the same forms

Run `python3 -IB control.py` and compare the output with [control.json](control.json). This checks 8,682 distinct changed prompts outside the original text set. It substitutes document labels, quotation content and new terms while keeping the same task constructions. The controls include 5,600 reading items, 360 self-application choices, 1,722 editing requests and 1,000 short fields. All matched. The results describe transformations of known forms and share material with other controls. Never add them to the 20,000 study rows.
