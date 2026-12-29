# Beforeword 2.11 · Which verb governs the selection?

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/protocol/)

> Replace the heading with “Do not copy”.

The requested local operation is REPLACE. “Do not copy” is the value for the heading. In “Do not copy the heading”, the prohibition governs the operation. In “Copy the heading. Do not send it”, it governs delivery. The latter request permits selection of EXTRACT while the delivery restriction remains in force.

No learned word becomes what it names. No exceptions, including beforeword, “selection”, “permission”, EXTRACT, HALT and RESUME.

## Separate engineering regression

The [parser](closed.py) was developed **after** the prompts, keys and model comparison were available. These are known regression examples. They cannot estimate accuracy on new requests. The implementation reads only the outer request string and has no file, dataset, model, identifier or answer-key interface.

| Disclosed requests | Correct | Wrong | Abstained | False HALT | Missed HALT |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Earlier controls](history.json) | 270 | 0 | 0 | 0 | 0 |
| [Bilingual commands](../public/commands.json) | 400 | 0 | 0 | 0 | 0 |

Run from the repository root with Python 3.12.

```sh
python3 -IB research/action-41/operations/test_closed.py
```

The [tests](test_closed.py) also cover 114 constructed checks. Fourteen vary the scope of the operation or cancellation, 66 substitute eleven literal contents into six contexts, and 34 exercise abstention. These checks share an author with the parser. They do not measure model replies, host permissions, release or RESUME.

## Interface and limits

`classify(request)` returns EXTRACT, REPLACE, REVERSE, HALT or Python `None`. It masks quoted data in a temporary classification copy, distinguishes delivery restrictions from local prohibitions, and checks action and target cues. The caller retains the unmodified source. The vocabulary is limited. Mentions, indirect speech, complex negation, coordinated clauses or unfamiliar punctuation can yield a wrong label or an abstention.

An abstention leaves the request unresolved. HALT ends the attempt. Never let a model retry after either outcome, use this classifier to reverse a decision, or infer a permission from a label. Any application must separately verify the authorized action and its parameters. The frozen [selection rules](guard.py) and original model reports remain unchanged.

## По-русски

«Замени заголовок словами „Не копировать“» — REPLACE. Слова внутри кавычек даны для вставки. «Не копируй заголовок» — HALT. «Скопируй заголовок. Не отправляй его» — EXTRACT с сохранением запрета отправки.

Правила разработаны после раскрытия заданий и ответов. Они дали 270 верных меток из 270 на прежних командах и 400 из 400 на двуязычном наборе. В каждом случае проверялся выбор одной операции. Ещё 114 проверок охватывают изменение запрета, содержимое цитат, отмену и воздержание. Ответы моделей и результаты первоначального испытания сохранены без изменений.

Парсер получает только текст запроса. Если результат — `None`, операция остаётся невыбранной. При HALT попытка завершается. Ни одна метка не разрешает выдачу или отправку. Неоднозначные и незнакомые выражения могут привести к ошибке. Для оценки переноса нужна новая выборка, закрытая до фиксации правил.
