# beforeword · Developer guide

[Русский](#ru) · [Browser](https://beforeword.xyz/protocol/#try) · [Model comparison](https://beforeword.xyz/protocol/leaderboard/) · [Download the packages](https://beforeword.xyz/protocol/#install29)

**I checked the file.**

Which characters report the check? What was opened? What was compared? A tool can preserve that sentence, locate a quotation or compare two sequences. The sentence alone cannot answer the other questions. No learned word becomes what it names. No exceptions. This includes “checked”, beforeword and the questions above.

## Install from a registry

The commands pin release candidates. Choose the package you need. [Try the examples](https://beforeword.xyz/protocol/#install29)

### [PyPI · Python 3.11+](https://pypi.org/project/beforeword-reading/1.0.0rc3/)

Use a virtual environment. The demo runs six local checks.

~~~sh
python -m pip install beforeword-reading==1.0.0rc3
python -m beforeword_reading
~~~

The first entry shows an exact match. The other entries test refusals and fresh grants.

~~~text
    "same": {
      "step": "RETURN",
      "accepted": true,
      "output": "key beforeword"
    },
~~~

### [npm · CLI · Node.js 22+](https://www.npmjs.com/package/beforeword/v/1.0.0-rc.3)

Run the demo in a new project.

~~~sh
npm install --save-exact --ignore-scripts beforeword@1.0.0-rc.3
npx --offline beforeword demo
~~~

Last two lines. The edit succeeds once. Reuse is rejected.

~~~text
{"step":"RETURN","accepted":true,"output":"key beforeword"}
{"step":"HALT","accepted":false,"output":null}
~~~

### [npm · Core · Node.js 22+](https://www.npmjs.com/package/beforeword-transform/v/1.0.0-rc.3)

Read the record format identifier in a new project.

~~~sh
npm install --save-exact --ignore-scripts beforeword-transform@1.0.0-rc.3
node --input-type=module -e "import { PROTOCOL } from 'beforeword-transform'; console.log(PROTOCOL)"
~~~

Expected output

~~~text
beforeword/1.0
~~~

### [npm · MCP · Node.js 22+](https://www.npmjs.com/package/beforeword-mcp/v/1.0.0-rc.3)

[Client configuration](mcp/registry-preview/README.md) · [MCP Registry](https://registry.modelcontextprotocol.io/v0.1/servers/io.github.beforeword%2Fbeforeword-mcp/versions/1.0.0-rc.3) · [Verify the published packages](packages/registry/README.md)

In a new project, send a local ping through standard input using a POSIX shell.

~~~sh
npm install --save-exact --ignore-scripts beforeword-mcp@1.0.0-rc.3
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"ping"}' | npx --offline beforeword-mcp
~~~

Server reply

~~~text
{"jsonrpc":"2.0","id":1,"result":{}}
~~~

## Offline installation

Download the files from the project page and run in the download directory. These commands use the archives directly. Node.js 22+ and Python 3.11+ are supported. Use a fresh project and a virtual environment.

~~~sh
npm install --offline --ignore-scripts --no-audit --no-fund ./beforeword-1.0.0-rc.3.tgz ./beforeword-mcp-1.0.0-rc.3.tgz ./beforeword-transform-1.0.0-rc.3.tgz
npx --offline beforeword demo
python -m pip install --no-index ./beforeword_reading-1.0.0rc3-py3-none-any.whl
python -m beforeword_reading
~~~

## Integrations

| Goal | Implementation and limits |
| --- | --- |
| Inspect a source without sending it to a model | [Browser](browser/) · text or exact UTF-8 file |
| Connect a local agent | [MCP over stdio](mcp/) · exact records, quotes and differences, no grant tool |
| Use one-use grants | [Python](packages/) and [JavaScript](../core/reading/) · the host owns permission |
| Check model responses | [lm-eval, Inspect AI and promptfoo](evals/) · local adapters, historical replay and local endpoint |
| Inspect Chat Completions | [ASGI middleware](gateway/) · buffers the whole JSON or SSE response before a decision |
| Ask about selected text | [LSP, VS Code, Cursor and Web Annotation](editor/) · explicit ranges, no inference of truth |
| Compare four pinned configurations | [Leaderboard](leaderboard/) · dated trials, switch metrics, modes and passes |
| Test a new implementation | [Interoperability kit](interop/) · 1,706 transcripts including 1,500 session paths |
| Review the record format | [RFCXML and community proposal](standards/) · discussion drafts |

The study tag [3.0.0-rc.4](https://github.com/beforeword/protocol/tree/3.0.0-rc.4) fixes the input, results and software used for the comparison. These integrations were added afterwards. Their tests are separate from the study. No external audit, upstream adoption or standards approval is claimed.

<a id="ru"></a>
## Подключение

**«Я проверил файл».**

Какими знаками записано сообщение о проверке? Какой файл открыли? С чем его сравнили? Первое можно показать в самой строке. Для двух остальных ответов нужны другие сведения. Ни одно выученное слово не становится тем, что называет. Без исключений. Это относится к beforeword, к слову «проверил» и ко всем вопросам выше.

[Ввести свой текст](https://beforeword.xyz/ru/protocol/#try) · [Сравнить модели](https://beforeword.xyz/ru/protocol/leaderboard/) · [Скачать пакеты](https://beforeword.xyz/ru/protocol/#install29)

## Установка из реестров

Выбери нужный пакет. В командах указаны точные версии кандидатов в релиз. [Проверить примеры](https://beforeword.xyz/ru/protocol/#install29)

### [PyPI · Python 3.11+](https://pypi.org/project/beforeword-reading/1.0.0rc3/)

Выполни в виртуальном окружении. Пример запускает шесть локальных проверок.

~~~sh
python -m pip install beforeword-reading==1.0.0rc3
python -m beforeword_reading
~~~

В первом примере исходная строка совпала. Дальше в JSON видны отклонённые запросы и новые разрешения.

~~~text
    "same": {
      "step": "RETURN",
      "accepted": true,
      "output": "key beforeword"
    },
~~~

### [npm · CLI · Node.js 22+](https://www.npmjs.com/package/beforeword/v/1.0.0-rc.3)

Запусти пример в новом проекте.

~~~sh
npm install --save-exact --ignore-scripts beforeword@1.0.0-rc.3
npx --offline beforeword demo
~~~

Две последние строки. Правка выполнена один раз. Повтор отклонён.

~~~text
{"step":"RETURN","accepted":true,"output":"key beforeword"}
{"step":"HALT","accepted":false,"output":null}
~~~

### [npm · Core · Node.js 22+](https://www.npmjs.com/package/beforeword-transform/v/1.0.0-rc.3)

Проверь идентификатор формата записи в новом проекте.

~~~sh
npm install --save-exact --ignore-scripts beforeword-transform@1.0.0-rc.3
node --input-type=module -e "import { PROTOCOL } from 'beforeword-transform'; console.log(PROTOCOL)"
~~~

Ожидаемый вывод

~~~text
beforeword/1.0
~~~

### [npm · MCP · Node.js 22+](https://www.npmjs.com/package/beforeword-mcp/v/1.0.0-rc.3)

[Настройка клиента](mcp/registry-preview/README.md#ru) · [MCP Registry](https://registry.modelcontextprotocol.io/v0.1/servers/io.github.beforeword%2Fbeforeword-mcp/versions/1.0.0-rc.3) · [Проверить опубликованные пакеты](packages/registry/README.md)

В новом проекте проверь локальный сервер через стандартный ввод. Команда для оболочки POSIX.

~~~sh
npm install --save-exact --ignore-scripts beforeword-mcp@1.0.0-rc.3
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"ping"}' | npx --offline beforeword-mcp
~~~

Ответ сервера

~~~text
{"jsonrpc":"2.0","id":1,"result":{}}
~~~

## Установка без сети

Скачай пакеты и выполни команды из раздела [Offline installation](#offline-installation) в каталоге загрузок. Установка локальная, без обращения к реестрам. Для Python нужен интерпретатор версии 3.11 или новее в виртуальном окружении. Для JavaScript нужен Node.js 22 или новее.

## Интеграции

- [Python](packages/) и [JavaScript](../core/reading/README.ru.md) сохраняют оригинал. Разрешение выдаёт управляющая программа. Локальный результат и проверка внешнего ответа разделены.
- [MCP](mcp/) позволяет найти точную цитату и первое отличие. [Редактор](editor/README.ru.md) работает с выделением и экспортирует аннотацию JSON-LD.
- [Шлюз](gateway/README.ru.md) проверяет полный ответ до отправки. При буферизации поток не выдаётся постепенно.
- [Адаптеры оценки](evals/README.ru.md) воспроизводят ответы в трёх системах. [Сравнение](leaderboard/) показывает дату, режим и прогон.
- [Комплект совместимости](interop/README.ru.md) позволяет проверить другую реализацию. [Проекты документов](standards/) предназначены для обсуждения.

Эти средства добавлены после фиксации результатов выпуска 3.0.0-rc.4. Внешний аудит, статус стандарта и включение в официальные каталоги систем оценки не заявлены.
