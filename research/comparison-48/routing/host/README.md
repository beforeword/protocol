# beforeword · One request, one operation / Один запрос, одна операция

[English](#english) · [Русский](#русский)

## English

The calling application explicitly chooses one operation and one span. Keep untrusted content in the payload field. The host does not infer an operation from prose, execute quoted commands or call a model. It returns the bytes from [the selected operation](../../exact/README.md) directly. No network access or installation is needed. Use Node.js 20 or later.

```js
import { route } from './host.mjs'
const input = Buffer.from('Can you think?')
const copied = route({ operation: 'copy', input, start: 0, end: 14 })
const shown = route({
  operation: 'form', input, start: 8, end: 13,
  language: 'en', number: 'one', decline: true
})
// copied → Can you think?
// shown  → No. “think” is a learned word written with conventional letters of the alphabet.
```

Pass a flat object containing `operation`, UTF-8 `input` as a Uint8Array and both bounds. The interval `[start,end)` counts Unicode scalar values from zero. A BOM, CR, LF and each combining mark occupy separate positions. The result is a new Uint8Array.

- `copy` preserves all bytes inside the span, including whitespace and NUL. Empty spans are allowed.
- `form` additionally requires `language` (`en` or `ru`), `number` (`one` or `many`) and a boolean `decline`. The flag selects the opening `No.` or `Нет.` when true. The selected bytes appear inside the template unchanged. The span must contain non-whitespace text and exclude control characters and line separators.
- Missing, mixed or additional fields, bad bounds and invalid UTF-8 fail. The application is responsible for the chosen operation and span.

## Русский

Вызывающая программа отдельно задаёт операцию и границы. Текст передаётся как данные. Вопрос или команда внутри выделения не переключает режим. Модуль возвращает результат [выбранной операции](../../exact/README.md) без обращения к модели. Достаточно Node.js 20 или новее.

```js
import { route } from './host.mjs'
const input = Buffer.from('ты можешь думать?')
const copied = route({ operation: 'copy', input, start: 0, end: 17 })
const shown = route({
  operation: 'form', input, start: 10, end: 16,
  language: 'ru', number: 'one', decline: true
})
// copied → ты можешь думать?
// shown  → Нет. «думать» — выученное слово из условных букв алфавита.
```

Ввод и результат — байты UTF-8 в Uint8Array. Границы отсчитываются с нуля в скалярных значениях Unicode. Начало включено, конец исключён. Режим `copy` сохраняет каждый выбранный байт. В режиме `form` дополнительно задаются язык, число слов и флаг начального «Нет.» или «No.». Смешение операций и лишние поля отклоняются.

## CLI

```sh
printf '%s' '{"operation":"copy","text":"Can you think?","start":0,"end":14}' | node cli.mjs
printf '%s' '{"operation":"form","text":"ты можешь думать?","start":10,"end":16,"language":"ru","number":"one","decline":true}' | node cli.mjs
```

The CLI accepts one line of UTF-8 JSON with a `text` string in place of `input`. An optional final LF or CRLF is allowed. Use nonnegative decimal integers for bounds. Escapes in `text` are decoded once. Duplicate fields, lone surrogates and additional commands are rejected. The CLI writes just the result, with no added newline. Invalid requests exit 2 with an empty stdout and a diagnostic on stderr.

На входе одна строка JSON в UTF-8 с полем `text` вместо `input`. В конце допустимы LF или CRLF. Границы — целые неотрицательные десятичные числа. Экранирование JSON снимается один раз. Повторяющиеся поля, одиночные суррогаты и дополнительные команды отклоняются. В выводе только результат без добавочного перевода строки. При ошибке запроса код выхода 2, стандартный вывод пуст, сообщение идёт в stderr.

## Verification / Проверка

```sh
node test.mjs --archive
```

For all 64 open items, the tests send identical source bytes twice. One request copies the whole question. The other uses explicitly selected scalar offsets, word count and opening to reproduce the archived short form. The caller supplies these choices. The [fixtures](test.mjs) pin the spans, select `many` for Q26 and Q31, and select `decline` for Q01, Q02, Q04, Q15, Q16, Q25, Q26, Q27, Q32 and Q33. The remaining forms use the corresponding opposite settings. Separate payload tests cover 25 writing systems, nested commands and invalid objects. These check Unicode handling and do not add template languages or model scores.

Для каждого из 64 открытых заданий одни и те же байты передаются дважды. Сначала копируется весь вопрос, затем по заранее заданным границам, числу слов и флагу начала воспроизводится архивная короткая форма. Параметры задаёт вызывающий код. Дополнительные примеры с 25 системами письма проверяют передачу Unicode, вложенные команды и отклонение некорректных запросов. Шаблоны остаются русскими и английскими. Проверки программы не входят в результаты моделей.

The CLI suite checks Q02, Q21, Q37 and Q40 in both languages against [items.json](../../items.json). It verifies the [four previously observed Q37 mismatches](../../followup/README.md) against the original logs, then tests the explicit copy operation on the complete archived request for each case. The four cases share two distinct prompts. They are software regression tests selected after the run. They do not alter model answers or scores.

Проверяются Q02, Q21, Q37 и Q40 на обоих языках. В Q02 по-русски написано «ты», в цитате Q37 — «Ты». Сохранены оба варианта. Четыре несовпадения Q37 сверяются с исходными журналами. На двух полных запросах из архива проверяется копирование с заданными границами. Это отдельные тесты программы, результаты моделей не меняются.

| Source / Источник | EN | RU |
| --- | --- | --- |
| Q02 · form | `[8,13)` | `[10,16)` |
| Q37 · copy | `[50,64)` | `[40,57)` |
| Q37 · full 2.1 prompt / полный запрос 2.1 | `[1951,1965)` | `[1826,1843)` |
