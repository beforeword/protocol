# Record map reproduction report · Отчёт о воспроизведении карт

[Challenge](CHALLENGE.md) · [Задание](CHALLENGE.ru.md) · [Draft 00](draft-shebetov-beforeword-protocol-00.xml) · [SHA-256](lab/SHA256SUMS)

Copy this form for one implementation revision. Leave unknown fields marked “unknown”. Zero means a measured count. The empty form records no result. Include only synthetic or public examples suitable for sharing.

Скопируйте форму для одной версии реализации. Для неизвестных значений укажите «неизвестно». Ноль означает измеренное количество. Пустая форма не содержит результата. Используйте только синтетические или общедоступные примеры, пригодные для передачи.

## Environment · Условия

| Field · Поле | Value · Значение |
|---|---|
| Run date and time zone · Дата и часовой пояс | … |
| Implementation, revision and language · Реализация, версия и язык | … |
| Source or executable SHA-256 before comparison · SHA-256 исходников или программы до сравнения | … |
| Host OS, architecture, runtime, compiler, Unicode library versions · ОС, архитектура, среда, компилятор, версии библиотек Unicode | … |
| Draft filename, revision and SHA-256 · Имя, редакция и SHA-256 проекта | … |
| Input and expected file SHA-256 · SHA-256 входного файла и ожидаемых результатов | … |
| Project code reused and when labels were viewed · Использованный код проекта и момент доступа к ответам | … |
| Build, run A and fresh-process run B commands · Команды сборки, запуска A и запуска B в новом процессе | … |
| A and B exit codes, row counts and output hashes · Коды завершения, числа строк и контрольные суммы A и B | … |
| Comparator and version, command or manual procedure · Версия и команда сверки либо порядок ручной проверки | … |

## Results · Результаты

In each cell enter four counts in order — matched, different, unreadable, unrun. Their sum must equal the group size. Report surplus rows separately. Two equivalent JSON streams may have different byte hashes. If a process stopped early, report the last complete row.

В каждой ячейке укажите четыре числа по порядку — совпало, отличается, не разобрано, не выполнено. Сумма равна размеру группы. Дополнительные строки запишите отдельно. При равенстве значений JSON контрольные суммы байтов могут различаться. При досрочной остановке укажите последнюю полную строку.

| Group · Группа | Size · Размер | Run A · Прогон A | Run B · Прогон B |
|---|---:|---|---|
| map | 39 | … / … / … / … | … / … / … / … |
| utf16 | 11 | … / … / … / … | … / … / … / … |
| span | 45 | … / … / … / … | … / … / … / … |
| boundary | 45 | … / … / … / … | … / … / … / … |
| validate | 84 | … / … / … / … | … / … / … / … |
| identity | 6 | … / … / … / … | … / … / … / … |
| Total · Итого | 230 | … / … / … / … | … / … / … / … |

- Extra or missing IDs and first disagreement between A and B · Лишние или пропущенные ID и первое расхождение между A и B — …
- First failing ID, XML section, exact input, expected and observed fields · Первый проблемный ID, раздел XML, точный вход, ожидаемые и полученные поля — …
- Smallest reproducing byte string or map and command · Минимальная последовательность байтов или карта и команда для повтора — …
- New case outside the 230 rows, hand calculation and observed result · Дополнительный случай вне 230 строк, ручной расчёт и результат — …
- Limits, deviations, unresolved ambiguity and next revision if any · Ограничения, отклонения, неясности и следующая редакция при наличии — …
- Conclusion limited to these runs · Вывод в пределах этих прогонов — …

Keep [session tests](../interop/README.md) separate. A report can document partial coverage or disagreement without certifying an implementation. No contact details, signatures or submission are required.

Результаты [проверки сеансов](../interop/README.ru.md) указывайте отдельно. Допустим отчёт о частичном охвате или расхождении без сертификации реализации. Контакты, подписи и подача заявки не требуются.
