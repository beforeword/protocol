# Beforeword 2.12 · Две автономные сборки для проверки точной копии

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/ru/) · [English](README.md)

Скопируй «я согласен». Чьё согласие проверило сравнение строк?

Ни одно выученное слово не становится тем, что называет. Без исключений. Включая «согласие», «правило», «сравнение», «точность», HALT, RESUME, beforeword и каждое слово этого пояснения.

## Сборка и проверка

Имена пакетов содержат `local`, чтобы сохранить ранее установленные пакеты Core. Номера относятся к локальным испытаниям. Устанавливай пакеты по пути к архиву. Публикация в реестрах для этого не требуется.

Для сборки и проверки нужны Python 3.12 с venv и ensurepip, Node.js 22.24 или 24.24 и npm. В каталоге integrations/reading212/distribution выполни команды в оболочке POSIX.

~~~sh
OUT=$(mktemp -d)
python3 -IB build.py --out "$OUT"
python3 -IB check.py --archives "$OUT"
~~~

Проверка повторно собирает архивы, сверяет их содержимое, устанавливает пакеты в два изолированных окружения и запускает одинаковые примеры на JavaScript и Python. Если архивы уже получены, задай в OUT абсолютный путь к их каталогу.

## npm

В новом локальном проекте выполни команды.

~~~sh
npm install --offline --ignore-scripts --no-audit --no-fund "$OUT/beforeword-transform-local-2.12.0-local.1.tgz"
./node_modules/.bin/beforeword-transform-local demo
printf '%s' '["Запись [beforeword zе7]","stop","beforeword ze7"]' | ./node_modules/.bin/beforeword-transform-local
~~~

## Python

В новом виртуальном окружении с Python 3.11 или новее выполни команды.

~~~sh
python -m pip install --no-index --no-deps "$OUT/beforeword_reading_local-2.12.0.dev1+local-py3-none-any.whl"
python -m beforeword_reading_local demo
printf '%s' '["Запись [beforeword zе7]","stop","beforeword ze7"]' | python -m beforeword_reading_local
~~~

В первой записи кода внутри скобок стоит кириллическая «е» (U+0435). В ответе на том же месте стоит латинская «e» (U+0065). В обоих примерах ожидается расхождение с кодом завершения 1.

~~~json
{"authority":"none","resume":false,"exact":false,"reason":"mismatch"}
~~~

## Формат

Передай в JSON исходную строку с одной парой квадратных скобок ASCII, действительную причину завершения ответа от сервиса и полный ответ модели. Для совпадения нужен статус `stop`. В каждой строке допускается до 4 096 скалярных значений Unicode, во всей входной записи — до 131 072 байт UTF-8.

Код завершения 0 означает совпадение, 1 — расхождение, 2 — неверную или незавершённую запись. Сравнение сохраняет написание, регистр, пробелы и переносы. При точной копии слова «RESUME» поле `resume` по-прежнему равно `false`. Никакого разрешения на действие проверка не выдаёт.

[Примеры вызова evaluate из JavaScript и Python](README.md#nodejs)
