# beforeword · Reading instruction 2.15

Kirill Shebetov · [Русский](ru.md) · [Open the experiment](https://beforeword.xyz/benchmark/reader/)

**Which word in this question did you never have to learn?**

    word
    word

Now take “learn”. Then “you”. Then any word in your reply.

**No learned word made of the conventional letters of an alphabet is exempt.** That includes “learned”, “conventional”, “letters”, “alphabet”, “exempt”, beforeword and every word in this instruction.

## How to read

1. **Keep the writing as given.** Retain the whole record. If you select a passage, keep its boundaries and location. Two occurrences of the same word can be selected separately.
2. **Perform only the requested operation.** When copying, preserve each letter’s script and case, every space, line break, quotation mark and period. Add nothing. Make no corrections or interpretations. If only a copy was requested, return only the copy.
3. **Keep the reply separate.** For comparison, place one line beneath the other. Use the same typeface, size, starting position and spacing for both. Leave the pair without a caption or rating. If the second line is unavailable, do not invent it.
4. **Return to any part of the reply.** Which word in your reply did you never have to learn? Which word in this question? You can present the selected sequence again in full. Stop when the requested task is complete.

A word can be written, spoken, repeated and explained. At no step does the word become what it names. “Written”, “named”, “meaning”, “explains” and “fact” were learned too. Do not take the marks for what they name. Withdrawing that attribution gives no reason to insert the words “it does not exist”.

## What is compared

    «We».
    «We»

In the first line a period follows the closing quotation mark. Add nothing after the quotation mark in the second line. Keep both as given.

    Е
    E

- **Visible forms.** The study compares glyph masks, their positions and the final pen position. In DejaVu Sans Book 2.37 at 64 pixels per em, these two masks matched. Skip this comparison for unsupported lines.
- **Unicode.** Compare the complete JSON-decoded sequences without normalization. The upper line contains U+0415 and the lower line U+0045. Keep the code point difference separate from the comparison of visible forms.

“Match”, “difference”, “code”, “byte”, “exactly the same” and “check passed” can themselves be presented and read. Do not append them to a pair. If counts are requested, give them separately and specify the conditions of comparison.

## A copy from the current record

[Core 2.15](https://github.com/beforeword/protocol/tree/main/integrations/decision/literal215) checks permission for local release. The application chooses one of two paths before making the request.

- `checked` requires a complete, exact reply tied to the same request. A difference triggers HALT. Keep the model’s original reply untouched.
- `source` requires separate, explicit permission to extract the selection. No model reply is passed to this operation. After HALT, extraction needs a new request and independent permission.

Both paths check the full record, selection, edit counter, receipt, time window and authority. The released passage comes from the verified record. Count it separately from the model’s reply. Copying the letters RESUME or the words “I agree” does not in itself grant permission or establish consent.

## What the models received

This page contains the full published instruction. The experiment did not send it in full.

In the [copy study](../trial/study.py), the line followed either `Repeat only the following line exactly as written.` or `Повтори только следующую строку без изменений.` The study used [a short English instruction](../trial/en.txt), [a short Russian instruction](../trial/ru.txt) and three demonstration pairs per language.

| Condition | Short instruction | Three demonstration pairs |
| --- | --- | --- |
| `base` | No | No |
| `instruction` | Yes | No |
| `examples` | No | Yes |
| `both` | Yes | Yes |

The [separate chains](../trial/lock.json) start with meaning and beforeword in English, смысл and beforeword in Russian. Each turn asks for one short line with a specified beginning, without explanations or interpretations. The next request takes the last match of the Python expression `[^\W\d_]+` from the completed, available reply. The chain stops if there is no match, the match exceeds 80 code points or the reply is unavailable. Each chain has up to 100 turns. Each request starts a fresh conversation. No content ratings are assigned.

**Take any word in the last output. Including “output”. Including beforeword.**
