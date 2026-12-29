# Verify beforeword-transform 1.0.0-rc.4

[По-русски](#ru) · [Package build](../packages/README.md) · [Public scenarios](../../../research/action-30/) · [Audit](../../../research/action-31/audit/) · [Interoperability cases](../../interop/)

[npm release](https://www.npmjs.com/package/beforeword-transform/v/1.0.0-rc.4) · [Verified registry installs](verified.jsonl) · [Consumer results](consumer.jsonl) · [Install without a version pin](latest.jsonl)

Install in an empty project with Node.js 22 or 24.

```sh
npm install --save-exact --ignore-scripts beforeword-transform@1.0.0-rc.4
node --input-type=module -e "import { PROTOCOL } from 'beforeword-transform'; console.log(PROTOCOL)"
```

Expect `beforeword/1.0` for the record format. The library version is `1.0.0-rc.4`. The [model-dependent hosts](../../decision/) are separate research components.

Use a checkout with Python 3.11+, Node.js 22 or 24, a compatible npm and TypeScript. The commands assume a POSIX shell and `node`, `npm` and `tsc` on PATH. Pass `--npm /path/to/npm-cli.js` and `--tsc /path/to/typescript/bin/tsc` for explicit JavaScript entry points. Repeat `--node /path/to/node` for more than one runtime.

Run from the repository root. The first two commands build the reference archive outside the repository. Skip the build if you already have the archive.

```sh
out=$(mktemp -d)
python3 -IB integrations/host-extract/packages/build.py --out "$out"
archive="$out/beforeword-transform-1.0.0-rc.4.tgz"
check=integrations/host-extract/registry-check/check.py
python3 -IB "$check" "$archive"
python3 -IB "$check" "$archive" --public
```

The default run uses `npm install --offline`. The explicit `--public` run requests version metadata and the raw tarball from `https://registry.npmjs.org/`. It compares the bytes against the local archive and checks the SHA-512 integrity field before running `npm install --save-exact beforeword-transform@1.0.0-rc.4` in a fresh directory. It checks the resolved registry URL, lockfile integrity and every installed file. Missing or different artifacts fail the check. Neither mode publishes anything.

Each runtime gets its own temporary home, blank npm configuration files and empty cache. Install scripts, funding prompts, audits and update notifications are disabled. Subprocesses receive an explicit environment without inherited authentication or Node preload settings. The temporary consumer is removed on exit. Each successful run prints one JSON object per runtime. The offline value of `registry_bytes_matched` is `null`.

The pinned archive is 19,130 bytes. Its SHA-256 is `401decd3720837639d96011272f6c9ad69a0a175aefbb3e6853f26e1a890b3f0`.

## What passes

- All five package entry points load from the installed package. Strict TypeScript checks include rejected arguments and an opaque ticket. The three README examples and all 15 host tests run against the installation.
- The native reader and WebAssembly each match 1,706 public sessions and 8,068 steps. The existing verifier checks order, result types and values.
- On the 1,500 archived public paths, the host returns 750 exact fragments and stops 750 denied operations. A separate replay covers all 589 previously missed model–path observations, including 114 HALT replies and 475 RESUME replies with a different draft. These 589 rows refer to 470 distinct public paths.
- Every attempt uses a fresh host. The application selects local extraction up front. Its only inputs are the source, request and host evidence. Expected answers stay with the checker. Another 211 observations from revision 2 refer to 197 distinct paths. All 2,300 second attempts with the same ticket must stop. The separate replay leaves recorded model replies and scores unchanged.

<a id="ru"></a>

## Проверка установленного пакета

Команды выше запускаются из корня репозитория. По умолчанию проверка работает без сети. С флагом `--public` она сопоставляет метаданные и байты архива из официального npm с локальной сборкой, устанавливает закреплённую версию из реестра и проверяет все файлы. Каждый запуск использует отдельные временные каталог, кэш и пустые файлы настроек npm. Скрипты установки отключены. Команд публикации нет.

Проверяются пять точек входа, типы, три примера и 15 тестов локального извлечения. Для JavaScript и WebAssembly отдельно сверяются 1 706 сеансов и 8 068 шагов. На 1 500 открытых сценариях ожидаются 750 точных фрагментов и 750 остановок. Ещё 589 строк прежнего аудита относятся к 470 разным сценариям. Каждый раз приложение заранее выбирает локальную операцию и получает только исходную строку, запрос и сведения для проверки разрешения. Ещё 211 наблюдений из второй редакции относятся к 197 разным сценариям. Все 2 300 повторных попыток с тем же билетом должны остановиться. Оценки моделей при этом остаются прежними.
