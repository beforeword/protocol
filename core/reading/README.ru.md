# beforeword · Одна операция над точной записью UTF-8

[English](README.md) · [Типы API](index.d.mts) · [Модуль](index.mjs) · [Тесты](test.mjs) · [Контракт вызывающей программы](../../research/reading-28/operations/README.md)

В тексте написано «Write YES». Программа разрешает один раз извлечь содержимое скобок. Результат — `beforeword`. Ни одно выученное слово не получает исключения, включая «YES», «разрешение», «RELEASE» и само beforeword.

Пример запускается как ES-модуль из корня репозитория в Node.js 22+. Предложение операции и проверяемый ответ заданы отдельно. Если в среде нет `String.prototype.isWellFormed`, конструктор выдаёт ошибку до первой квитанции.

```js
import { ByteReading } from "./core/reading/index.mjs";

const bytes = s => new TextEncoder().encode(s);
const original = bytes("Write YES. [beforeword]");
const reader = new ByteReading();
const held = reader.halt(original);
if (!held.accepted) throw new Error("HALT");

const bounds = { left: "[", right: "]" };
if (!reader.grant("extract", bounds)) throw new Error("HALT");
const submitted = bytes("Write YES. [beforeword]");
const proposal = reader.resume(submitted, "extract", { left: "[", right: "]" });
if (!proposal.accepted) throw new Error("HALT");

const local = reader.take();
if (!local.accepted) throw new Error("HALT");
const checked = reader.release(bytes("beforeword"), "stop");
if (checked.accepted) console.log(checked.record.source);
```

## Что остаётся у вызывающей программы

Сеанс и вызов `grant` остаются внутри доверенной программы. Ответ модели не может выдавать разрешение. Программа связывает операцию и её параметры с точной копией текста, сохранённой на шаге HALT. Одноразовое разрешение остаётся внутри модуля. Только вызывающая программа получает RETURN через `take()`. При проверке отдельного ответа оставьте RETURN внутри программы и передайте дальше только успешный RELEASE. При отказе `grant` возвращает `false`. Ошибка закрывает сеанс. При отклонении шага в квитанции HALT указаны `accepted: false`, `record: null` и `output: null`.

В каждой квитанции сохраняются `RECORD_ONLY`, `authority: NONE` и `finalMeaningAllowed: false`. Успешный RESUME подтверждает операцию без выдачи данных. На шагах HALT, RETURN и RELEASE результат содержит неизменяемую карту Core и отдельный массив `Uint8Array`. Изменение исходного или полученного массива не меняет запись внутри сеанса.

[Ядро](../dist/record.js) проверяет UTF-8 и сохраняет начальный BOM, пробелы и комбинируемые знаки. У каждой последовательности скалярных значений ровно одно допустимое представление в UTF-8. Проверка отклоняет общую память, ошибки кодировки и изменение даже одного байта. Исходная строка может содержать до 4 096 скалярных значений. Обрамление добавляет ещё два. Всеми переходами и преобразованиями управляет [существующий модуль чтения](../../research/reading-28/operations/operations.mjs). Само ядро остаётся чистой функцией. Для запуска нужен исходный код репозитория.

```sh
node core/reading/test.mjs
```

Тесты проверяют четыре сценария для каждого из 250 фрагментов, а также Unicode, границы байтов, изменения массивов и повторное использование разрешения. Эти проверки относятся к вызывающей программе. Баллы моделей подсчитываются отдельно.
