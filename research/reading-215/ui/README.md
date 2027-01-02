# beforeword 2.15 · reader

Kirill Shebetov · [English](https://beforeword.xyz/benchmark/reader/) · [Русский](https://beforeword.xyz/ru/benchmark/reader/)

The browser displays the supplied lines and lets a visitor pick text for another request. The built-in examples are archived replies. The editable prompt is for manual use with any model. No model, analytics or remote storage is connected to these pages.

Слова в вопросе, ответе и записях можно выбирать нажатием или выделением. Встроенные примеры взяты из сохранённых ответов. Запрос можно вручную скопировать для любой модели. На этих страницах нет подключения к моделям, аналитике или удалённому хранилищу.

## Build / Сборка

Run from this directory with Python 3.12 and Node.js 24. No package installation. The default inputs are `../lang/strings.json` and, when present, `../data/chains.json`. The program writes `www/`. Alternate locations can be passed through `--lang`, `--series` and `--out`.

Из этой папки выполните следующие команды. При сборке во внешней папке укажите пути к переводам, опубликованным цепочкам и выходному каталогу. Шрифт, эмблема и архивный пример входят в assets.json. Весов моделей в сборке нет.

~~~sh
python3 -B build.py
python3 -B test.py
node test.mjs
~~~

## History / История

A saved history contains the selected turn index and committed steps with Unicode strings. Where available, the source position identifies a preceding turn, field and half-open UTF-16 range. JSON imports and links are untrusted local inputs. Neither carries proof of authorship. Copies retain the exact decoded strings. Changes already made by a browser, keyboard, clipboard or another program before receipt cannot be reversed here.

При сохранении учитываются добавленные записи и выбранный номер хода. Если фрагмент взят из предыдущей записи, её индекс, поле и полуоткрытый диапазон в UTF-16 сохраняются вместе с ним. Файл или ссылка не удостоверяют происхождение текста. После получения сохраняются точные декодированные строки. Преобразования, которые уже выполнили клавиатура, браузер, буфер обмена или иная программа, по ним восстановить нельзя.

- 2,000 steps · 4 MiB compact JSON · 65,536 UTF-16 units per field.
- Links include all saved steps in a URL fragment after explicit confirmation. Up to 7,800 characters in the URL. No encryption. For longer histories use the local JSON file.
- Drafts are excluded. Storage in this tab ends at reload. Only the theme is kept in session storage.
- Archived examples are addressable as `#example-1-1` for the first 2.14 turn or `#example-2-100` where the first 2.15 series has 100 positions. Interrupted or unavailable positions remain visible.

До 2 000 ходов и 4 МиБ в компактной записи JSON. Поле вмещает до 65 536 единиц UTF-16. После явного подтверждения все добавленные записи входят во фрагмент ссылки. Ссылка до 7 800 символов. Текст в ней не зашифрован. Длинные истории сохраняются в файл JSON. Черновики остаются за пределами выгрузки. При перезагрузке записи в этой вкладке сбрасываются. Сохраняется только тема оформления.

Ссылка `#example-1-1` открывает первый ход 2.14, а `#example-2-100` открывает сотую позицию первой серии 2.15 при её наличии. Оборванные и пропущенные позиции сохраняют свои номера.
