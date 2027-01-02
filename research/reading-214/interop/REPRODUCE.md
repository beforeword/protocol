# beforeword 2.14 · External run / Внешняя проверка

[English](README.md) · [Русский](README.ru.md) · [GitHub Issues](https://github.com/beforeword/protocol/issues/new)

Please distinguish a rerun of the two supplied programs from a separately written implementation. Include only public vector IDs and public data. The response hash in [report.json](report.json) covers the entire compact UTF-8 array from `--emit`, including its final LF. Different JSON spelling can change that hash even when decoded results match. Use `--verify` to compare values.

Укажите, запускались ли предоставленные программы или отдельно написанная реализация. Приводите только открытые данные и номера открытых примеров. В [отчёте](report.json) хеш ответов рассчитан для всего компактного массива UTF-8 из `--emit`, включая завершающий LF. Другая запись JSON может изменить хеш при совпадении декодированных результатов. Для сравнения значений используйте `--verify`.

| Record / Данные | Your run / Ваш запуск |
|---|---|
| Date, UTC / Дата по UTC | |
| Implementation and revision / Реализация и ревизия | |
| Author or team, optional / Автор или команда, по желанию | |
| Operating system and runtime / ОС и среда выполнения | |
| Public vectors SHA-256 / SHA-256 открытых примеров | |
| Commands and exit codes / Команды и коды выхода | |
| Run scope / Объём проверки | |
| Matches, differences, missing / Совпадения, расхождения, пропуски | |
| First differing public ID / Первый расходящийся открытый пример | |
| Expected and received fields / Ожидаемые и полученные поля | |
| Known input conversion / Известные изменения при передаче | |
| Public code or report URL, optional / Ссылка на открытый код или отчёт, по желанию | |
