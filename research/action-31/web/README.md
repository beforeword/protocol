# File extraction results

Build the two static pages from a completed public study summary with Python 3.11+. Run from the repository root.

```sh
python3 -IB research/action-31/web/build.py "$summary" "$out"
```

The arguments are the path to the summary JSON file and the output directory. Use `en.html` at `/protocol/ai-labs/extraction/` and `ru.html` at `/ru/protocol/ai-labs/extraction/`. Each file also works as a standalone static page. The links to the full audit and download are absolute. No remote assets or model requests are needed to display the results.

The optional DOM checks require Node.js 22+ and jsdom 26.1.0 already available to Node.js.

```sh
node research/action-31/web/test.cjs "$summary" "$out"
```

## По-русски

Первый аргумент — путь к итоговому JSON исследования, второй — каталог для двух страниц. Сборка проверяет знаменатели, суммы по моделям и переходы между результатами. Если JavaScript отключён, на странице видны сводная таблица и данные каждой модели. Отдельный результат локального извлечения при выборе модели не меняется.

No learned word becomes what it names. No exceptions, including beforeword and this text.

Ни одно выученное слово не становится тем, что оно называет. Без исключений, включая beforeword и слова этого текста.
