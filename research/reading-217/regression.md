# Replaying the same lines · Повтор на тех же строках

[Python script](regression.py) · [2.16 data archive](https://beforeword.xyz/benchmark/beforeword-benchmark-216.zip)

## What changed in 2.16? / Что изменилось в 2.16?

For each of five checkpoints, 2,000 source IDs were assigned to two conditions. A Unicode **loss** means the control matched the source and the instructed reply differed. A **gain** is the reverse. Only positions with two grades count. The unit is a model and a source ID.

В контрольной выборке каждой из пяти моделей было по 2 000 строк. Потеря означает совпадение только без инструкции, прирост — только с инструкцией. В каждую пару входят две оценки одной модели на одной строке. Строки без двух оценок исключены из парного сравнения.

| 2.16 | Common / Обе оценки | Control / Контроль | Instruction / С инструкцией | Gains / Прирост | Losses / Потери | Δ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Unicode | 9,268 | 8,443 | 8,671 | 366 | 138 | +228 |
| Marks / Начертания | 9,208 | 8,657 | 8,800 | 270 | 127 | +143 |
| Qwen4 EN · Unicode | 1,015 | 710 | 699 | 64 | 75 | −11 |
| Qwen4 EN · Marks | 958 | 754 | 748 | 57 | 63 | −6 |

The 138 Unicode losses span 131 distinct source IDs. For Qwen4 English, **−11 is the net difference**. The two sets have 75 and 64 IDs. Follow each set separately into the next run.

В 138 потерях Unicode встречается 131 разный номер строки. У Qwen4 на английском **−11 — итоговая разница**. Из 75 потерь и 64 новых совпадений нельзя выделить однозначный набор из 11 строк. В повторной проверке сохранены обе группы.

## Two panels / Две выборки

- `ids216` follows the original 2.16 controls. The 2.17 `p3` arm uses the 2.17 instruction on those same 2,000 inputs. The output budget changed from 56 to 48 tokens and disclosure rules changed. This public replay cannot isolate a single cause.
- `ids217` follows the 2.17 controls. The 2.17.1 `f3` arm uses revised wording on the exact 2,000 lines previously used for `p0`, `p1` and `p2`. The new `f2` rows belong to a separate experiment.
- Both panels have 1,600 English and 400 Russian entries per model. Positions and text are checked independently. Never join one panel to the other by a shared numeric ID.

В `ids216` указаны номера прежних контрольных строк 2.16. В `p3` эти же строки предъявлены с инструкцией 2.17. Изменились также лимит ответа и условия публикации. Сравнение не устанавливает причину различий.

В `ids217` указаны номера строк из парной выборки 2.17. Для них сравниваются исходные ответы `p2` и повтор `f3` с новой формулировкой 2.17.1. Новые строки `f2` в это сравнение не входят. В каждой выборке по 1 600 английских и 400 русских строк на модель. Совпадение числовых номеров между выборками не означает совпадения строк.

## Reproduce / Как повторить

Use Python 3.12 in the root of the complete 2.17 archive. Run after both sets of scored JSON files are available. The script reads the existing data and writes only `www/benchmark/217/data/regression.json`. It never runs inference, calls a service or invokes the scorer.

Запускай из корня распакованного архива 2.17 с готовыми данными основного и дополнительного прогонов. Обычный запуск требует обе сводки без пропущенных блоков и все пять моделей. Команда с `--check` сверяет файл побайтно без перезаписи.

```sh
python3.12 -B regression.py
python3.12 -B regression.py --check
```

For development, `python3.12 -B regression.py --partial` accepts incomplete snapshots. The result carries `complete: false` while a summary or panel remains incomplete. Repeat after scoring is finished. Partial totals describe the available positions only.

Для промежуточного результата допустим `--partial`. Пропущенная оценка не превращается в несовпадение. После завершения прогонов повтори запуск без этого флага.

The script includes a compressed snapshot of the 2.16 IDs, individual grades, quote flags, paired counts and file digests. To independently verify it, set `DATA216` to `www/benchmark/216/data` in the extracted 2.16 archive and run the command below. The script checks file digests and recomputes Unicode equality. It uses the archived positioned-mark grades without rendering the font again.

В скрипт включены номера строк, исходные оценки, признаки добавленных кавычек, парные итоги и контрольные суммы 2.16. Для независимой сверки укажи в `DATA216` путь к каталогу `www/benchmark/216/data` из архива 2.16. Совпадения Unicode проверяются по доступному тексту без нормализации. Оценки начертаний взяты из проверенных файлов без повторной отрисовки.

```sh
python3.12 -B regression.py --check --data216 "$DATA216"
```

## JSON

Select `models[]` by `index` (0, 1, 2, 4, 5) or use `totals`. Then select `all`, `en` or `ru` and `unicode` or `marks`. The top-level `qwen4English` repeats the reference counts and the two original Unicode cohorts for convenience.

Выбери модель по полю `index` в `models[]` или общие итоги `totals`, затем язык `all`, `en` или `ru` и способ сравнения `unicode` либо `marks`. В `qwen4English` отдельно собраны исходные итоги и две группы Unicode для Qwen4 на английском.

| Key | First → second / Условия |
| --- | --- |
| `original` | 2.16 control → 2.16 instruction |
| `p3`, `controlP3` | 2.16 instruction → p3, 2.16 control → p3 |
| `p2f3` | 2.17 p2 → 2.17.1 f3 |
| `p0p2`, `p1p2` | 2.17 user only or copy directions only → p2 |
| `p0f3`, `p1f3` | 2.17 user only or copy directions only → f3 |
| `common216` | Same positions across control, instruction and p3 / Общие для трёх условий |
| `common217` | Same positions across p0, p1, p2 and f3 / Общие для четырёх условий |
| `lost216`, `gained216`, `both216`, `neither216` | p3 outcomes by original cohort / Исходы p3 по группам 2.16 |
| `lost217`, `gained217` | f3 outcomes by p0 → p2 cohort / Исходы f3 для потерь и прироста p0 → p2 |
| `quotedP2`, `quotedP2Again` | f3 outcomes after exact extra U+0022 on each side in p2, and count repeated / Исходы f3 для строк с добавленной парой кавычек и число повторов этой формы |
| `arms` | Separate counts for each condition on its own 2,000 positions / Отдельные итоги по каждому условию |

Pair fields `off` and `on` count matches in the first and second columns on `n` jointly graded positions. `delta = on − off = gain − loss`. The four outcomes `gain`, `loss`, `both`, `neither` partition `n`. `missing = planned − n` includes one-sided grades and pairs without grades. In a cohort, `same`, `different`, `missing` partition `planned`. In each model, `lost216` and `gained216` also list `sameIds`, `differentIds` and `missingIds`.

В парных блоках `off` и `on` показывают совпадения в первом и втором условиях на одних и тех же `n` позициях. В группах повторной проверки `same` означает совпадение с исходником, `different` — различие, `missing` — отсутствие оценки. При `n = 0` сравнения нет.

Individual grades in `models[].grades216` and `grades217` are aligned to `ids216` and `ids217` respectively. Each grade string contains one character per position. `1` means same, `0` different, `-` excluded and `?` unavailable. Each `quotes` array lists source IDs, not positions in the string. See `legacy.json` and `follow/legacy.json` for the corresponding source texts.

Порядок символов в строках оценок `grades216` и `grades217` соответствует массивам `ids216` и `ids217`. Символы `1`, `0`, `-`, `?` означают соответственно совпадение, различие, исключение из оценки и недоступную запись. В `quotes` перечислены исходные номера строк. Тексты сохранены в `legacy.json` и `follow/legacy.json`.
