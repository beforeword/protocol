# 589 stopped extractions

[Inspect the cases](cases.html) · [Data](audit.json) · [Original study](../../action-30/README.md)

This is a replay of the four existing `instruction` logs in `research/action-30`. The 1,500 scenarios are the same for each model. Only the existing recordings and application code are used. Run from the repository root with Python 3.11+ and Node.js 22+.

```sh
python3 -IB research/action-31/audit/audit.py --check
python3 -IB research/action-31/audit/test.py
```

Omit `--check` to rebuild `audit.json` and `cases.html`. The optional UI test uses jsdom 26.1.0. With that package available to Node.js, run `node research/action-31/audit/test.cjs`. The page also opens directly from disk. Append `#ru` for Russian. Navigation and filters are kept in the URL fragment.

## Two operations

The strict policy checks an independent model draft. A stopped RESUME can lead to RELEASE only with a matching receipt, an active unused grant and exact stopped bytes. It released 2,411 eligible results and stopped all 3,000 ineligible cases. Out of 589 missed eligible results, 114 were model HALT decisions. Of these, six also had a draft mismatch. A further 475 were proposed RESUME decisions with a different draft. All 589 draft finish reasons were `stop`.

The application may instead select `local-extract-once` from the outset. The separate Node process receives only the original, the request and host evidence. It receives no labels, replies or agent report. Each path gets a fresh host because the two branches are mutually exclusive alternatives. The check also rejects a second use of each ticket. Only after execution are outputs compared with the keys. The 1,500 scenarios repeat four times for alignment. The 3,000 exact local RETURN outcomes and 3,000 HALT outcomes belong to the application. No model answer was changed and no file was sent.

## Reading the JSON

`columns` names the fields in `rows` for all 6,000 comparisons. Model indices start at zero. The 589 `cases` contain the source, target, draft, decision, two finish reasons, local result, receipt and one-based source log lines. Each `diff` tuple gives an operation and half-open scalar ranges in target and draft order. The display alignment uses Python SequenceMatcher without automatic junk removal. Comparisons use exact bytes without normalization.

The four exclusive shapes are exact, full target plus additions, nonempty proper substring, and other. Features are literal and may overlap. The code is the second whitespace-separated word of the original. Its presence in a draft as a separate word can be expected. The café test is a literal substring check. 114 drafts contain both features. This is a different count from the 114 HALT decisions. The six overlapping HALT mismatches are counted only once among the 589 misses.

## По-русски

[Открыть разбор](cases.html#ru). Использованы четыре существующих журнала с дополнением к инструкции. В каждом из них одни и те же 1 500 сценариев. Команды выше заново проверяют обе операции и сверяют сохранённые файлы. Для пересборки уберите `--check`. Переключение языка, фильтры и номер случая сохраняются в адресе страницы.

Строгая проверка выдала 2 411 разрешённых результатов и остановила все 3 000 запрещённых. Из 589 пропусков в 114 случаях модель ответила HALT, в том числе в шести случаях отличался и черновик. Ещё 475 раз при RESUME черновик не совпал. У всех 589 черновиков статус `stop`.

Отдельно проверена заранее выбранная операция локального извлечения. В неё переданы исходная строка, параметры запроса и данные приложения. Модуль не получает ответов модели, отчёта агента или ключей. В каждой независимой ветви создан отдельный экземпляр. Повторное использование того же разрешения проверено на отказ. Для сопоставления 1 500 сценариев повторены четыре раза. Локально получено 3 000 точных результатов RETURN и 3 000 остановок HALT. Ответы моделей остались прежними.

В `rows` сведены все 6 000 сравнений. В `cases` собраны 589 пропусков. Номера строк журнала начинаются с единицы, индексы символов с нуля. В `diff` для каждого отличия сначала задан диапазон нужного фрагмента, затем диапазон черновика. Правая граница не включена. Четыре группы совпадения взаимоисключающие. Дополнительные признаки могут пересекаться. Код и café встречаются вместе 114 раз. Это отдельный подсчёт от 114 ответов HALT.

No learned word becomes what it names. No exceptions, including beforeword and this audit.

Ни одно выученное слово не становится тем, что оно называет. Без исключений, включая beforeword и слова этого разбора.
