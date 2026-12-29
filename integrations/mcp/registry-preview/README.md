# beforeword-mcp · 1.0.0-rc.3 candidate

[Русский](#ru) · [Registry entry](server.json) · [npm manifest](package-manifest.json) · [Package guide](PACKAGE.md)

This is a local candidate. Building or checking it does not publish a package, submit an entry, reserve a name or establish control of a namespace.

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

Only the MCP package is built. Its `package.json` comes from `package-manifest.json`. The runtime version is changed only in the archive. The 1.0.0-rc.2 files and CLI remain untouched. Use the archive for review. This directory itself is not the npm package.

## Before any submission

1. Verify control of the GitHub user namespace `io.github.beforeword` through the [Registry authentication process](https://modelcontextprotocol.io/registry/authentication). A public profile is insufficient.
2. Check the [exact proposed server name](https://registry.modelcontextprotocol.io/v0.1/servers/io.github.beforeword%2Fbeforeword-mcp/versions/latest) and the [npm version](https://registry.npmjs.org/beforeword-mcp/1.0.0-rc.3) again. An empty search or HTTP 404 does not reserve either. Review the public repository path and the latest schema.
3. The [Registry’s npm check](https://modelcontextprotocol.io/registry/package-types) requires the published package's `mcpName` to equal `server.json`'s `name`. The earlier npm artifact lacks this field. A [published npm name and version cannot be reused](https://docs.npmjs.com/cli/v11/commands/npm-publish/).
4. Public npm availability and [MCP Registry publication](https://modelcontextprotocol.io/registry/quickstart) are separate operations. Before a Registry submission, compare the npm download to the reviewed bytes. Local schema checks cannot establish public availability or Registry acceptance.

The [test fixture](schema/server.schema.json) is the unchanged official schema dated 2025-12-11. [Upstream license](schema/LICENSE) · [MCP Registry source](https://github.com/modelcontextprotocol/registry). Neither file enters the npm archive. The check pins the schema digest. Use `--schema FILE` to compare a separately obtained copy. Review changed schema bytes before updating the pin.

<a id="ru"></a>
## Русский

Это локальный кандидат. Пакет и запись в реестре проверяются отдельно. Сборка ничего не публикует, не резервирует имя и не подтверждает права на него.

В этом каталоге выполни `python3 -IB check.py`. Нужны Python 3.11+, пакет `jsonschema` 4.x, Node.js 22+ и npm. Проверка сопоставляет две сборки, официальную схему, запись реестра и содержимое архива. Затем она устанавливает архив во временном проекте без сети, запускает установленный сервер и проверяет версию, три инструмента, границы Unicode и отклонение запроса на выдачу разрешения.

Команда `python3 -IB build.py` собирает пакет в памяти. Параметр `--out` сохраняет архив в каталоге вне репозитория. Изменение версии сервера применяется только к содержимому нового архива. Версия 1.0.0-rc.2 остаётся без изменений.

Перед любой отправкой нужно заново проверить имя и версию, а также подтвердить права на пространство имён `io.github.beforeword`. Пустой поиск и ответ 404 не закрепляют имя. В опубликованном пакете поле `mcpName` должно точно совпасть с `name` в [server.json](server.json). Для регистрации потребуется отдельно сверить скачанный из npm архив с проверенной сборкой. Успешная локальная проверка не устанавливает ни публикацию в npm, ни включение в официальный MCP Registry.
