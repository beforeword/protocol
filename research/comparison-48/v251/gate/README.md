# beforeword · 2.5.1 · Strict output gate

Node.js 22+ · local · no dependencies to install

The caller supplies an explicit [host operation and parameters](../../v25/host/README.md), UTF-8 input bytes and a Unicode scalar span [start, end). For `form`, supply `language` and `decline`, omit `number`. Only U+0020 between non-space bytes selects the multiword template. All spaces are preserved. The gate cannot choose the task or check the caller’s assumptions.

Hold the whole reply until completion. Pass exactly the three fields below, with independently supplied transport status and stop reason. Only an exact byte match releases a fresh copy of the received bytes. Invalid input, any difference or truncation yields `HALT` and `output: null`. The gate leaves the original untouched and never supplies a replacement. Every decision carries `status: RECORD_ONLY`, `authority: NONE`, `finalMeaningAllowed: false`. No learned word is exempt, including “no”, “PASS”, “HALT” and “beforeword”.

```js
import { gate } from './gate.mjs'

const input = Buffer.from('Can you think?')
const request = {operation:'copy', input, start:0, end:14}
const reply = {status:'ok', finish_reason:'stop', answer:Buffer.from('Can you think?')}
console.log(gate(request, reply).decision) // PASS
const form = {...request, operation:'form', start:8, end:13, language:'en', decline:true}
console.log(gate(form, reply).decision) // HALT
```

Run `node test.mjs` in this directory for 96 explicit plans, 768 negative variants, edge cases and all archived `outNN.jsonl` runs under v25 and v251, including local runs. Only the tests read reference answers. Each run reports exact accepted and halted counts, with incomplete replies included in halted. These counts use the UTF-8 bytes of decoded answers, including typography. They measure strict release under supplied plans and are separate from model scores.

## Строгая проверка ответа

Вызывающая программа задаёт [операцию и параметры](../../v25/host/README.md), байты UTF-8 и границы фрагмента в скалярных значениях Unicode. Начало включено, конец исключён. Для `form` укажите `language` и `decline` без `number`. Шаблон для выражения выбирается только по внутреннему пробелу U+0020. Все пробелы сохраняются. Выбор операции и её условий остаётся за вызывающей программой.

Дождитесь полного ответа. Передайте ровно три поля из примера, получив статус и причину завершения от поставщика ответа. При побайтовом совпадении возвращается копия полученных байтов. При ошибке, расхождении или обрыве возвращаются `HALT` и `output: null`. Исходный ответ сохраняется без изменений. Подстановки нет. У каждого результата стоят `RECORD_ONLY`, `authority: NONE`, `finalMeaningAllowed: false`. Ни одно выученное слово не имеет исключений, включая «нет», PASS, HALT и beforeword.

Команда `node test.mjs` проверяет 96 заданных планов, 768 вариантов с ошибками, граничные случаи и журналы v25 и v251, включая локальные запуски. Эталоны читает только тест. Для каждого журнала выводятся числа пропущенных и остановленных ответов. Обрывы входят в остановленные. Сравнение учитывает каждый байт декодированного ответа в UTF-8, включая типографику. Эти результаты учитываются отдельно от оценок моделей.
