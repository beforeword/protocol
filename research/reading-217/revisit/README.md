# 2.17.1 on the 2.16 control lines

This post hoc replay applies the full 2.17.1 instruction to the same 2,000 lines from 2.16 for each of five models. Each model has 1,600 English and 400 Russian lines. The plan covers 10,000 model–line pairs. The control and the original instruction grades come from 2.16. Only the 2.17.1 replies are new.

This replay is separate from the two comparisons in [regression.md](../regression.md). In `revisit.json`, `p3` names the 2.17.1 replay on 2.16 lines. In `regression.json`, `p3` names 2.17 on those lines and `f3` names 2.17.1 on the 2.17 controls. Keep their counts separate.

## Rebuild offline

Run from the archive root with Python 3.12 and the packages in [ink/requirements.txt](../ink/requirements.txt). The scorer checks FreeType 2.13.2, HarfBuzz 15.0.0 and the exact DejaVu Sans Book 2.37 file. Set `BW_FONT` to its path if it is outside `ink/` or `ink/.deps/`. No model or endpoint is needed to score saved replies.

```sh
python3.12 -B revisit/evaluate.py
python3.12 -B revisit/evaluate.py --check
```

The first command writes `www/benchmark/217/data/revisit.json`. The second rebuilds it in memory and checks every byte. Either command accepts `--partial` during collection. An incomplete report has `complete: false`. Counts include structurally valid blocks pending receipts. Check `unverified`, `missing` and `verifiedBlocks` before using them.

The strict run requires both blocks for each index in `0, 1, 2, 4, 5`. [task.py](task.py) takes consecutive groups of 1,000 from [trial/legacy.json](../trial/legacy.json), then stably sorts each group by language. The evaluator verifies this exact order in `revisit/evidence/<index>_o3_0` and `<index>_o3_1`. It checks the model index, completed stage, block names, SHA-256 digests and row counts against `revisit/runs/<index>-0.json`. [regression.py](../regression.py) supplies the frozen 2.16 grades and source IDs. The report includes hashes of its inputs.

## Read the comparisons

Pick a model by `index`. The entry `m.records[id]` uses the original 2.16 source ID. A null entry means the block is absent. A received record carries the finish state, disclosed text, grades, token counts and retries. A null grade means the comparison was unavailable. Unicode compares exact code points. The marks grade compares positioned glyph masks and final pen position in the fixed renderer.

Each model and `totals` report `all`, `en` and `ru`. Each group has `arm` for coverage of the new replies and separate `unicode` and `marks` comparisons.

| Field | Earlier result | Later result |
| --- | --- | --- |
| `original` | 2.16 control | 2.16 instruction |
| `controlP3` | 2.16 control | 2.17.1 replay |
| `p3` | 2.16 instruction | 2.17.1 replay |

Within each pair, `off` and `on` count exact matches on the earlier and later sides of the same `n` graded pairs. `gain` and `loss` count changes in opposite directions. `common216` restricts all three counts to rows with three grades. Pair denominators may differ.

The 2.16 control matched and the instruction differed on 138 Unicode pairs and 127 marks pairs. `lost216` tracks the new result on each respective set. Model entries give `sameIds`, `differentIds` and `missingIds`. The other three original outcomes are `gained216`, `both216` and `neither216`. A source ID can occur under several models. These are copy comparisons. The scores do not establish understanding or identify why a reply changed.

## Повтор 2.17.1 на строках 2.16

Дополнительный прогон запланирован после исходного сравнения. Для каждой из пяти моделей взяты те же 1 600 английских и 400 русских строк. Контроль и ответы с инструкцией 2.16 сохранены из архива. Заново получаются только ответы с полной инструкцией 2.17.1. В `revisit.json` именно этот повтор обозначен `p3`. В `regression.json` ключ `p3` относится к версии 2.17, а `f3` — к другому набору строк.

Команды выше запускаются в корне архива без обращения к модели. Строгий режим требует десять блоков по 1 000 строк и пять квитанций о завершении. Проверяются номера строк, порядок, размер и SHA-256 каждого блока. Режим `--partial` учитывает и поступившие блоки без подтверждённой квитанции. Они перечислены в `unverified`. В `missing` перечислены отсутствующие блоки. Параметр `--check` сверяет готовый файл побайтно без записи.

В `m.records[id]` указан ответ по исходному номеру строки 2.16. Пустая запись `null` означает, что блока нет в данных. Оценка `null` означает, что сравнение недоступно. В разделах `all`, `en` и `ru` каждой модели и общего итога `totals` сравнения по Unicode и маскам знаков приведены раздельно. В `controlP3` повтор сопоставлен с контролем 2.16, в `p3` — с инструкцией 2.16. В `common216` у всех трёх вариантов есть оценка.

В 2.16 контроль совпал с исходной строкой, а ответ с инструкцией разошёлся в 138 парах «модель и строка» по Unicode и в 127 парах по маскам. В `lost216` для каждого из этих наборов раздельно показаны совпадения, расхождения и пропуски при повторе. Совпадение копии не устанавливает понимания. Причина изменения ответа из этих сравнений не следует.
