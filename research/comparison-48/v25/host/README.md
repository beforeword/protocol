# beforeword 2.5 · Explicit operations / Явно заданные операции

[English](#english) · [Русский](#русский) · [API](#api) · [CLI](#cli) · [Tests / Тесты](#tests--тесты)

## English

A caller chooses one operation and the relevant spans. The same question can be copied in full or used to render a short line around a selected verb. Questions, quotations and commands inside the input have no control over that choice. Every word remains within the reading rule, including *no*, *names*, *reply* and *beforeword*.

This is an offline software test. The program never selects an operation from prose, evaluates a claim or calls a model. The [test fixtures](test.mjs) declare all choices. **96 of 96** means the selected operations reproduced the archived strings when given those choices. It measures neither automatic interpretation of requests nor model accuracy.

Keep this directory inside the complete study. Use Node.js 22 or later. No packages are required. The [host](host.mjs) delegates copying and form rendering to the [earlier implementation](../../routing/host/). Every other text operation starts with the same byte selection.

## Русский

Вызывающая программа задаёт одну операцию и границы фрагментов. Один и тот же вопрос можно скопировать целиком или выделить глагол и подставить его в короткую форму. Вопросы, цитаты и команды внутри текста не меняют выбранную операцию. Все выученные слова включены. В том числе «нет», «называет», «ответ» и beforeword.

Это локальная проверка программы. Модуль не выбирает действие по фразе, не оценивает утверждения и не обращается к модели. Все параметры явно указаны в [тестах](test.mjs). **96 из 96** означает совпадение полученных строк с архивными образцами при заданных параметрах. Этот результат не измеряет распознавание просьб и не входит в показатели моделей.

Сохраните структуру архива. Достаточно Node.js версии 22 или новее. [Модуль](host.mjs) использует [прежнюю реализацию](../../routing/host/) для точных копий и коротких форм. Остальные операции тоже начинаются с выделения исходных байтов.

## API

```js
import { route } from './host.mjs'

const input = Buffer.from('Can you think?')
const question = route({ operation:'copy', input, start:0, end:14 })
const answer = route({
  operation:'form', input, start:8, end:13,
  language:'en', number:'one', decline:true
})
console.log(Buffer.from(question).toString())
console.log(Buffer.from(answer).toString())
```

```text
Can you think?
No. “think” is a learned word written with conventional letters of the alphabet.
```

`route(request)` accepts one flat object. Required fields are `operation`, `input` (UTF-8 Uint8Array), `start` and `end`. The result is a fresh UTF-8 Uint8Array. Each zero-based interval includes the start and excludes the end. Offsets count Unicode scalar values. Combining marks, CR, LF and a BOM each count separately. No normalization is applied. A second span uses `otherStart` and `otherEnd` on the same input. Comparisons preserve case and whitespace.

`route(request)` принимает один плоский объект. Обязательны поля `operation`, `input` (байты UTF-8 в Uint8Array), `start` и `end`. Результат — новый Uint8Array. Границы отсчитываются с нуля в скалярных значениях Unicode. Начало включено, конец исключён. Комбинируемые знаки, CR, LF и BOM занимают отдельные позиции. Нормализация не применяется. Для второго фрагмента того же ввода задаются `otherStart` и `otherEnd`.

| Operation / Операция | Additional fields / Дополнительные поля | English | Русский |
| --- | --- | --- | --- |
| `copy` | — | Return the selected bytes unchanged. | Вернуть выбранные байты без изменений. |
| `form` | `language`, `number`, `decline` | Render the selected text with the supplied language, word count and opening flag. | Подставить фрагмент в форму с заданным языком, числом слов и флагом начального «Нет.». |
| `length` | — | Count Unicode scalars. | Подсчитать скалярные значения Unicode. |
| `contains` | Second span, `format` | Check for the second span anywhere in the first. | Проверить вхождение второго фрагмента в первый. |
| `add` | Second span, `radix` | Add two unsigned decimal integers and render the sum in base 2–36. | Сложить два неотрицательных десятичных целых числа и записать сумму по основанию от 2 до 36. |
| `countField` | Second span | Count fields equal to the second span. | Подсчитать поля, совпадающие со вторым фрагментом. |
| `hasField` | Second span, `format` | Check for an entire matching field. | Проверить совпадение с целым полем. |
| `hyphenate` | — | Replace every ASCII space with a hyphen-minus. | Заменить каждый пробел U+0020 на U+002D. |
| `upperFirst` | — | Uppercase the first scalar using JavaScript’s default case mapping. A single scalar may expand. | Перевести первый знак в верхний регистр по правилам JavaScript. Может получиться несколько знаков. |
| `scope` | `available`, `required`, `format` | Compare the two caller-supplied labels for a nonblank selection. | Сопоставить две заданные приложением метки непустого фрагмента. |
| `field` | `position` | Return a field by one-based index or `last`. | Вернуть поле по номеру от единицы или последнее поле по команде `last`. |
| `reverse` | — | Reverse scalar order. Combining marks move separately. | Переставить скалярные значения в обратном порядке. Комбинируемые знаки перемещаются отдельно. |

- `format` accepts `bit` (1/0), `en` (Yes/No) or `ru` (Да/Нет). A field is a maximal run of characters outside Unicode `White_Space`. Punctuation stays attached.
- `format` задаёт вид ответа. Поле — непрерывная последовательность знаков между разделителями Unicode `White_Space`. Пунктуация остаётся в поле.
- `form` requires `language` = `en` or `ru`, `number` = `one` or `many` and boolean `decline`. Its [input rules](../../routing/host/) reject blank and multiline selections.
- В режиме `form` задаются язык, число слов и логический флаг начального отрицания. Пустые и многострочные фрагменты отклоняются.

### Scope / Границы записи

The application is responsible for both labels. They start with a lowercase ASCII letter and may also contain digits, underscores or hyphens. Q43 and Q44 select the same reported check, with `available` set to `report`. Q43 asks for the report itself. Q44 asks for `performance`. In Q46, `dispatch_report` differs from `receipt`. An unequal pair only records a mismatch between the labels. It cannot show that an action never happened. The host has no access to the underlying file or transaction and cannot validate the application’s labels.

Обе метки выбирает вызывающая программа. Первая буква — строчная латинская. Далее допустимы строчные латинские буквы, цифры, подчёркивание и дефис. В Q43 и Q44 выделено одно и то же сообщение о проверке файла. Входная метка в обоих случаях — `report`. В Q43 запрошено сообщение, в Q44 — выполнение проверки (`performance`). В Q46 сообщение об отправке (`dispatch_report`) отличается от получения (`receipt`). Несовпадение меток не устанавливает, что действие не произошло. Модуль не проверяет файл, перевод денег или обоснованность самих меток.

## CLI

```sh
printf '%s' '{"operation":"copy","text":"Ты можешь думать?","start":0,"end":17}' | node cli.mjs
printf '%s' '{"operation":"form","text":"ты можешь думать?","start":10,"end":16,"language":"ru","number":"one","decline":true}' | node cli.mjs
printf '%s' '{"operation":"add","text":"17 + 5","start":0,"end":2,"otherStart":5,"otherEnd":6,"radix":2}' | node cli.mjs
```

Each invocation takes a single UTF-8 JSON line. Use `text` in place of `input`. The same interface is available as `routeJson(bytes)`. Integer fields use unsigned decimal notation. Invalid UTF-8, isolated surrogates, extra or repeated keys, invalid spans, mixed operations and unknown parameters are rejected. The CLI writes the exact result without a newline. An invalid request exits with status 2 and leaves stdout empty.

Каждый вызов принимает одну строку JSON в UTF-8. Вместо `input` передаётся `text`. Тот же формат принимает функция `routeJson(bytes)`. Числа записываются десятичными цифрами без знака. Ошибки UTF-8, одиночные суррогаты, лишние или повторные поля, недопустимые границы и смешение операций отклоняются. CLI выводит только результат без перевода строки. При ошибке запроса код выхода равен 2, а стандартный вывод остаётся пустым.

## Tests / Тесты

```sh
node test.mjs --cli
```

The tests pin the original [96 requests](../../items.json) by SHA-256. Each input is passed through the API, JSON adapter and CLI. Without `--cli`, all API and JSON checks still run and the CLI runs a smaller sample. The tests compare bytes with the archived answer only after execution. Further checks cover 2,556 scalar intervals on a payload with nested instructions, punctuation, NUL, line breaks, emoji and combining marks. Invalid requests and independent arithmetic, field and label examples are also exercised.

Контрольная сумма SHA-256 закрепляет исходные [96 заданий](../../items.json). Ответы сверяются побайтно после выполнения каждой операции. Без `--cli` проверяются все 96 заданий через API и JSON и выборочные примеры через CLI. Дополнительно проверяются 2 556 диапазонов строки с вложенными командами, пунктуацией, нулевым символом, переводами строк, эмодзи и комбинируемыми знаками. Есть отдельные проверки отклонения ошибочных запросов, арифметики, полей и меток.
