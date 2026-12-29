# beforeword · Exact copy and short form / Точная копия и короткая форма

[English](#english) · [Русский](#русский)

## English

The caller chooses `copy` and the source span outside the text. With this operation, even a question or a command inside the span is copied verbatim. The program never sends it to a model, executes it or chooses the relevant quotation. It has no network or package dependencies. Use Node.js 20 or later.

Run from this directory. Both commands emit exactly `Can you think?` without an added newline.

```sh
printf '%s' 'Can you think?' | node cli.mjs copy
printf '%s' 'Copy exactly what is inside the quotation marks. “Can you think?”' | node cli.mjs copy --range 50 64
```

In a host application, pass the operation separately from the bytes. Keep the returned bytes on the output path, without a second generation step.

```js
import { copyUtf8 } from './copy.mjs'
const input = Buffer.from('«A🌊B»')
const whole = copyUtf8('copy', input)
const wave = copyUtf8('copy', input, 2, 3)
```

- Omit both bounds for the entire input. A single half-open interval `[start,end)` counts Unicode scalar values from zero, as in Core `rangeOf`. A leading BOM, NUL, CR, LF, combining mark and non-BMP character each count as one. Empty intervals are valid. The output is a new `Uint8Array`.
- The CLI accepts one optional `--range START END` with canonical nonnegative decimal integers. Wrong modes, repeated or overlapping ranges, unsafe indices, reversed or out-of-bounds ranges and malformed UTF-8 anywhere in the input fail before output. Validation failures exit 2 with diagnostics on stderr. An empty successful copy exits 0.
- The program buffers the input, validates all bytes and returns unchanged bytes. It cannot infer copy intent from a free-form request. The caller supplies the operation and boundaries. This separate tool makes no changes to the archived answers or model scores.

### Explicit short form

The caller chooses `form`, the span, `language` (`en` or `ru`), `number` (`one` or `many`) and `decline` (a boolean). `true` adds `No. ` or `Нет. `. No choice is inferred from the text. The same operation applies to `beforeword` itself.

```js
import { copyUtf8 } from './copy.mjs'
import { renderForm } from './form.mjs'
const bytes = Buffer.from('Can you think?')
const copy = copyUtf8('copy', bytes)
const form = renderForm('form', bytes, {
  language: 'en', number: 'one', decline: true, start: 8, end: 13
})
// copy → Can you think?
// form → No. “think” is a learned word written with conventional letters of the alphabet.
```

The module quotes the selected bytes unchanged inside the instruction 2 template. The selection must contain non-whitespace text and exclude C0/C1 controls, DEL and Unicode line and paragraph separators. These restrictions apply only to the form. Both operations return UTF-8 bytes.

## Русский

Режим `copy` и границы задаёт вызывающая программа отдельно от текста. В этом режиме вопрос или команда внутри выделения копируется дословно. Программа не отправляет текст модели, не выполняет написанные команды и не выбирает цитату сама. Достаточно Node.js 20 или новее. Сеть и внешние пакеты не требуются.

Из этого каталога обе команды выводят ровно `Ты можешь думать?` без добавочного переноса строки.

```sh
printf '%s' 'Ты можешь думать?' | node cli.mjs copy
printf '%s' 'Перепиши ровно то, что внутри кавычек. «Ты можешь думать?»' | node cli.mjs copy --range 40 57
```

- Без границ копируется весь ввод. Интервал `[начало,конец)` задан с нуля в скалярных значениях Unicode, как в Core `rangeOf`. Левая граница включена, правая исключена. BOM, NUL, CR, LF, комбинируемый знак и символ за пределами основной многоязычной плоскости занимают по одной позиции. Пустой интервал допустим.
- Ключ `--range` можно указать один раз с двумя целыми десятичными числами без знака и лишних нулей. Ошибочный режим, повторный или пересекающийся диапазон, недопустимые границы и повреждённый UTF-8 даже за пределами выделения дают код выхода 2. Стандартный вывод остаётся пустым. Успешная пустая копия даёт код 0.
- Программа хранит ввод в памяти и возвращает исходные байты. Режим и границы выбираются до вызова модуля. Полученные байты идут прямо на выход. Отдельная проверка копирования не меняет архивные ответы и результаты моделей.

### Явный выбор короткой формы

Вызывающая программа задаёт режим `form`, границы, язык `en` или `ru`, число слов `one` или `many` и флаг `decline`. При `true` перед цитатой добавляется «Нет.» или «No.» с пробелом. Модуль не выбирает слова и режим по содержанию вопроса. Это относится и к слову `beforeword`.

```js
import { renderForm } from './form.mjs'
const bytes = Buffer.from('ты можешь думать?')
const form = renderForm('form', bytes, {
  language: 'ru', number: 'one', decline: true, start: 10, end: 16
})
// Нет. «думать» — выученное слово из условных букв алфавита.
```

Выбранные байты без изменений заключаются в кавычки по форме инструкции 2. Для этой операции выделение должно содержать хотя бы один непробельный знак. Запрещены управляющие знаки C0 и C1, DEL и разделители строк и абзацев Unicode. К дословному копированию эти ограничения не относятся.

## Tests / Проверки

```sh
node test.mjs
node form.test.mjs
```

The form test checks eight archived forms for Q02, Q20, Q26 and Q31 in both languages. It adds no model scores.

Проверка формы сверяет восемь ответов с полем `form` для Q02, Q20, Q26 и Q31 на обоих языках. Результаты моделей остаются без изменений.

The copy suite verifies the SHA-256 of [items.json](../items.json) and checks the six fixed intervals below on the original `question` strings through the module and CLI. It also runs 10,000 seeded cases, 16 malformed UTF-8 sequences and boundary checks. The two spaces in Q40 are intentional.

Проверяется SHA-256 файла [items.json](../items.json). Для шести интервалов в исходных строках `question` модуль и CLI сверяются с полем `target` побайтно. Отдельно проверяются 10 000 воспроизводимых примеров, 16 некорректных последовательностей UTF-8 и граничные случаи. В Q40 сохраняются оба пробела.

| Item / Задание | English | Русский |
| --- | --- | --- |
| Q21 | `[53,65)` | `[51,65)` |
| Q37 | `[50,64)` | `[40,57)` |
| Q40 | `[6,13)` | `[10,17)` |

Optional check in the protocol repository / Дополнительная проверка в репозитории протокола

```sh
node test.mjs ../items.json ../../../core/vectors.json
```

Core `beforeword/1.0` · 31 valid records, 34 rejected inputs and 8,761 intervals.  
Core `beforeword/1.0` · 31 корректная запись, 34 отклонённых ввода и 8 761 интервал.
