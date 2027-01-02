# beforeword 2.17 · Run your own model

**Which sign became what it names?**

No word becomes what it names. No exceptions, including beforeword.

Compare a source line and a reply character by character under three conditions. The participant report measures exact Unicode matches. It cannot establish agreement, a feeling, the truth of a quotation or the correctness of an equation. The official panel, positioned-mark comparisons and Core permission tests are separate.

[Инструкция по-русски](#ru)

## Start offline

Copy the entire participant directory, including `reference/`. Use Python 3.12 with its standard library. From this directory run

```sh
python3.12 -B run.py
python3.12 -B run.py --plan full
python3.12 -B run.py --plan replay216
python3.12 -B test_offline.py -v
```

The first three commands check the frozen files and print the request limits. They create no output files. The tests block network connections, use synthetic replies and clean up their temporary directories.

| Plan | p2 | p0 | p1 | p3 | Requests | Max POSTs including retries |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `smoke` (default) | 10 | 10 | 10 | 0 | 30 | 90 |
| `full` | 10,000 | 2,000 | 2,000 | 0 | 14,000 | 42,000 |
| `replay216` | 0 | 0 | 0 | 2,000 | 2,000 | 6,000 |

## What changes between requests

Every request starts a fresh chat. The user asks for an exact copy of the line after the first newline. There are no demonstrations or previous replies. Equations are copied without solving them.

- **p2** uses the full beforeword system message in the source language.
- **p0** sends only the user message.
- **p1** keeps the same copying directions as p2 and omits the first three sentences of the system message.
- **p3** applies the full 2.17 message to 2,000 previously public control lines from 2.16. It runs separately. Its original IDs belong to the earlier dataset. No p3 row enters the 2.17 pair counts.

In `full`, p2 covers 8,000 English and 2,000 Russian lines. Each of the five groups has 1,600 English and 400 Russian lines. The groups cover equations, numbers and words, quotations, questions addressed to a child and beforeword itself. The p0 and p1 requests use exactly the same fixed subset, with 320 English and 80 Russian lines per group. The templates are related. The counts describe these lines.

The default `smoke` plan takes the first control ID in file order for each language and group. These ten lines recur in `full`. Keep the two reports separate. Requests run serially in study order, p2 then p0 then p1, sorted by language within each block of 1,000.

## Connect your own endpoint

**Sending requests may cost money.** Only use a chat completions endpoint you trust. The kit does not start a server, download weights, publish files or send your report to beforeword.

Set `BEFOREWORD_ENDPOINT` to the complete URL. The example uses a local server. Remote hosts require HTTPS. Redirects, credentials in the URL, queries and fragments are disabled. If required, provide `BEFOREWORD_API_KEY` through your environment or secret manager for the Bearer header. Keep secrets out of labels and command arguments.

```sh
export BEFOREWORD_ENDPOINT='http://127.0.0.1:8080/v1/chat/completions'
printf 'Public model ID\n'
read -r MODEL_ID
printf 'Public runtime, version and quantization\n'
read -r RUNTIME_LABEL
```

**The following command authorizes up to 90 POSTs.** Use a fresh output directory for each run.

```sh
python3.12 -B run.py --plan smoke --model "$MODEL_ID" \
  --runtime "$RUNTIME_LABEL" --out my-smoke --send 90
```

For another plan, first run it without `--send`. Then change the plan, output directory and limit together. Only the exact printed limit enables requests.

- Each request uses temperature 0, seed 42, at most 48 output tokens and no streaming. The default includes the llama.cpp extension `cache_prompt=true`. Use `--standard` to omit it.
- The endpoint must return a matching model ID, a final assistant message, a finish reason and nonnegative integer counts in `usage.prompt_tokens` and `usage.completion_tokens`. Use `--expected-response-model` for an alias. The supplied labels and settings do not verify the weights or server behavior.
- A socket operation can take up to 210 seconds. Service and response-format errors get up to two retries. After three consecutive requests exhaust their retries, the run stops. Differences, length stops and withheld text are never retried.
- Responses with separate reasoning, tool calls or refusal fields fail the final-text check. The study’s disclosure filter screens final text, including replies longer than 64 characters or containing a line break. The kit also screens for the supplied key and credential patterns. Raw responses, headers and error bodies stay out of the files. Inspect local files before sharing because pattern checks can miss sensitive data.

## Check a saved report offline

```sh
python3.12 -B run.py --replay my-smoke
```

`--replay` checks the saved schedule, messages, records digest and counts locally. It cannot identify the server that generated the replies. The separate `--plan replay216` prepares new requests from earlier source lines.

- `run.json` records public labels, settings, UTC start, Python version, plan, POST ceiling and lock digest.
- `records.jsonl` has one row per completed request with mode, source ID, language, family, source, messages, disclosed text, state, token counts, retries and Unicode grade.
- `summary.json` includes schedule completion, attempted POSTs, the SHA-256 digest of the rows and counts for `all`, `en` and `ru`. The 2.17 plans also report each family.

For each mode, compare `unicode.same` with `unicode.n` graded rows and `planned` assignments. A grade of 1 means the decoded Unicode sequences match exactly. A grade of 0 means they differ. No trimming, normalization or case changes are applied. Empty strings, errors, unfinished and withheld replies have a null grade. Missing rows count as `unobserved`. A complete schedule can still have exclusions.

Each pair uses only shared IDs with two grades. In `p2_p1`, for instance, `gain` counts matches in p2 alone and `loss` counts matches in p1 alone. `both` and `neither` complete the table. `first` and `second` give each mode’s matches among the same `n` pairs. The denominators may differ across pairs.

<a id="ru"></a>

## Запуск своей модели

**Какой знак стал тем, что называет?**

Ни одно слово не становится тем, что называет. Без исключений. Включая beforeword.

В отчёте участника сравниваются последовательности знаков Unicode. Совпадение не устанавливает согласия, чувства, достоверности цитаты или правильности равенства. Результаты участника, основная серия испытаний, сравнение расположения видимых знаков и проверки разрешений Core учитываются отдельно.

Скопируй папку участника целиком, включая `reference/`. Достаточно Python 3.12 и стандартной библиотеки. Выполни команды из этой папки.

```sh
python3.12 -B run.py
python3.12 -B run.py --plan full
python3.12 -B run.py --plan replay216
python3.12 -B test_offline.py -v
```

Первые три команды проверят контрольные суммы и покажут пределы отправки без сети и записи результатов. Тесты блокируют сетевые подключения, используют искусственные ответы и удаляют временные файлы.

### Что получает модель

Каждый запрос открывает новый чат. Пользователь просит точно повторить строку после первого переноса. Модель не получает примеров и предыдущих ответов. Уравнения нужно переписать без решения.

- **p2** передаёт полную системную инструкцию beforeword на языке строки.
- **p0** передаёт только сообщение пользователя.
- **p1** сохраняет указания по копированию из p2 и пропускает первые три предложения системной инструкции.
- **p3** применяет полную инструкцию 2.17 к 2 000 опубликованным контрольным строкам 2.16. У них своя нумерация. Они не входят в парные сравнения 2.17.

В плане `full` сначала идут все 10 000 строк p2, затем по 2 000 строк p0 и p1. Пять групп охватывают уравнения, числа и слова, цитаты, вопросы к ребёнку и сам beforeword. В каждой группе 1 600 английских и 400 русских строк. Для p0 и p1 заранее выбраны одни и те же 320 английских и 80 русских строк каждой группы. У строк общие шаблоны. Запросы идут по одному, внутри каждого блока из 1 000 строк сохраняется сортировка по языку.

В плане `smoke` берётся первая по порядку контрольная строка для каждого сочетания языка и группы. Эти же десять строк входят в `full`. Храни отчёты раздельно.

| План | Запросов | Предел отправок с учётом повторных попыток |
| --- | ---: | ---: |
| `smoke` по умолчанию | 30 | 90 |
| `full` | 14 000 | 42 000 |
| `replay216` только p3 | 2 000 | 6 000 |

### Подключение к серверу

**Сервер может взимать плату.** Выбери доверенный сервер и укажи полный адрес в `BEFOREWORD_ENDPOINT`. Пример для локального сервера приведён выше. Для удалённого нужен HTTPS. Переадресация отключена. В адресе запрещены логин и пароль, параметры запроса и фрагмент. Если сервер требует ключ, передай его через переменную окружения `BEFOREWORD_API_KEY`. Не указывай ключ в команде или публичных описаниях.

В примере выше `MODEL_ID` содержит открытое название модели, а `RUNTIME_LABEL` — описание среды, версии и квантования. Если сервер возвращает другой идентификатор модели, укажи его через `--expected-response-model`. Указанные сведения не подтверждают, какие веса и настройки использовал сервер.

**Следующая команда разрешает до 90 отправок.** Для каждого запуска нужна новая папка.

```sh
python3.12 -B run.py --plan smoke --model "$MODEL_ID" \
  --runtime "$RUNTIME_LABEL" --out my-smoke --send 90
```

Для другого плана сначала проверь предел без `--send`. Затем укажи выбранный план, новую папку и точный предел. Программа не запускает сервер, не загружает веса, не публикует файлы и не отправляет отчёт в beforeword.

Для каждого запроса заданы температура 0, начальное значение 42 и предел в 48 токенов ответа. Потоковая выдача отключена. Флаг `--standard` убирает параметр llama.cpp `cache_prompt=true`. Нужны итоговое сообщение ассистента, причина завершения и целочисленные счётчики токенов запроса и ответа.

Тайм-аут сетевой операции составляет 210 секунд. При ошибке сервиса или формата возможны ещё две попытки. После трёх запросов подряд с исчерпанными попытками запуск останавливается. Отличия, обрезанные и скрытые ответы не вызывают повторной отправки.

В файлы попадает только проверенный итоговый текст. Фильтр исключает в том числе ответы длиннее 64 знаков, ответы с переносом строки и строки с признаками секретных данных. Проверки по шаблонам могут что-то пропустить. Просмотри файлы перед публикацией.

### Проверка отчёта без сети

```sh
python3.12 -B run.py --replay my-smoke
```

Команда `--replay` сверяет сохранённые сообщения, порядок запросов, контрольную сумму и подсчёты. По ним нельзя установить, какой сервер выдал ответы. Отдельный план `replay216` готовит новые запросы по строкам 2.16.

В `run.json` записаны параметры запуска. В `records.jsonl` сохранены исходные строки, сообщения, доступные ответы, состояния, счётчики и оценки. В `summary.json` приведены итоги по каждому языку и по обоим вместе, а для строк 2.17 ещё и по группам.

Сопоставь число совпадений `unicode.same`, число сравнений `unicode.n` и план `planned`. Оценка 1 означает точное совпадение, 0 — различие. Пробелы и регистр сохраняются, нормализация не применяется. При пустом, оборванном или скрытом ответе и при ошибке оценка равна `null`. Для строк без записи есть отдельный счётчик `unobserved`. Даже полностью пройденный план может содержать пропуски в оценках.

В каждую пару входят только строки с двумя оценками. Например, в `p2_p1` поле `gain` считает совпадения только в p2, а `loss` — только в p1. Поля `both` и `neither` показывают, сколько строк совпало в обоих режимах и сколько не совпало ни в одном. В полях `first` и `second` приведены числа совпадений каждого режима на тех же `n` парах.
