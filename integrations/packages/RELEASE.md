# Reproduce the npm and Python packages

Run these commands from the repository root using Python 3.11+ and Node.js 22+. Use an empty output directory outside the checkout. Building requires only the Python standard library. Existing different files are never overwritten.

```sh
out=$(mktemp -d)
python3 -IB integrations/packages/release.py --out "$out"
```

| Package | Local entry points |
| --- | --- |
| `beforeword@1.0.0-rc.3` | `beforeword demo`, `beforeword record`, `beforeword compare`, `beforeword mcp`, `beforeword wasm` and JavaScript imports |
| `beforeword-transform@1.0.0-rc.3` | Native record, transform and reading imports, plus `beforeword-transform/wasm` |
| `beforeword-mcp@1.0.0-rc.3` | Three read-only stdio tools. [Manifest and registry checks](../mcp/registry-preview/README.md) |
| `beforeword-reading==1.0.0rc3` | Native module and console script. Install `[wasm]` for `beforeword_reading.wasm` |

The [Python guide](README.md) and the README files inside the npm archives give working examples. The npm and Python packages use the native Core implementation from `1.0.0-rc.2` and the same [WebAssembly module](../wasm/beforeword.wasm). The MCP-only package has no WebAssembly entry point. Its manifest names the MCP Registry namespace. Building it does not publish the package or register the server.

[Verify the published npm packages and MCP Registry entry](registry/README.md) · [Connect a client](../mcp/registry-preview/README.md)

## Verify the installed archives

Use a disposable Python environment. Prepare the test dependencies once on a platform with a Wasmtime 51.0.0 wheel. This step can access the network.

```sh
wheels=$(mktemp -d)
python3 -m pip install jsonschema==4.26.0
python3 -m pip download --only-binary=:all: --dest "$wheels" wasmtime==51.0.0
```

Then run the offline checks. On macOS or Linux with npm on PATH these install all archives into temporary directories. To check TypeScript examples as well, add `--tsc /path/to/tsc` using TypeScript 5.9.3.

```sh
python3 -IB integrations/packages/release_check.py --archives "$out" --wheelhouse "$wheels"
```

The check rebuilds the five files, compares their bytes, verifies the MCP schema and stdio tools, installs both Python distributions without extras and then with Wasmtime, and runs the documentation examples. The CLI, both JavaScript imports and both Python installations independently replay [1,706 JSONL rows](../interop/README.md) with 8,068 steps. The fixture checks cover only those observations. Each WebAssembly request starts a fresh session. Only the trusted host constructs the steps.

No learned word becomes what it names. No exceptions. This includes “verified”, beforeword and every word on this page.

## Как собрать и проверить пакеты

Запустите первый блок из корня репозитория. В новом каталоге появятся три архива npm, колесо Python и архив исходников Python. Сборка выполняется локально стандартными средствами Python 3.11 и новее. Файлы с другим содержимым не перезаписываются.

Второй блок загружает зависимости для тестов. Используйте отдельное виртуальное окружение. Третий блок выполняет проверку без сети на macOS или Linux с Node.js 22 и новее и npm. Проверка сравнивает две сборки побайтно, запускает установленные команды и примеры, проверяет схему MCP и ответы сервера. Для каждого из пяти способов запуска WebAssembly сверяются 1 706 строк и 8 068 шагов. Результаты относятся к этим примерам. Шаги задаёт управляющая программа. Каждый вызов начинает отдельный сеанс.

Сборка и проверка не отправляют пакеты в реестры. В отдельном пакете `beforeword-mcp` доступны три операции чтения по stdio. Модуль WebAssembly входит в `beforeword`, `beforeword-transform` и `beforeword-reading`.

Ни одно выученное слово не становится тем, что оно называет. Без исключений, включая «проверено», beforeword и все слова этой страницы.
