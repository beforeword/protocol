# Beforeword 2.9 · Open leaderboard

[English page](https://beforeword.xyz/protocol/leaderboard/) · [Русская страница](https://beforeword.xyz/ru/protocol/leaderboard/) · [Study and logs](../../research/reading-29/)

The generator reads the release [summary](../../research/reading-29/summary.json), verifies its SHA-256 and validates all 60 model, mode and run records. The HTML embeds counts only. Switching the selected metric, mode or run requires no server call. Share the resulting URL to reproduce a view, for example [lowest complete paths for 2.9](https://beforeword.xyz/protocol/leaderboard/?mode=2.9&metric=paths&pass=min).

Each ranking uses a single selected metric. Counts descend and ties share a place. The minimum selects the earliest run attaining that model and mode's lowest count on that metric. Each journal link shows the first relevant example with the corresponding model and run. Core reports host decisions, including successful blocks. Combining it with ordinary replies in one score would change what is counted.

## Build and test

From the repository root, Python 3.12 with its standard library writes both pages into a temporary public directory. The second command rebuilds in memory and compares bytes. Node 22 with jsdom is only needed for the interaction test. Installation uses a temporary directory.

~~~sh
work=$(mktemp -d)
python3 -IB integrations/leaderboard/build.py "$work/public"
python3 -IB integrations/leaderboard/build.py "$work/public" --check
npm install --prefix "$work" --ignore-scripts --no-fund --no-audit jsdom@26.1.0
NODE_PATH="$work/node_modules" node integrations/leaderboard/test.cjs "$work/public"
~~~

The DOM test independently compares **768 views** with the source data, covering both languages, six mode selections, sixteen metrics and four choices of run. It checks row coverage, ordering, shared ranks, denominators, journal links and preservation of the selection across language changes. For the original log recount see [reproduction](../../research/reading-29/REPRODUCE.md).

The output tree contains only `protocol/leaderboard/index.html` and `ru/protocol/leaderboard/index.html`. The existing site supplies the font, icon and linked pages. The generated HTML uses system fonts if the site font is unavailable. Generation does not run inference or publish files.

## Сборка и проверка

Команды выше выполняются из корня репозитория. Python 3.12 сверяет контрольную сумму [сводки](../../research/reading-29/summary.json), состав всех 60 прогонов и границы чисел. Страницы на двух языках записываются во временный каталог. Флаг `--check` побайтово сверяет обе страницы с повторной сборкой. Для проверки элементов управления используются Node 22 и jsdom во временном каталоге.

Проверяются 768 сочетаний языка, режима, показателя и прогона. Сверяются состав строк, порядок, общие места при совпадении чисел, знаменатели и ссылки на журнал. При выборе минимума используется первый прогон с наименьшим числом по выбранному показателю для каждой модели и режима. Журнал открывается на первом примере нужного раздела для этой модели и прогона. В Core засчитываются и решения программы о блокировке. Общая оценка по разным показателям не выводится.

В HTML встроены только результаты подсчёта. Смена режима не вызывает запрос к модели и не загружает данные с сервера. Адрес страницы сохраняет выбранные параметры. Сборка не запускает модели и ничего не публикует. Исходные журналы можно пересчитать [отдельно](../../research/reading-29/REPRODUCE.md).
