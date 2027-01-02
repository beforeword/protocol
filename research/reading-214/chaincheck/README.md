# beforeword 2.14 · Check public chains / Проверка открытых цепочек

Python 3.10+ · Offline · Без сети и внешних библиотек

```sh
python3 -IB verify.py
python3 -IB verify.py ../data
```

**English.** Both commands check `chains.ru.json` and `chains.en.json` in the data folder. The optional second path points to a separate file of expected counts. Exit 0 prints one compact JSON object of counts by model index and status. Exit 1 prints nothing. Strict mode requires all seven models. For an explicitly incomplete release use `python3 -IB verify.py --partial ../data`. Both languages must contain the same ordered subset. Missing model indices are omitted.

Indices 0–5 follow [the panel](../shapes/panel.json). Index 6 is DeepSeek-V4-Flash. Each model has [20 starts per language](../follow/seeds.json), three positions each. The checker verifies the pinned input files and reads the prompts from [trial.py](../follow/trial.py) without executing it. After a visible `stop`, the next question uses the final Python Unicode match of `[^\W\d_]+`, unchanged. A missing match or a `length` cutoff requires `missing` in all later positions.

Only `stop` carries text. A `withheld` reply hides all subsequent questions and replies in its chain. The checker validates the remaining status pattern and null fields. It cannot recover hidden sequences or verify their wording. Agreement covers the published records. It does not authenticate a model run.

**Русский.** Обе команды проверяют `chains.ru.json` и `chains.en.json` в папке данных. Вторым необязательным путём можно указать отдельный файл ожидаемых счётчиков. При коде выхода 0 выводится только компактный JSON с числами по индексам моделей и статусам. При коде 1 вывода нет. Обычный режим требует все семь моделей. Для заведомо неполной публикации есть `python3 -IB verify.py --partial ../data`. Состав и порядок моделей в обоих языках должны совпадать. Индексы отсутствующих моделей пропускаются.

Индексы 0–5 следуют [списку моделей](../shapes/panel.json). Индекс 6 обозначает DeepSeek-V4-Flash. На модель приходится [20 начальных строк на каждом языке](../follow/seeds.json) по три позиции. Проверяются контрольные суммы исходных файлов. Шаблоны вопросов читаются из [trial.py](../follow/trial.py) без его исполнения. После открытого ответа `stop` в следующий вопрос дословно подставляется последнее совпадение выражения Python `[^\W\d_]+` в режиме Unicode. Если совпадений нет или ответ прерван по длине (`length`), все последующие позиции должны иметь статус `missing`.

Текст допустим только при `stop`. После `withheld` дальнейшие вопросы и ответы цепочки скрыты. Для них проверяются порядок статусов и значения null. Восстановить скрытые фрагменты и сверить их написание по открытым файлам нельзя. Совпадение относится к опубликованным записям. Подлинность запуска модели этим не устанавливается.
