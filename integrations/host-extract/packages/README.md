# Local extraction packages · rc.4

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · [Host contract](../README.md) · [По-русски](../README.ru.md)

Build from the checkout root with Python 3.11+. Choose a new directory outside the checkout. The builder reuses the [rc.3 packaging sources](../../packages/) in memory. It writes three archives, preserves the earlier builds and does not publish anything. The standalone npm CLI and MCP releases keep their existing versions. The Python package retains its six-path command-line demo.

```sh
OUT=$(mktemp -d)
python3 -IB integrations/host-extract/packages/build.py --out "$OUT"
python3 -IB integrations/host-extract/packages/check.py --archives "$OUT" --wheelhouse "$WHEELS" --tsc "$TSC"
```

Set `WHEELS` to a directory containing a compatible Wasmtime 51.0.0 wheel. Set `TSC` to the TypeScript executable or omit the `--tsc` option. Tests require npm, Node 22+, Python with venv and pip, SQLite 3.37+ and a local POSIX filesystem. The checker uses fresh isolated installations and offline resolution. It compares the rebuilt archives byte for byte, builds the wheel from the sdist, checks license notices, runs the README examples and host tests including replay, cancellation and concurrency, then checks 1,706 [WebAssembly interoperability rows](../../interop/) in Node and each Python installation. These rows exercise the low-level WebAssembly adapter. The separate host suites exercise authorization and receipt checks.

## Install local files

Use an empty npm project and an active Python virtual environment. `OUT` and `WHEELS` should be absolute paths.

```sh
npm install --offline --ignore-scripts --no-audit --no-fund "$OUT/beforeword-transform-1.0.0-rc.4.tgz"
python3 -m pip install --no-index --find-links "$OUT" --find-links "$WHEELS" 'beforeword-reading[host]==1.0.0rc4'
```

[Node example](node.md) · [Python example](python.md). In TypeScript import `Receipt` and `Evidence` with `import type` from `beforeword-transform/host`. Annotate the example variables as `const receipt: Receipt` and `const evidence: Evidence` to preserve literal and tuple types. Python users who only need the native reader may omit `[host]`. Both `[host]` and `[wasm]` select the same dependency. The Wasmtime runtime is installed separately. The packages include the same pinned WebAssembly binary.

## Сборка и проверка

Команды выше выполняются из корня проекта. `OUT` задаёт новый каталог за его пределами, `WHEELS` указывает на каталог с подходящим wheel Wasmtime 51.0.0. Параметр `--tsc` необязателен. Сборка не меняет исходники rc.3 и не обращается к реестрам. Для тестов нужны Node 22+, npm, Python 3.11+ с venv и pip, SQLite 3.37+ и локальная файловая система POSIX.

Проверка сравнивает две сборки и wheel из исходного архива, выполняет примеры после установки в чистые окружения, проверяет однократность, отмену и параллельные попытки. Каждая из трёх установок проходит отдельно 1 706 строк общего адаптера WebAssembly. Проверки полномочий и квитанций входят в отдельные тесты локального извлечения.

Выбор маршрута до генерации остаётся за доверенным приложением. Остановка модели или запрет оператора не разрешают переходить к локальному извлечению. Ни одно выученное слово не становится тем, что оно называет. Без исключений, включая beforeword и все слова этой страницы.
