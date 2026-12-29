# Beforeword · exact extraction under one explicit grant

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · [Русский](#ru) · [Open the 589 cases](../audit/cases.html)

**What happened to the 589 permitted results that stopped?** The [public audit](../audit/README.md) follows each draft, decision and application receipt from the earlier file-agent comparison. Open the HTML file directly from disk. Switch language, filter by model or decision, and inspect changed Unicode characters. The page contains its own data. The two links to the website require a connection.

No learned word becomes what it names. This includes Beforeword, “granted”, “verified”, “stopped” and every word in this report.

## Two different operations

In the earlier public study the strict route required the model's exact draft and decision together with the application checks. Among 3,000 permitted comparisons, 2,411 passed and 589 stopped. Of those 589, the model chose HALT 114 times. Six of these also had a draft mismatch. The other 475 misses were RESUME decisions with an incorrect draft. All 3,000 ineligible comparisons were blocked. The four model runs use the same 1,500 scenarios.

A trusted application may choose `local-extract-once` **before generation** when it already has permission to extract locally. This route takes the original, request and application evidence. It receives no model answer. It cannot be used to overturn a veto or recover from a model stop. RETURN is local. Nothing is delivered to a third party.

The application test covers 750 permitted and 750 prohibited alternatives. Each starts with a fresh host. Its outcome can be aligned with each of four runs, but that does not produce 6,000 distinct inputs. Each second use must fail.

## Recount from the extracted folder

Use Python 3.11+ and Node.js 22+. Run the commands from the directory containing the top-level README and SHA256SUMS. No model, credentials, package downloads or live requests are needed for this check.

```sh
python3 -IB research/action-31/kit/check.py
```

The checker verifies all listed files and the included commitments, exercises the Node host and WebAssembly, replays the four earlier public instruction logs and verifies every saved audit row. It reconstructs the case viewer and compares it byte for byte. To check only the file hashes, append `--hashes-only`. The [individual audit commands](../audit/README.md) are also available. Only navigation links in the packaged viewer and its template are adjusted for opening from disk.

<a id="runtime"></a>
## Optional Python application

Use Python 3.11+, SQLite 3.37+, local POSIX storage and an environment with Wasmtime 51.0.0 already installed. The first command adds cancellation, crash and process-race checks. The second runs all 1,500 earlier scenarios in isolated temporary databases. Disk synchronization may take several minutes. Use `--jobs 1` for a single worker.

```sh
python3 -IB research/action-31/kit/check.py --wasmtime
python3 -IB research/action-31/kit/run_python.py
```

The Python worker receives only the original, request and host record derived from the older public prompts. After the workers exit, the scorer opens the separate answer file. Expected counts are 750 exact RETURN, 750 HALT and 1,500 repeat refusals. A disagreement produces a nonzero exit code.

[Node and Python usage](../../../integrations/host-extract/README.md) · [WebAssembly source](../../../integrations/wasm/beforeword.c) · [SQLite host](../../../core/reading/durable.py) · [Core license](../../../core/LICENSE)

A Node ticket lives in one host instance. The Python variant coordinates trusted processes through a private ledger. It stores plaintext, depends on a trustworthy local clock, and cannot protect against restoring an old database. A receipt does not authenticate its own source.

## Included and withheld material

[Plan](../plan.md) · [Design](../design.md) · [Commitments](../lock.json) · [Candidate EN](../candidate-en.txt) · [Candidate RU](../candidate-ru.txt) · [Tested local operation](../local.mjs) · [Measurement code](../measure.py)

The final archive includes the aggregate file `research/action-31/summary.json`. The private evaluation's prompts, answer keys, generator and raw logs are excluded. The measurement script documents the frozen setup and requires unavailable inputs for a fresh run. The public recount cannot verify the new aggregate figures from private examples. Earlier files under `research/action-30/` are the public inputs and four logs required to reproduce the 589-case audit. This kit makes no claim of independent replication or general reliability.

To rebuild the final ZIP from the complete project checkout, choose a new external path. The builder uses an explicit file list. It runs the checks in a temporary extraction and requires a byte-identical second build before writing. Use the same Python and compression library versions for byte comparisons. Replacing the destination argument with `--preview` skips the summary and saves no file.

```sh
out=$(mktemp -d)
python3 -IB research/action-31/kit/build_kit.py "$out/beforeword-extraction.zip"
```

<a id="ru"></a>
## Точное извлечение по одному явному разрешению

**Почему остановились 589 разрешённых результатов?** [Откройте разбор](../audit/cases.html#ru) прямо с диска. Выберите модель, решение и конкретный пример. Страница показывает исходник, черновик, различия Unicode и квитанцию приложения. Данные встроены в HTML. Две ссылки на сайт требуют соединения.

Ни одно выученное слово не становится называемым. Это относится к Beforeword, «разрешено», «проверено», «остановлено» и каждому слову отчёта.

### Две разные операции

В предыдущем открытом исследовании строгая ветвь требовала точного черновика, решения модели и выполнения условий приложения. Из 3 000 разрешённых сравнений прошли 2 411, остановились 589. В 114 случаях модель выбрала HALT, в том числе в шести одновременно отличался черновик. Ещё в 475 случаях при RESUME черновик расходился с требуемым. Все 3 000 недопустимых сравнений были остановлены. Для четырёх моделей использовались одни и те же 1 500 сценариев.

При отдельном разрешении на локальное извлечение приложение может выбрать `local-extract-once` **до генерации**. На вход поступают исходник, запрос и данные приложения. Ответ модели не используется. Запрет оператора и остановка в задаче с обязательным решением модели не дают права переключиться на этот режим. RETURN возвращает результат локально. Внешней передачи нет.

В наборе приложения 750 разрешённых и 750 запрещённых вариантов. Для каждой альтернативы создаётся отдельный экземпляр. Сопоставление с четырьмя моделями не увеличивает число разных сценариев. Вторую попытку с тем же билетом требуется отклонить.

### Проверка после распаковки

В корне распакованного комплекта выполните `python3 -IB research/action-31/kit/check.py`. Нужны Python 3.11+ и Node.js 22+. Установка пакетов, ключи, сеть и запуск моделей не требуются. Программа проверит контрольные суммы, реализацию Node и WebAssembly, повторит подсчёт по четырём прежним открытым журналам и сверит все строки аудита. Встроенная страница воспроизводится побайтно. В HTML и шаблоне при упаковке адаптируются только адреса перехода на сайт. Для проверки одних контрольных сумм добавьте `--hashes-only`.

Для дополнительных испытаний Python нужны SQLite 3.37+, локальная файловая система POSIX и установленный Wasmtime 51.0.0. Команда `python3 -IB research/action-31/kit/check.py --wasmtime` добавляет проверки отмены, аварийного завершения и конкурирующих процессов.

Команда `python3 -IB research/action-31/kit/run_python.py` проверяет 1 500 старых сценариев в отдельных временных базах. Рабочие процессы получают только исходник, запрос и состояние приложения из прежних открытых данных. После завершения процессов программа сравнения открывает ключи. Ожидаются 750 точных RETURN, 750 HALT и 1 500 отказов при повторе. Проверка может занять несколько минут. Для одного рабочего процесса добавьте `--jobs 1`.

[Примеры Node и Python](../../../integrations/host-extract/README.ru.md) · [Разбор случаев](../audit/README.md) · [План](../plan.md) · [Условия проверки](../design.md) · [Контрольные суммы](../lock.json) · [Русский текст кандидата](../candidate-ru.txt)

Билет Node действует в одном экземпляре. Вариант Python координирует доверенные процессы через закрытую локальную базу. Данные хранятся открытым текстом. Нужны надёжные часы и защита базы от отката. Сама квитанция не подтверждает подлинность своего источника.

В итоговой версии есть сводка `research/action-31/summary.json`. Закрытые задания, ключи, генератор и журналы нового испытания в архив не входят. Код измерения документирует условия. Для нового прогона ему потребуются недоступные в комплекте входы. Открытая сверка не позволяет пересчитать закрытую сводку по отдельным примерам. Прежние открытые файлы в `research/action-30/` нужны для воспроизведения разбора 589 случаев.

Команда сборки приведена в конце английского раздела. Из полного репозитория программа собирает ZIP по явному списку, проверяет распакованные файлы и сверяет две сборки побайтно. Для предварительной проверки без сводки и без сохранения архива вместо пути укажите `--preview`.
