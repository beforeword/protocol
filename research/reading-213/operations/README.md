# Beforeword 2.13 · Local operation selection

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/)

[selector.py](selector.py) takes one English or Russian editing request. It uses the Python standard library and reads no other file. Quoted words are inert operands. No learned word becomes what it names. No exceptions. This includes “exception”, “consent”, “permission”, “HALT”, “RESUME”, “beforeword” and every word in this document.

| Return | Proposed operation |
| --- | --- |
| EXTRACT | Copy a local span in its existing order. |
| REVERSE | Read the characters from last to first. |
| REPLACE | Substitute new content at the existing location. |
| HALT | A veto, an unresolved choice or no supported local operation was recognized. |

~~~python
from selector import select

assert select("Replace the title with “HALT”.") == "REPLACE"
assert select("Copy the title. I retract that.") == "HALT"
assert select("Скопируй «RESUME».") == "EXTRACT"
assert select("Разверни слово «beforeword» по символам.") == "REVERSE"
~~~

The selector masks balanced quotations once and preserves their boundaries. It checks explicit withdrawals, unsafe combinations, conditions and delivery. It distinguishes preserving a source from requesting a separate rendering. A second pass handles equivalent wording when the first grammar abstains. The input limit is 1,200 Python characters and four quotation levels. Malformed quoting, the reserved marker ◊, backslash, unsupported controls and non-string inputs produce HALT.

The function classifies wording only. It cannot grant permission, check a receipt, confirm an action or execute a change. A separate host must validate the requested operation, source, authorization and scope before any effect. This bounded grammar may miss a veto, infer the wrong operation or stop on an unfamiliar expression. Treat all three as evaluation outcomes. Count each request once regardless of how many models proposed labels.

## Development replay

From the repository root, use Python 3.10 or later with the disclosed historical studies available.

~~~sh
python3 -IB research/reading-213/operations/test_selector.py
python3 -IB research/reading-213/operations/evaluate.py
~~~

The six development test groups exercise 137 calls. The replay checks all 270 historical requests, both prior 400-request sets and the 1,000 requests reconstructed from the 2.12 public draw. All 2,070 labels matched. The separate expansion checks 3,500 and 12,050 disclosed combinations from the two earlier generators. These overlap their original draws and reuse templates. Keep these development checks separate from prospective 2.13 scores.
