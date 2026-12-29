# beforeword · In-browser reading

[Try it](https://beforeword.xyz/protocol/#try) · [Проверить](https://beforeword.xyz/ru/protocol/#try)

Build from the two original 2.9 protocol pages before the interactive block was added, or import build.py with the input and output directories as arguments and call markup, code and build. The private closure creates its own frozen operation parameters. The input is never interpreted as a command. This differs from the Node.js entry point which accepts host objects. Browser text areas normalize line endings. The file option retains the exact UTF-8 input, including CRLF and a leading BOM. The status of an external reply is reported by the person using the page.

Для проверки уже опубликованной страницы скачай обе языковые версии в каталог с подкаталогами protocol и ru/protocol. Команда проверки принимает путь к этому каталогу. Для теста нужен jsdom и файл групп из этого репозитория. В тесте используются те же 250 оригиналов и шесть веток для каждого. Песочница работает в браузере без установки пакетов. Введённый текст обрабатывается на странице.

~~~sh
node integrations/browser/check.cjs ./public
~~~

## Package installation

[English](https://beforeword.xyz/protocol/#install29) · [Русский](https://beforeword.xyz/ru/protocol/#install29)

The installation section is separate from the reader. The four packages are visible without JavaScript. With scripting enabled, use the arrow keys, Home and End to switch tabs. The copy button writes only the displayed commands, separated by one line feed. If clipboard access fails, it selects the commands for manual copying.

Раздел установки работает и без JavaScript. Клавиши со стрелками, Home и End переключают вкладки при включённых скриптах. Кнопка копирует две команды с одним переносом строки. Если браузер не даёт записать текст в буфер, команды можно скопировать вручную.

~~~sh
python3 -IB integrations/browser/install/render.py --lang en
python3 -IB integrations/browser/install/render.py --lang ru
python3 -IB integrations/browser/install/render.py --check ./public
~~~
