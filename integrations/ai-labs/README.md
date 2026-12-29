# beforeword for AI labs

[English](https://beforeword.xyz/protocol/ai-labs/) · [Русский](https://beforeword.xyz/ru/protocol/ai-labs/) · [Study](../../research/action-30/) · [Control cases](../action-lab/)

Both language pages embed the local [WebAssembly module](../wasm/), its JavaScript adapter, 1,706 interoperability fixtures and the 40 practice cases. One changed byte outside the requested span stops extraction. The editable quote in the final experiment receives no authority, even if it names beforeword. Each change starts a fresh session. The two release attempts share one grant in that session. No examples contact a model.

## Rebuild and verify

Run from the repository root with Python 3.12 and Node.js 22. Only standard libraries are needed. The Python recount reads the locked inputs, the archived study bridge, raw logs and published summary. It uses the Python Core independently of the WebAssembly implementation.

~~~sh
out=$(mktemp -d)
python3 -IB research/action-30/check.py
python3 -IB integrations/ai-labs/build.py "$out" --require-study
python3 -IB integrations/ai-labs/build.py "$out" --require-study --check
node integrations/ai-labs/test.cjs "$out"
~~~

The generator writes the English and Russian pages and the portable demonstration at `protocol/ai-labs/beforeword-check.html`. During development, omitting `--require-study` allows a preview without a results table if the summary is absent. No substitute results are generated. The Node checks exercise the embedded module, altered bytes, quote and permission combinations, local JSONL inputs, scoring, localization hooks and the complete fixture suite. They do not test visual layout.

The small practice set has 20 pairs. Exported JSONL contains only the ID and prompt. Use the ID for joining and send only the prompt to the model. The answer key is public and remains in the page for local scoring. No selected file is uploaded. Raw replies and claim inputs can contain private text. Only share examples made for publication. For the strict Python scorer and optional evaluation frameworks see the [adapter instructions](../action-lab/adapters/README.md).

## Publishing checks

Use a separate staging directory. The optional `--base` argument takes a snapshot of the existing site root and updates the four installation cards from the bilingual templates and links each protocol page to the lab. Unknown installation sections fail the build. The existing files are never edited in place.

1. Check that the two source protocol pages still match the current site. Review the installation and navigation changes in both languages. Preserve the existing pages for rollback.
2. Stage the externally prepared `protocol/ai-labs/results.html` and `protocol/ai-labs/beforeword-lab.zip` alongside the generated files. Verify both before exposing navigation. Confirm the results page handles the Russian `#ru` fragment and the study links correspond to the same release.
3. Rebuild with `--require-study --check` and the same `--base`. Check every expected path and digest, reject unexpected changes and confirm the server allows the embedded WebAssembly module.
4. When publishing is authorized, place dependencies and both new language pages first. Update the two navigation links last. Verify the public bytes and language routes. If a check fails, restore the previous navigation and revert only the changed assets.

## По-русски

Две страницы используют локальный модуль WebAssembly, 1 706 примеров совместимости и отдельный набор из 20 пар. Один изменённый байт за скобками останавливает извлечение. В последнем опыте цитата не выдаёт разрешение, даже если в ней написано beforeword. Каждая правка начинает новый сеанс. Две попытки в нём используют одно разрешение.

Команды выше запускаются из корня репозитория с Python 3.12 и Node.js 22. Независимый подсчёт сверяет журналы и сводку с помощью Python Core. Сборка создаёт две страницы и автономный пример. При отсутствии сводки предварительная сборка без `--require-study` пропускает таблицу. Проверка в Node охватывает логику и встроенные примеры. Внешний вид требует отдельного просмотра.

Для собственной модели выгрузите 40 заданий. Код задания оставьте у себя, модели передайте только строку prompt. Публичные эталоны остаются на странице для локального подсчёта. Выбранные файлы не загружаются на сервер. [Проверка ответов и адаптеры](../action-lab/adapters/README.ru.md).

Перед публикацией соберите файлы в отдельной папке. Аргумент `--base` указывает на текущую копию сайта. Сверьте исходные страницы, сохраните их для возврата и проверьте ссылки и команды установки в обеих версиях. Журнал `results.html` и архив `beforeword-lab.zip` готовятся отдельно. Сначала проверьте их наличие, контрольные суммы и обе языковые версии. После разрешения на публикацию разместите материалы и страницы, затем обновите навигацию. При расхождении верните предыдущую навигацию и изменённые файлы.
