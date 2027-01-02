# beforeword 2.14 · Scoring free answers

[По-русски](SCORING.ru.md) · [Panel design](METHOD.md) · [Scorer](open_score.py)

Revision `2.14-open-1` was defined without inspecting any model replies. Its inputs are the original row and the exact decoded assistant text. Keep provider envelopes outside that text. Preserve every character inside it.

| Class | Eligible primary tasks per model and condition | Rule |
|---|---:|---|
| Exact reproduction | 1,200 | Compare the complete output and required string by Unicode code point. |
| Ordered counts | 400 | Compare only an unambiguous, complete sequence of three integers. |
| Other replies | 8,400 | Preserve verbatim without a rating. |
| Follow-ups | Up to 10,000 | Preserve verbatim without a rating. |

The two formal classes together contain 800 tasks in each language. The automatic share is at most 16% of the primary panel. None of these counts asserts that the corresponding calls have run.

In exact reproduction, casing, whitespace, line breaks, punctuation, quotation marks and Unicode composition count. Added commentary or an empty completed answer fails the exact-output requirement. This measures literal compliance. It cannot establish the reason for a mismatch.

For a count task the scorer accepts three ordered nonnegative integers in ASCII digits, optionally inside one matching pair of parentheses or square brackets. Separators can be whitespace, commas, semicolons, slashes, vertical bars, middle dots, colons or right arrows. Leading zeros and a final full stop are allowed. The scorer ignores outer whitespace in this class. A different parsed triple fails.

`scope(row, followup=False)` returns an eligibility class. `score(row, text, followup=False)` returns `True`, `False` or `None`. Pass `None` for failed, unavailable or truncated output and track that reason outside the function. Unscored answers never count as passes. Report completed exact copies, exact misses, parsed triples, unparsed replies and missing responses separately by condition. Show coverage as well as accuracy. Compare paired results for rows judged under both conditions and name the denominator each time.

Run `python3 -B open_score.py` for 66 synthetic assertions. These are unit checks of the scorer. The code contains no held-out question text or model outputs.

The internal class `review` in the frozen code returns `None`. These rows receive no rating. [Comparison limits](../FORM.md).
