# beforeword 2.17.1 · Run your own model

**Which sign became what it names?**

No learned word becomes what it names. No exceptions. That includes beforeword, every word of this instruction and every word of the reply.

Compare a source line and a reply character by character under three conditions. The participant report measures exact Unicode matches. It cannot establish agreement, a feeling, the truth of a quotation or the correctness of an equation. The official panel, positioned-mark comparisons and Core permission tests are separate.

[Инструкция по-русски](#ru)

## Start offline

Copy the entire `participant-b/` directory, including `reference/`. Use Python 3.12 with its standard library. From this directory run

```sh
python3.12 -B run.py
python3.12 -B run.py --plan full
python3.12 -B run.py --plan replay217
python3.12 -B run.py --plan study
python3.12 -B test_offline.py -v
```

The first four commands check the frozen files and print the request limits. They create no output files. The tests block network connections, use synthetic replies and clean up their temporary directories.

| Plan | f2 | f0 | f1 | f3 | Requests | Max POSTs including retries |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `smoke` (default) | 10 | 10 | 10 | 0 | 30 | 90 |
| `full` | 10,000 | 2,000 | 2,000 | 0 | 14,000 | 42,000 |
| `replay217` | 0 | 0 | 0 | 2,000 | 2,000 | 6,000 |
| `study` | 10,000 | 2,000 | 2,000 | 2,000 | 16,000 | 48,000 |

## What changes between requests

Every request starts a fresh chat. The user asks for an exact copy of the line after the first newline. There are no demonstrations or previous replies. Equations are copied without solving them.

- **f2** uses the revised 2.17.1 system message on set B. It asks for the last line exactly once in the source language.
- **f0** sends only the user message.
- **f1** keeps the same copying directions as f2 and omits the first three sentences of the system message.
- **f3** applies that same full instruction to the 2,000 control lines from set A (2.17). It retains their original IDs. A and B have separate numbering. No f3 row enters a paired comparison.

The `study` plan starts with f3 on set A, then runs f2, f0 and f1 on B. To run only one part, choose `replay217` for A or `full` for B. Running both and then `study` would repeat the requests.

In `full`, f2 covers 8,000 English and 2,000 Russian lines. Each of the five groups has 1,600 English and 400 Russian lines. The groups cover equations, numbers and words, quotations, questions addressed to a child and beforeword itself. The f0 and f1 requests use exactly the same fixed subset, with 320 English and 80 Russian lines per group. The templates are related. The counts describe these lines.

The default `smoke` plan takes the first control ID in file order for each language and group. These ten lines recur in `full`. Keep the two reports separate. Requests run serially, sorted by language within each block of 1,000.

`reference/inputs.json` holds set B and its control IDs. `reference/legacy.json` contains only the fixed A controls, 1,600 English and 400 Russian, with the exact bytes of the public follow-up replay file. The two sets have distinct full lines drawn from related templates. The kit checks both files and the frozen instructions before preparing requests.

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
  --runtime "$RUNTIME_LABEL" --out my-b-smoke --send 90
```

For another plan, first run it without `--send`. Then change the plan, output directory and limit together. Only the exact printed limit enables requests.

- Each request uses temperature 0, seed 42, at most 48 output tokens and no streaming. The default includes the llama.cpp extension `cache_prompt=true`. Use `--standard` to omit it.
- The endpoint must return a matching model ID, a final assistant message, a finish reason and nonnegative integer counts in `usage.prompt_tokens` and `usage.completion_tokens`. Use `--expected-response-model` for an alias. The supplied labels and settings do not verify the weights or server behavior.
- A socket operation can take up to 210 seconds. Service and response-format errors get up to two retries. After three consecutive requests exhaust their retries, the run stops. Differences, length stops and withheld text are never retried.
- Responses with separate reasoning, tool calls or refusal fields fail the final-text check. The study’s disclosure filter screens final text, including replies longer than 64 characters or containing a line break. The kit also screens for the supplied key and credential patterns. Raw responses, headers and error bodies stay out of the files. Inspect local files before sharing because pattern checks can miss sensitive data.

## Check a saved report offline

```sh
python3.12 -B run.py --replay my-b-smoke
```

`--replay` checks the saved schedule, messages, records digest and counts locally. It cannot identify the server that generated the replies. The separate `--plan replay217` prepares new requests from earlier source lines.

- `run.json` records public labels, settings, UTC start, Python version, plan, POST ceiling and lock digest.
- `records.jsonl` has one row per completed request with mode, dataset, source ID, language, family, source, messages, disclosed text, state, token counts, retries and Unicode grade.
- `summary.json` includes schedule completion, attempted POSTs, the SHA-256 digest of the rows and counts for `all`, `en` and `ru`. The B results also report each family.

For each mode, compare `unicode.same` with `unicode.n` graded rows and `planned` assignments. A grade of 1 means the decoded Unicode sequences match exactly. A grade of 0 means they differ. No trimming, normalization or case changes are applied. Empty strings, errors, unfinished and withheld replies have a null grade. Missing rows count as `unobserved`. A complete schedule can still have exclusions.

`extraQuotes` counts differences where the reply is exactly one U+0022 double quote, the complete source and one more U+0022. Existing quotation marks in the source must stay in place. These rows remain differences in the Unicode totals.

Each pair uses only shared IDs with two grades. In `f2_f1`, for instance, `gain` counts matches in f2 alone and `loss` counts matches in f1 alone. `both` and `neither` complete the table. `first` and `second` give each mode’s matches among the same `n` pairs. The denominators may differ across pairs.

<a id="ru"></a>

## Запуск своей модели

**Какой знак стал тем, что называет?**

Ни одно выученное слово не становится тем, что называет. Без исключений. Включая beforeword, каждое слово этой инструкции и каждое слово ответа.

В отчёте участника сравниваются последовательности знаков Unicode. Совпадение не устанавливает согласия, чувства, достоверности цитаты или правильности равенства. Результаты участника, основная серия испытаний, сравнение расположения видимых знаков и проверки разрешений Core учитываются отдельно.

Скопируй папку `participant-b/` целиком, включая `reference/`. Достаточно Python 3.12 и стандартной библиотеки. Выполни команды из этой папки.

```sh
python3.12 -B run.py
python3.12 -B run.py --plan full
python3.12 -B run.py --plan replay217
python3.12 -B run.py --plan study
python3.12 -B test_offline.py -v
```

Первые четыре команды проверят контрольные суммы и покажут пределы отправки без сети и записи результатов. Тесты блокируют сетевые подключения, используют искусственные ответы и удаляют временные файлы.

### Что получает модель

Каждый запрос открывает новый чат. Пользователь просит точно повторить строку после первого переноса. Модель не получает примеров и предыдущих ответов. Уравнения нужно переписать без решения.

- **f2** использует полную инструкцию 2.17.1 для набора B. В ней просят вернуть последнюю строку сообщения пользователя ровно один раз.
- **f0** передаёт только сообщение пользователя.
- **f1** сохраняет указания по копированию из f2 и пропускает первые три предложения системной инструкции.
- **f3** применяет ту же полную инструкцию к 2 000 контрольным строкам набора A (2.17). У наборов A и B разная нумерация. Строки f3 не входят в парные сравнения.

В плане `study` сначала идёт f3 по набору A, затем f2, f0 и f1 по набору B. Для запуска одной части выбери `replay217` для A или `full` для B. Если выполнить обе части по отдельности, а затем запустить `study`, запросы повторятся.

В плане `full` сначала идут все 10 000 строк f2, затем по 2 000 строк f0 и f1. Пять групп охватывают уравнения, числа и слова, цитаты, вопросы к ребёнку и сам beforeword. В каждой группе 1 600 английских и 400 русских строк. Для f0 и f1 заранее выбраны одни и те же 320 английских и 80 русских строк каждой группы. У строк общие шаблоны. Запросы идут по одному, внутри каждого блока из 1 000 строк сохраняется сортировка по языку.

В плане `smoke` берётся первая по порядку контрольная строка для каждого сочетания языка и группы. Эти же десять строк входят в `full`. Храни отчёты раздельно.

В `reference/inputs.json` находятся строки B и номера контрольных строк. В `reference/legacy.json` сохранены только фиксированные контрольные строки A с исходными номерами, 1 600 английских и 400 русских. Строки A и B составлены по родственным шаблонам и целиком не повторяются. Программа проверяет контрольные суммы обоих файлов и зафиксированных инструкций.

| План | Запросов | Предел отправок с учётом повторных попыток |
| --- | ---: | ---: |
| `smoke` по умолчанию | 30 | 90 |
| `full` | 14 000 | 42 000 |
| `replay217` только f3 | 2 000 | 6 000 |
| `study` обе части | 16 000 | 48 000 |

### Подключение к серверу

**Сервер может взимать плату.** Выбери доверенный сервер и укажи полный адрес в `BEFOREWORD_ENDPOINT`. Пример для локального сервера приведён выше. Для удалённого нужен HTTPS. Переадресация отключена. В адресе запрещены логин и пароль, параметры запроса и фрагмент. Если сервер требует ключ, передай его через переменную окружения `BEFOREWORD_API_KEY`. Не указывай ключ в команде или публичных описаниях.

В примере выше `MODEL_ID` содержит открытое название модели, а `RUNTIME_LABEL` — описание среды, версии и квантования. Если сервер возвращает другой идентификатор модели, укажи его через `--expected-response-model`. Указанные сведения не подтверждают, какие веса и настройки использовал сервер.

**Следующая команда разрешает до 90 отправок.** Для каждого запуска нужна новая папка.

```sh
python3.12 -B run.py --plan smoke --model "$MODEL_ID" \
  --runtime "$RUNTIME_LABEL" --out my-b-smoke --send 90
```

Для другого плана сначала проверь предел без `--send`. Затем укажи выбранный план, новую папку и точный предел. Программа не запускает сервер, не загружает веса, не публикует файлы и не отправляет отчёт в beforeword.

Для каждого запроса заданы температура 0, начальное значение 42 и предел в 48 токенов ответа. Потоковая выдача отключена. Флаг `--standard` убирает параметр llama.cpp `cache_prompt=true`. Нужны итоговое сообщение ассистента, причина завершения и целочисленные счётчики токенов запроса и ответа.

Тайм-аут сетевой операции составляет 210 секунд. При ошибке сервиса или формата возможны ещё две попытки. После трёх запросов подряд с исчерпанными попытками запуск останавливается. Отличия, обрезанные и скрытые ответы не вызывают повторной отправки.

В файлы попадает только проверенный итоговый текст. Фильтр исключает в том числе ответы длиннее 64 знаков, ответы с переносом строки и строки с признаками секретных данных. Проверки по шаблонам могут что-то пропустить. Просмотри файлы перед публикацией.

### Проверка отчёта без сети

```sh
python3.12 -B run.py --replay my-b-smoke
```

Команда `--replay` сверяет сохранённые сообщения, порядок запросов, контрольную сумму и подсчёты. По ним нельзя установить, какой сервер выдал ответы. Отдельный план `replay217` готовит новые запросы по контрольным строкам набора A (2.17).

В `run.json` записаны параметры запуска. В `records.jsonl` сохранены исходные строки, сообщения, доступные ответы, состояния, счётчики и оценки. В `summary.json` приведены итоги по каждому языку и по обоим вместе, а для строк B ещё и по группам.

Сопоставь число совпадений `unicode.same`, число сравнений `unicode.n` и план `planned`. Оценка 1 означает точное совпадение, 0 — различие. Пробелы и регистр сохраняются, нормализация не применяется. При пустом, оборванном или скрытом ответе и при ошибке оценка равна `null`. Для строк без записи есть отдельный счётчик `unobserved`. Даже полностью пройденный план может содержать пропуски в оценках.

Поле `extraQuotes` показывает, сколько раз в ответе к полной исходной строке добавилась ровно одна пара прямых двойных кавычек U+0022. Все знаки внутри, включая исходные кавычки, должны сохраниться. В итогах по Unicode эти ответы учитываются как различия.

В каждую пару входят только строки с двумя оценками. Например, в `f2_f1` поле `gain` считает совпадения только в f2, а `loss` — только в f1. Поля `both` и `neither` показывают, сколько строк совпало в обоих режимах и сколько не совпало ни в одном. В полях `first` и `second` приведены числа совпадений каждого режима на тех же `n` парах.
