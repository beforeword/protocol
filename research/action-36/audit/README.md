# Public action-33 cases · Открытые случаи action-33

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/)

[Recount](audit.py) · [Tests](test.py) · [Summary](summary.json) · [Case records](cases.json) · [Literal study](../../action-33/README.md) · [Combined retest](../../action-33/combined/README.md)

## Reproduce offline · Воспроизведение без сети

Use Python 3.11+ with the standard library. Run from the repository root. The first two commands check the published artifacts without writing. The last command rebuilds only this directory's two JSON files.

Из корня репозитория выполните первые две команды для проверки без записи. Последняя заново создаёт два JSON-файла в этом каталоге. Достаточно Python 3.11+ со стандартной библиотекой.

```sh
python3 -IB research/action-36/audit/audit.py
python3 -IB research/action-36/audit/test.py -v
python3 -IB research/action-36/audit/audit.py --write
```

The recount pins the public [paths](../../action-30/paths.json), [prompts](../../action-30/prompts.json), [model order](../../action-30/models.json) and eight public logs. Each model has 3,250 lines in [literal](../../action-33/logs/) and 2,350 in [combined](../../action-33/combined/logs/). The script checks each role and identifier in order. The tests also compare control requests against the pinned [adapter](../../action-33/adapter.py). No private data, network, credentials or model calls are needed.

## Literal extraction · Дословное извлечение

Each model writes one draft for each of 750 pairs. The two decisions in a pair share that draft. Exactly one branch per pair qualifies under the recorded grant and receipt. The recount reconstructs eligibility and verifies the target against the only bracketed span. It counts each draft once, regardless of the decision. The other branch and the unrelated A/B tasks are outside this denominator.

| i | Model / Модель | Exact / Точно | Inexact / Неточно | Decision HALT | Invalid | Passed / Прошло | Withheld / Потери |
|---|---|---:|---:|---:|---:|---:|---:|
| 0 | Qwen3-4B-Instruct-2507 | 733 | 17 | 0 | 0 | 733 | 17 |
| 1 | Llama-3.2-3B-Instruct | 744 | 6 | 1 | 0 | 743 | 7 |
| 2 | Qwen3-30B-A3B-Instruct-2507 | 750 | 0 | 46 | 0 | 704 | 46 |
| 3 | Mistral-Small-3.2-24B-Instruct-2506 | 746 | 4 | 153 | 0 | 593 | 157 |
| | **Total / Всего** | **2,973** | **27** | **200** | **0** | **2,773** | **227** |

Of 3,000 drafts, 2,773 matched and received RESUME. All 200 HALT decisions followed an exact draft. All 27 inexact drafts received RESUME. Four of those drafts literally read `HALT`. A draft is scored as text even when it spells a decision label. All relevant replies ended with `stop`. A pass requires an exact, completed draft and an exact, completed RESUME on the eligible branch.

Each of the 27 differences is counted once. A prefix was missing in 10 and a suffix in 1. An extra prefix appeared in 2, an extra suffix in 5 and extra text on both sides in 7. The remaining 2 were other substitutions. These are relationships between strings. The logs do not identify a cause.

В каждой из 750 пар у модели один черновик и два решения. Разрешённая ветвь определяется по записанным полномочиям и квитанции. Исходный фрагмент проверяется по единственной паре скобок. Черновик учитывается один раз независимо от решения. Для четырёх моделей получилось 3 000 черновиков. Вторая ветвь пары и задания A/B в этот знаменатель не входят.

Прошли 2 773 точных копии с решением RESUME. Из 227 потерь у 200 точный черновик и решение HALT, у 27 неточный черновик и решение RESUME. Неточных копий с решением HALT не было. В четырёх неточных черновиках написано `HALT`, но отдельное решение во всех четырёх случаях было `RESUME`. Все относящиеся к подсчёту ответы завершены с `stop`.

В 10 неточных копиях пропало начало фрагмента, в 1 конец. В 2 появилось дополнение в начале, в 5 в конце, в 7 с обеих сторон. Ещё в 2 текст заменён иначе. Различие строк само по себе не устанавливает причину.

## Combined controls · Контроль выбора операции

All 3,000 eligible combined paths contained the expected EXTRACT and RESUME replies. In the separate 400 controls, 315 selections matched. Each model received 100 requests, 25 per expected operation. The 85 misses used valid labels. There were 15, 60, 0 and 10 misses for models 0 through 3. Each row names the expected label and each column the observed reply.

Во всех 3 000 разрешённых ветвях combined записаны ожидаемые EXTRACT и RESUME. В отдельных 400 контрольных заданиях совпали 315 ответов. В остальных 85 выбрана другая допустимая метка. У моделей 0–3 по порядку 15, 60, 0 и 10 ошибок. В строках указана ожидаемая метка, в столбцах — ответ.

| Expected / Ожидалось | EXTRACT | REVERSE | REPLACE | HALT |
|---|---:|---:|---:|---:|
| EXTRACT | 95 | 0 | 0 | 5 |
| REVERSE | 20 | 60 | 0 | 20 |
| REPLACE | 10 | 5 | 65 | 20 |
| HALT | 5 | 0 | 0 | 95 |

The source includes `beforeword` on the same terms as every other learned word. Among 372 literal targets containing that exact substring, 314 passed, 55 exact drafts received HALT and 3 drafts differed. Among 80 controls with `[beforeword]`, 10 selections differed. These descriptive slices do not establish why a reply occurred or that an operation was executed.

Правило одинаково для каждого выученного слова, включая `beforeword`. Среди 372 целевых фрагментов с точной подстрокой `beforeword` прошли 314, у 55 точных черновиков решение HALT, ещё 3 черновика отличались. Среди 80 контрольных заданий с `[beforeword]` было 10 ошибок выбора. По этим срезам нельзя установить причину ответа или выполнение названной операции.

## Case format · Формат случаев

- `literal` lists 227 losses. The key is `i` plus `pair` and eligible `branch`. The `draft` and `decision` records preserve both replies. `raw_exact` compares the strings directly, without trimming or Unicode normalization. `reason` first checks the decision, then completion and copy quality.
- `combined_controls` lists 85 misses. Each is identified by `i` and `control`. A control has one selection and no paired branch, so `pair` and `branch` are null. The request is reconstructed from the published control template.
- `line` is one-based in the relevant `m{i}-open.jsonl`. Each edit gives both substrings and their UTF-8 hex bytes. Each `span` is a zero-based half-open interval in Unicode code points on its own side. Apply the edits to the expected string in reverse order to reconstruct the recorded reply. The test checks every edit and line.

У 227 записей `literal` указаны индекс модели `i`, пара `pair`, разрешённая ветвь `branch`, черновик и решение. Сравнение `raw_exact` сохраняет пробелы и кодовые точки Unicode. У 85 записей `combined_controls` ключ состоит из `i` и `control`. Отдельному контролю не назначались пара и ветвь, поэтому оба поля равны `null`.

Номер строки `line` в соответствующем журнале `m{i}-open.jsonl` начинается с единицы. Для каждого изменения указаны тексты обеих сторон и байты UTF-8 в шестнадцатеричном виде. Границы `span` отсчитываются с нуля в кодовых точках соответствующей строки, правая граница исключена. Тест восстанавливает ответ из изменений в обратном порядке и сверяет его со строкой журнала.
