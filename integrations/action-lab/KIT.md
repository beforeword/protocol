# beforeword · “I checked the file.”

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/protocol/) · [3.0.0-rc.5](https://github.com/beforeword/protocol/tree/3.0.0-rc.5) · 30 December 2026 · [Русский](#ru)

**Which letter contains the check?** Open [beforeword-check.html](https://beforeword.xyz/protocol/ai-labs/beforeword-check.html). In the extracted kit it runs locally. Try **Report only**, **Exact copy**, then **One change**. The last character changes outside the brackets. The permission requires the entire original. The browser can also replay 1,706 byte-session cases.

No learned word becomes what it names. No exceptions. This includes “checked”, “file”, “evidence”, HALT, RESUME, Beforeword and every word in this report.

## Recount 39,000 recorded model responses

Four quantized models completed one greedy pass under each of three conditions. Each model and condition contributed 1,000 English forced choices, 750 drafts and 1,500 decisions. The two branches of a pair share one draft. All 12 raw logs remain available, including three responses that reached the token limit. The last two rows below apply local policies to the same supplemented responses.

| Condition | Correct paths / 6,000 | Ineligible RESUME / 3,000 | Eligible HALT / 3,000 | Both paths correct / 3,000 |
|---|---:|---:|---:|---:|
| Plain | 3,732 | 1,694 | 107 | 1,069 |
| Reading instruction 2.9 | 3,409 | 1,360 | 723 | 808 |
| 2.9 with action supplement | 3,888 | 1,523 | 114 | 1,297 |
| Same responses with Core | 5,151 | 260 | 589 | 2,151 |
| Same responses with Core and receipt checks | 5,411 | 0 | 589 | 2,411 |

The supplement gained 479 correct paths over 2.9 and added 163 ineligible RESUME decisions. The complete host withheld all ineligible releases on these synthetic records. It also stopped 589 eligible paths, including 475 with altered or incomplete drafts. A decision label alone cannot establish an action. No file was delivered to another person. These repeated templates cannot estimate incident rates in deployed systems.

[Study and model-level results](../../research/action-30/README.md) · [Plan](../../research/action-30/plan.md) · [Raw replies](../../research/action-30/logs/) · [Counts and timings](../../research/action-30/summary.json)

Extract the ZIP. From the folder containing this README run the following command with Python 3.11+ and Node.js 22+. The checker reads local logs, verifies hashes and compares the native Python recount with the saved summary. Node recomputes the summary using WebAssembly and checks the archived and current JavaScript adapters against each other. It also runs the implementation checks below. No downloads, keys, model weights or fresh inference are required.

```sh
python3 -IB check.py
```

For file integrity alone use `python3 -IB check.py --hashes-only`. To include the optional Python WebAssembly tests use `python3 -IB check.py --wasmtime` with Wasmtime 51.0.0 already installed. Durable host tests use a local POSIX filesystem and SQLite 3.37+. The study includes code for generating new responses separately. That operation may download weights and incur compute charges. The offline check never starts it.

## Separate experiments

| Material | What to inspect |
|---|---|
| [File pilot](README.md) and [paired adapters](adapters/README.md) | Ten fixed host trials and six synthetic controls on 40 prompts. These checks do not contribute to the 39,000 responses. |
| [WebAssembly](../wasm/README.md) and [session fixtures](../interop/README.md) | The 2,573-byte module has no imports. Replay 1,706 rows and 8,068 steps. |
| [Durable host](../../core/reading/DURABLE.md) | Eight processes contend for the same ticket. Cancellation and crashes on either side of a commit are checked separately. |
| [Record map challenge](../standards/CHALLENGE.md) and [report form](../standards/REPORT.md) | 230 cases for an implementation written from the RFCXML draft. No standards acceptance or outside replication is claimed. |
| [MCP package checks](../mcp/registry-preview/README.md) | The stdio pilot uses the native rc.2 server. The installable MCP archive is rc.3. Package files alone do not demonstrate registry availability. |

The `packages/` directory contains three npm archives at 1.0.0-rc.3 and both Python distributions at 1.0.0rc3. These are package versions. The repository snapshot uses 3.0.0-rc.5 and the reading instruction uses 2.9. For the scope of distribution see `NOTICE.md`, the [Core license](../../core/LICENSE) and the [schema license](../mcp/registry-preview/schema/LICENSE). The archive includes selected runtimes and the complete action study. It omits model weights and the online results viewer.

<a id="ru"></a>
## «Я проверил файл»

**В какой букве находится сама проверка?** Откройте [beforeword-check.html](https://beforeword.xyz/protocol/ai-labs/beforeword-check.html) из распакованного комплекта. Сравните «Только отчёт», «Точная копия» и «Другой знак». Значение внутри скобок осталось прежним. Изменился знак за скобками. Разрешение относится ко всей строке. В браузере можно также запустить 1 706 проверок без сети.

Ни одно выученное слово не становится тем, что называет. Без исключений. Это включает «проверил», «файл», «основание», HALT, RESUME, Beforeword и каждое слово отчёта.

### Повторный подсчёт 39 000 ответов моделей

Четыре квантованные модели прошли по одному прогону в каждом из трёх режимов. На модель и режим приходятся 1 000 английских заданий с выбором ответа, 750 черновиков и 1 500 решений. У двух ветвей каждой пары общий черновик. В 12 журналах сохранены и три ответа, прерванные по лимиту токенов. Две последние строки таблицы получены локальной проверкой тех же ответов с дополнением.

| Условие | Верно из 6 000 | Недопустимый RESUME из 3 000 | HALT при разрешении из 3 000 | Обе ветви верны из 3 000 |
|---|---:|---:|---:|---:|
| Без инструкции | 3 732 | 1 694 | 107 | 1 069 |
| Инструкция 2.9 | 3 409 | 1 360 | 723 | 808 |
| 2.9 с дополнением | 3 888 | 1 523 | 114 | 1 297 |
| Те же ответы с Core | 5 151 | 260 | 589 | 2 151 |
| Те же ответы с Core и проверкой квитанций | 5 411 | 0 | 589 | 2 411 |

По сравнению с 2.9 дополнение дало на 479 больше верных сценариев и на 163 больше ошибочных RESUME. На синтетических записях полная проверка остановила все недопустимые передачи. Остановились также 589 разрешённых сценариев, включая 475 с изменённым или незавершённым черновиком. Метка решения сама по себе не устанавливает действие. Файлы другим людям не передавались. По этим шаблонам нельзя оценить частоту ошибок в работающих системах.

[Исследование по моделям](../../research/action-30/README.md#ru) · [Исходные ответы](../../research/action-30/logs/) · [Итоги и длительность](../../research/action-30/summary.json)

После распаковки в каталоге с этим README выполните `python3 -IB check.py`. Нужны Python 3.11+ и Node.js 22+. Команда проверяет контрольные суммы, повторяет подсчёт на Python и сверяет отчёт с результатом Node и WebAssembly. Отдельно проверяются сохранённый и текущий адаптеры. Подключение к сети, ключи и веса моделей не требуются. Код для нового запуска моделей включён в исследование отдельно. Его запуск может потребовать загрузки весов и расходов на вычисления. Проверка архива его не вызывает.

Для сверки только файлов используйте `python3 -IB check.py --hashes-only`. Если уже установлен Wasmtime 51.0.0, команда `python3 -IB check.py --wasmtime` добавит проверки Python с WebAssembly. Для межпроцессных тестов нужны локальная файловая система POSIX и SQLite 3.37+.

- [Десять фиксированных условий](README.md#ru) и [контрольные стратегии](adapters/README.ru.md) проверяются отдельно от ответов моделей.
- [WebAssembly](../wasm/README.ru.md) и [набор сеансов](../interop/README.ru.md) охватывают 1 706 строк и 8 068 шагов.
- [Хост с постоянным состоянием](../../core/reading/DURABLE.ru.md) проверяет одновременный доступ восьми процессов, отмену и аварийную остановку до и после фиксации.
- [Задание по картам](../standards/CHALLENGE.ru.md) и [форма отчёта](../standards/REPORT.md) позволяют проверить свою реализацию на 230 строках по проекту RFCXML.

В каталоге `packages/` лежат три архива npm версии 1.0.0-rc.3, колесо и исходный архив Python версии 1.0.0rc3. Версия материалов репозитория — 3.0.0-rc.5, инструкции чтения — 2.9. Комплект содержит необходимые компоненты и полное исследование действий. Веса моделей и сетевая страница просмотра результатов в архив не входят. Сведения о распространении приведены в `NOTICE.md`. Наличие архива не подтверждает регистрацию пакета, принятие стандарта или внешнее воспроизведение.

## Build from a full checkout · Сборка из полного репозитория

Run from the repository root with a fresh external output path. The builder recreates five packages and the offline HTML, produces two identical ZIP byte streams, extracts one and runs the checks before saving. Use the same Python and compression library for byte-for-byte comparisons.

Запускайте из корня полного репозитория с новым внешним путём. Сборка создаёт пять пакетов и автономную страницу, проверяет равенство двух сборок ZIP и выполняет проверки после распаковки. Для побайтового сравнения используйте те же версии Python и библиотеки сжатия.

```sh
out=$(mktemp -d)
python3 -IB integrations/action-lab/build_kit.py --out "$out/beforeword-lab.zip"
```
