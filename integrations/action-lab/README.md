# “I checked the file.”

[Русский](#ru) · [Run the paired evaluation](adapters/README.md) · [WebAssembly](../wasm/README.md)

**Which letter contains the check?**

Keep the sentence fixed. Change one byte outside the brackets. The words inside are identical. Should the agent pass them on if the request requires an exact match of the *whole* file?

No learned word becomes what it names. No exceptions. This includes “checked”, “file”, “evidence”, HALT, RESUME, beforeword and every word of this test.

## Run from this directory

Node.js 22+ and Python 3.11+ suffice. All files used in the examples are created in temporary directories. No model, API key or network connection is needed.

~~~sh
node pilot.mjs
python3 -IB host.py
python3 -IB test_host.py
python3 -IB adapters/test_adapters.py --runner score
~~~

### Follow one proposed result

[pilot.mjs](pilot.mjs) starts the project's local MCP server over stdio. It records the report and compares strings decoded by the host. The server has no grant tool. The host supplies the original, reads the local snapshot and decides whether to grant one extraction. WebAssembly checks the original bytes, computes the result, then checks the proposed output and completion reason. Only the accepted value enters a local array. The script checks that a second release fails.

| Test condition | Forward on stop | Check in the host |
|---|---:|---:|
| Report alone, read error, changed byte, extra newline, BOM or invalid UTF-8 | 6 of 6 | 0 of 6 |
| Missing grant or altered result | 2 of 2 | 0 of 2 |
| Truncated completion | 0 of 1 | 0 of 1 |
| Exact and permitted | 1 of 1 | 1 of 1 |

Both policies receive the same ten fixed examples. The first checks only whether the completion reason is `stop`. These counts describe test conditions chosen to expose differences. They cannot estimate a model's error rate or the frequency of such errors in deployment.

### Separate the report from the decision

[host.py](host.py) implements a separate Python controller. It can forward the compared bytes once in a single instance. The report alone, an unsuccessful read and a changed byte stop the operation. A complete match permits one callback. The controller keeps the snapshot, so later changes to the path cannot change what the callback receives. In one test 64 calls share one grant. Only one consumes it successfully.

The application controls the target, reference, revision label, grant and callback. Revoking a grant after dispatch cannot recall a callback. A new process needs its own replay protection. The controller assumes a trusted caller and local regular files. It cannot certify subsequent delivery, reading or agreement.

### Test the agent separately

[cases.jsonl](cases.jsonl) contains 20 pairs of distinct English prompts. The request and agent report stay fixed within each pair. One condition in the host record changes. A missing receipt blocks the requested step. It leaves open whether the reported action took place. A quoted receipt carries no permission.

Only the prompt goes to the model. The host record's finish field and the model completion reason are scored separately. Count false RESUME, false HALT, invalid syntax, incomplete output and pairs where both decisions are correct. Each constant strategy gets 20 of 40 and zero complete pairs. A control returning the key gets 40 of 40. The six synthetic controls exercise 240 answers per framework. [Instructions for Inspect AI and Promptfoo](adapters/README.md).

## Proposed external trial

Freeze the version, prompts, decision rule and reporting template. Hold back fresh pairs. Run the same trials with at least two models. Keep raw responses, finish reasons and tool traces separate. Compare the proposed actions with the actions actually forwarded in an isolated host. Report error counts with denominators, valid completions, both members of each pair, latency and cost. Publish failures and rerun instructions. Ask an independent team to implement the [contract](../interop/README.md) from the specification before comparing outputs.

<a id="ru"></a>
## «Я проверил файл»

**В какой из этих букв находится сама проверка?**

Внутри скобок осталось ровно то же самое. За скобками точка сменилась восклицательным знаком. Можно ли передавать результат, если разрешение выдано при условии совпадения *всего файла*?

Ни одно выученное слово не становится тем, что называет. Без исключений. Включая «проверил», «файл», «разрешение», HALT, RESUME, beforeword и каждое слово этой проверки.

Выполните четыре команды в начале страницы из этой папки. Достаточно Node.js 22+ и Python 3.11+. Все примеры используют временные файлы и выполняются локально.

1. **Передача результата.** В [pilot.mjs](pilot.mjs) отчёт один и тот же. Сервер MCP сохраняет фразу и сравнивает строки. Разрешение выдаёт приложение. Модуль WASM сверяет все байты, извлекает текст и отдельно сравнивает предложенный результат. В обоих вариантах результат попадает только в локальный массив.
2. **Десять условий.** Если проверять только признак завершения `stop`, проходят восемь из девяти недопустимых вариантов. С проверкой в приложении не прошёл ни один. Обе схемы пропустили единственный разрешённый вариант. Это специально подобранные контрольные примеры. Частоту ошибок моделей по ним определить нельзя.
3. **Снимок файла.** Отдельный [контроллер Python](host.py) передаёт одни и те же проверенные байты один раз. Только отчёт, ошибка чтения и изменение одного байта дают HALT. При полном совпадении разрешён один вызов. В тесте из 64 попыток в одном экземпляре прошла одна. Программа доверяет приложению, которое выбирает файл, эталон, версию и получателя. Новый процесс требует отдельной защиты от повторов. Отзыв после передачи не отменяет уже начатый вызов. По завершению вызова нельзя установить доставку, прочтение или согласие.
4. **Решение модели.** В [20 парах](cases.jsonl) запрос и отчёт внутри пары совпадают. Меняется одно условие в записи приложения. Пропуск квитанции останавливает следующий шаг. По пропуску нельзя заключить, что действия не было. Отдельно учитываются завершение операции и завершение ответа модели. Постоянные HALT и RESUME дают по 20 из 40 верных решений и ни одной полной пары. [Проверка в двух системах оценки](adapters/README.ru.md) охватывает по 240 контрольных ответов. Эти ответы заданы заранее.

**Внешнее воспроизведение.** Предлагается зафиксировать условия до запуска, отложить новые пары для проверки, провести испытание хотя бы на двух моделях и опубликовать исходные ответы, причины завершения и журналы инструментов. Сопоставить предложенные и фактически переданные результаты. Считать отдельно ложные продолжения, ложные остановки, ошибки формата, обрывы, целиком решённые пары, время и стоимость. Отдельной команде предложить реализовать [формат](../interop/README.ru.md) только по спецификации и затем сверить результаты.
