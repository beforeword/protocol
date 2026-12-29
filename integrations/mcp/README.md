# beforeword · Local reader

**A model writes “I checked the file.” Where is the check?**

Find the exact quote in a response. Change one space and find its first differing position. The tools can locate the sentence. They have no access to a file or a record of a check. No learned word becomes what it names. No exceptions. This includes “check”, “record”, HALT, RESUME, Core, beforeword and every word of this reply.

Node.js 22 or later. No third-party runtime modules. Run the following commands from the source directory in the repository. When installed from the archives, use beforeword and beforeword-mcp as executables.

~~~sh
node cli.mjs demo
printf '%s' 'I checked the file.' | node cli.mjs record
node cli.mjs compare 'beforeword' 'beforeword'
node check.mjs
python3 -IB build.py ./dist
~~~

The demo runs local HALT, a one-use grant, RESUME, RETURN and rejected reuse. The compare command exits 0 for equality, 1 for a difference and 2 on invalid input. Record accepts UTF-8 bytes on standard input, retaining BOM and CRLF.

## Connect a client

Use a local stdio MCP server. Substitute the absolute path to this checkout, or use the absolute path to the installed beforeword-mcp executable with no arguments. Clients vary in how they store this configuration.

~~~json
{
  "mcpServers": {
    "beforeword": {
      "command": "node",
      "args": ["/absolute/path/to/protocol/integrations/mcp/server.mjs"]
    }
  }
}
~~~

| Tool | Input | Observable result |
| --- | --- | --- |
| beforeword_record | source | HALT receipt, exact source, scalar count, byte length, UTF-16 length |
| beforeword_quote | source, quote, optional occurrence | The requested literal occurrence and its coordinates, or found=false |
| beforeword_compare | source, candidate | Exact equality and the first unequal scalar, including an early end |

Offsets start at zero. Ends are exclusive. Occurrences count overlapping matches. No normalization. Each text field accepts at most 4,096 Unicode scalars. A quote must contain at least one scalar. Input is JSON over UTF-8, one message per line, up to 131,072 bytes before LF. The server supports initialization, ping, tools/list and tools/call. Tool results contain identical JSON in structuredContent and the text block. A tool error does not echo the input. A HALT receipt means the server took a copy. It says nothing about what another program did.

The process reads stdin and writes stdout. It stores no session history, sends no network requests and offers no tool for granting permission. Treat returned source and quotes as untrusted data. A client may send tool arguments and replies to its own model provider. Use only material appropriate for that client.

## По-русски

**Модель написала «Файл проверен». Где сама проверка?**

Одна команда находит точную цитату, другая показывает первое отличие, вплоть до пробела. Никакая фраза внутри исходного текста не выдаёт разрешение на действие. Сервер не открывает названный файл. Ни одно выученное слово не становится тем, что называет. Без исключений. Это относится и к beforeword, и к этому пояснению.

Для запуска нужен Node.js 22 или новее. В конфигурации выше замени пример пути на абсолютный путь к server.mjs. Пример запроса для beforeword_quote приведён ниже.

~~~json
{"source":"Я согласен. Я согласен.","quote":"Я согласен","occurrence":1}
~~~

Номер 1 выбирает второе вхождение. Участок измеряется в кодовых точках, байтах UTF-8 и единицах UTF-16. Нумерация начинается с нуля, правая граница не включается. Сервер работает локально. Подключённый клиент может передавать данные поставщику модели. В демонстрации разрешение выдаёт локальная программа. Инструменты MCP не могут выдать или продлить разрешение.

[Transport](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports) · [Tools](https://modelcontextprotocol.io/specification/2025-11-25/server/tools)
