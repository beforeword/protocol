# beforeword-mcp · 1.0.0-rc.3

[Русский](#ru) · [MCP Registry](https://registry.modelcontextprotocol.io/v0.1/servers/io.github.beforeword%2Fbeforeword-mcp/versions/1.0.0-rc.3) · [npm](https://www.npmjs.com/package/beforeword-mcp/v/1.0.0-rc.3) · [Registration run](https://github.com/beforeword/protocol/actions/runs/52584741525) · [Verify both registries](../../packages/registry/README.md)

**“I checked the file.” Which letter contains the check?** The server keeps the exact supplied text, locates quotations and compares two strings. It cannot inspect a file by name, issue a grant or release a stopped operation. No learned word becomes what it names. No exceptions. This includes “checked”, “permission”, “beforeword” and every word on this page.

## Connect a client

Use Node.js 22 or later. For a client that supports `mcpServers`, merge the `beforeword` entry in [client.json](client.json) into your configuration. Preserve existing server entries. On first launch npx downloads the pinned npm version. The server runs locally over stdio. Check what your client sends to a model provider before using private material.

~~~json
{
  "mcpServers": {
    "beforeword": {
      "command": "npx",
      "args": [
        "--yes",
        "--ignore-scripts",
        "beforeword-mcp@1.0.0-rc.3"
      ]
    }
  }
}
~~~

The public [server.json](server.json) describes the registry entry. The package [guide](PACKAGE.md) lists examples and limits. To verify a local installation from a POSIX shell, send a ping. The expected reply is `{"jsonrpc":"2.0","id":1,"result":{}}`.

~~~sh
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"ping"}' | npx --yes --ignore-scripts beforeword-mcp@1.0.0-rc.3
~~~

## Check offline

Run from this directory in the protocol checkout with Python 3.11+, the Python package `jsonschema` 4.x, Node.js 22+ and npm on PATH. The server has no third-party runtime dependencies.

~~~sh
python3 -IB build.py
python3 -IB check.py
~~~

The first command builds in memory. The second compares two builds, validates the Registry entry against the [official JSON Schema](https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json), compares the actual npm tarball with the entry and installs it in a temporary project with networking and install scripts disabled. It checks the installed executable over stdio, including initialization, all three tools, Unicode boundaries and a rejected request for a grant. Temporary files are removed.

To retain a local archive, choose a directory outside this checkout. To test an existing archive, pass the file explicitly.

~~~sh
python3 -IB build.py --out /path/to/output
python3 -IB check.py --archive /path/to/output/beforeword-mcp-1.0.0-rc.3.tgz
~~~

The build writes the new version into the archived server. Earlier packages remain unchanged. The npm [manifest](package-manifest.json) has the same `mcpName` as the Registry entry. The [public check](../../packages/registry/README.md) downloads the exact npm package and compares the registered descriptor with [server.json](server.json).

The [test fixture](schema/server.schema.json) is the unchanged official schema dated 2025-12-11. [Upstream license](schema/LICENSE) · [MCP Registry source](https://github.com/modelcontextprotocol/registry). Neither file enters the npm archive. The check pins the schema digest. Use `--schema FILE` to compare a separately obtained copy. Review changed schema bytes before updating the pin.

<a id="ru"></a>
## Русский

**«Я проверил файл». В какой букве находится проверка?** Сервер сохраняет переданный текст, находит цитату и сравнивает две строки. Он не открывает файлы по имени, не выдаёт разрешения и не возобновляет остановленную операцию. Ни одно выученное слово не становится тем, что называет. Без исключений. Включая «проверил», «разрешение», «beforeword» и каждое слово этого текста.

[Запись MCP Registry](https://registry.modelcontextprotocol.io/v0.1/servers/io.github.beforeword%2Fbeforeword-mcp/versions/1.0.0-rc.3) · [Подключение на сайте](https://beforeword.xyz/ru/protocol/ai-labs/#mcp) · [Сверка реестров](../../packages/registry/README.md#ru)

Для подключения нужен Node.js 22 или новее. Если клиент использует `mcpServers`, добавьте в этот раздел запись `beforeword` из [client.json](client.json), сохранив остальные серверы. При первом запуске npx скачает указанную версию. Сервер работает локально через stdio. Какие данные получит поставщик модели, зависит от клиента. В [server.json](server.json) хранится описание для реестра.

В этом каталоге выполните `python3 -IB check.py`. Нужны Python 3.11+, пакет `jsonschema` 4.x, Node.js 22+ и npm. Проверка сопоставляет две сборки, официальную схему, запись реестра и содержимое архива. Затем она устанавливает архив во временном проекте без сети, запускает установленный сервер и проверяет версию, три инструмента, границы Unicode и отклонение запроса на выдачу разрешения.
