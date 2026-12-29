# Check npm and the MCP Registry · 1.0.0-rc.3

[Русский](#ru) · [Package build](../RELEASE.md) · [Server descriptor](../../mcp/registry-preview/server.json) · [Public MCP record](https://registry.modelcontextprotocol.io/v0.1/servers/io.github.beforeword%2Fbeforeword-mcp/versions/1.0.0-rc.3)

Run from the repository root on macOS or Linux with Node.js 22 or 24 and npm. The verifier uses Node built-ins. No registry login or project installation is needed. Only `--public` enables network requests.

### Public check from a clean checkout

~~~sh
node integrations/packages/registry/check.mjs --public
~~~

The command downloads the exact release of `beforeword`, `beforeword-mcp` and `beforeword-transform`. It verifies the npm names, versions, tarball URLs, registry SHA-512 integrity and SHA-256 values pinned in [check.mjs](check.mjs). It compares the full `server` object returned by the MCP Registry with the checked-in descriptor. Registry metadata outside that object is excluded.

The verifier then installs all three exact versions from npm in an empty temporary directory with lifecycle scripts disabled. It uses an isolated cache and configuration, verifies the new lockfile and installed manifests, and runs [the consumer checks](probe.mjs). The temporary project is removed at the end.

### Check local archives, then compare public bytes

To build from source, use Python 3.11+ and an empty output directory. With existing archives, set `out` to their directory and skip the build.

~~~sh
out=$(mktemp -d)
python3 -IB integrations/packages/release.py --out "$out"
node integrations/packages/registry/check.mjs --dist="$out"
~~~

The command above works offline. It checks the three local tarballs against the SHA-256 pins, validates the local server name, package, version and stdio transport, then installs and tests those files. To compare the full public tarballs byte for byte against the same files, run the following command.

~~~sh
node integrations/packages/registry/check.mjs --public --dist="$out"
~~~

### Read the report

Exit zero with `ok: true` means all requested checks passed. `comparedBytes` is true only in the combined mode. `server.publicMatch` is null offline. Any mismatch stops the check. The CLI never falls back to a different version.

Both MCP entry points receive identical stdio requests. The probe checks three tools, rejection of an unknown grant, UTF-8 including a BOM, CRLF, emoji and a combining mark, and rejection of malformed bytes. It passes the recorded text through the transform package, compares both WebAssembly exports with CLI output, and tests changed input and repeated use. These checks establish agreement on the included examples. They do not establish behavior for all inputs or endorse a provider.

<a id="ru"></a>
## Проверка npm и реестра MCP

Запуск из корня репозитория на macOS или Linux с Node.js 22 или 24 и npm. Утилита использует стандартные модули Node.js. Вход в учётную запись не требуется. Сеть включается только флагом `--public`.

~~~sh
node integrations/packages/registry/check.mjs --public
~~~

Эта команда работает с чистой копией репозитория. Она сверяет имена и версии трёх пакетов, адреса архивов, контрольные суммы SHA-512 из npm и SHA-256 из [check.mjs](check.mjs). В ответе реестра MCP весь объект `server` должен совпасть с [server.json](../../mcp/registry-preview/server.json). Внешние служебные поля реестра в сравнение не входят.

Для запуска без сети укажите каталог с тремя архивами `.tgz`. Если их ещё нет, первые две строки создадут их с помощью Python 3.11 или новее.

~~~sh
out=$(mktemp -d)
python3 -IB integrations/packages/release.py --out "$out"
node integrations/packages/registry/check.mjs --dist="$out"
~~~

Для дополнительного побайтового сравнения с опубликованными архивами выполните следующую команду.

~~~sh
node integrations/packages/registry/check.mjs --public --dist="$out"
~~~

Установка выполняется во временном проекте с отдельными настройками и кэшем, без запуска установочных скриптов. Сверяются файл фиксации зависимостей и манифесты. Проверяются CLI, два способа запуска MCP по stdio, три инструмента, отклонение неизвестной команды, UTF-8 и смещения символов. Записанный текст проходит через пакет преобразований. Оба экспорта WebAssembly сопоставляются с выводом CLI. Отдельно проверяется блокировка изменённого ввода и повторного действия. Временный проект удаляется.

Код выхода 0 и `ok: true` означают, что выбранные проверки пройдены. Поле `comparedBytes` равно true только при совместном использовании двух параметров. Без сети `server.publicMatch` равно null. При расхождении другая версия не подставляется. Результат относится к проверенным примерам.
