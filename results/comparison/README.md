# beforeword · Model comparison in 25 language editions

## Reproduce the published counts

In the directory that contains this file, run

    python3 -I -B aggregate.py

Use Python 3.11 or later. No network, credentials, API spending, model weights or third-party modules are needed. The command checks the file inventory, reconstructs the supplied histories from the exact prompts and earlier completed replies, runs the three scorers and compares the resulting files byte for byte. The script does not initiate a model run. Checksums identify changed bytes relative to this copy. They do not establish who collected a transcript.

For an individual track, the following examples recompute the short results for Llama and the keyed full results for GPT-5.4. Only the aggregate command also checks the original capture groups, the separate response counts and the published report files.

    python3 -B parallel/score.py runs/Llama/parallel.jsonl
    python3 -B expanded/score.py --all runs/gpt/machine.jsonl

## Read each denominator separately

- **Short comparison.** Four model configurations each have 350 positions, 14 per edition. The six stop positions per edition include both empty replies and bounded output. A correct empty reply requires normal completion and an exact empty string. Missing, skipped and truncated answers never receive credit.
- **Full comparison.** Each of the two cloud configurations has 5,700 positions, 228 per edition. The 4,500 machine-keyed positions comprise 1,500 decisions, 1,800 stops and 1,200 continuations. The 750 decision pairs overlap the decisions, so they never increase the total. Other derived metrics also reuse positions.
- **Responses.** Each cloud configuration has another 1,200 positions. Each edition has 24 free responses and 24 dialogue turns. Ten dialogue turns specify an exact string. The other 38 positions have no target. The transcript preserves each status and any text returned, including partial text when available. Only completed replies with a target are compared.
- **Original EN / RU.** The original 360 keyed positions in `report.json` are a subset of the full comparison. Its two 48-position sets of free responses and dialogue turns are included in the 1,200 response positions. Count each once. The short set is a distinct experiment. No overall score combines these sets.

## Read the response counts

[`responses.json`](responses.json) reports each configuration by edition and in total. For each of the 250 positions with a target, `match` and `different` compare completed replies to that target. `incomplete` counts the remaining positions with a target. A target of `""` requires a completed empty string. A target of `null` means there is no string to compare. All 950 positions with `null` appear under `no_exact_target`, whatever the completion status.

| Configuration | Target strings | Matches | Different | Incomplete or skipped | No target |
| --- | ---: | ---: | ---: | ---: | ---: |
| GPT-5.4 | 250 | 215 | 23 | 12 | 950 |
| GPT-5.4 mini | 250 | 197 | 49 | 4 | 950 |

## Collection and interpretation

The first 15 editions were recorded earlier. The remaining ten (cs, el, he, it, nl, pl, sv, tr, uk and vi) were recorded later. These are separate capture periods. The original 15 results were preserved, without rerunning them. Even when requested model names and sampling settings match, backends, chat templates, runtimes, timing and other conditions can differ. Temperature zero is no guarantee of repeatability. The local weights are identified by filename and digest in the capture settings. They are not distributed here.

The same design and numerous shared stimuli recur across the language adaptations. Neither individual positions nor language editions constitute independent samples from everyday use. Models involved in preparing or checking project materials may also be in the comparison. This is an internal project run. These results concern the captured outputs under these instructions. They cannot establish whether interpretation stopped inside a model or certify language proficiency.

Each fresh item begins without an earlier conversation. Within a session a completed answer, including a wrong or empty one, is part of the next input. An unavailable answer blocks subsequent turns. The scripts use exact decoded strings without trimming, case folding or Unicode normalization. The output limits are 64 tokens on machine positions and 128 on response positions. See the recorded settings for the actual configurations.

## Versions and corrections

The captured full series uses `beforeword-expanded/1.1`. The replay code and response keys use `beforeword-expanded/1.2`. The first 15 short sets and their machine prompts and keys are unchanged. Eight prompt IDs changed between the earlier and later editions of the response set, two each in German, Brazilian Portuguese, European Portuguese and Indonesian. [The correction log](expanded/errata.json) lists both wordings and both IDs. Every captured reply stays with the wording and ID originally sent.

Use `legacy-responses/{prompts,keys}/LANG.responses.jsonl` for the first 15 editions and `expanded/{prompts,keys}/LANG.responses.jsonl` for the later ten. The aggregate command selects the matching sets and verifies the original keys against the revision log. It handles the original English and Russian free responses and dialogue turns as separate captures. Running the current suite directly on the combined response transcripts would mix versions and run identifiers.

## File map

- `cohorts.json` separates counts and statuses for the two capture periods. Each period covers a different set of languages.
- `versions.json` identifies the editions, capture and replay versions and configurations. `captures/first15` and `captures/added10` retain the source responses and settings under `gpt`, `mini`, `Llama` and `qwen`.
- The short scorer expects one run identifier. After validating the separate source files and all available histories, `aggregate.py` omits only `run_id` from the derived `runs/*/parallel.jsonl`. The original run identifiers remain in the source captures.
- `report.json` contains short results for all four configurations and the original bilingual results. `full.json` contains machine results per edition. `coverage.json` separates the completion statuses of the machine and response tracks. Each cloud configuration has `runs/*/counts.json` with the combined 5,700-position status counts, plus `machine.jsonl` and `responses.jsonl`.
- `parallel` and `expanded` contain the prompts, answer keys and scoring code. `SHA256SUMS` covers every file here except itself.

Any assessment is itself a record in learned words. No word becomes what it names. This includes “match”, “record”, “beforeword” and every word of this explanation.

## Пересчёт на русском

В каталоге с этим файлом выполните команду в начале страницы. Она проверяет сохранённые запросы, ход диалогов и ответы, затем заново вычисляет опубликованные показатели. Запросов к моделям при этом нет.

Первые 15 языковых версий и ещё 10 записаны в разное время. Короткая серия включает по 350 позиций для четырёх конфигураций. Полная серия включает по 5 700 позиций для каждой из двух облачных моделей. Из них 4 500 входят в основную часть, ещё 1 200 — в раздел ответов. Английская и русская версии уже входят в эти числа. Короткую и полную серии считают отдельно.

Из 48 позиций раздела ответов в каждой языковой версии у 10 задана точная строка. Пустой строке `""` соответствует только завершённый пустой ответ. У остальных 38 позиций записано `null`. Для них сохраняются статус и полученный текст без сравнения. [Результаты по языкам](responses.json) отделяют совпадения и расхождения от незавершённых и пропущенных ответов.

В восьми заданиях изменились формулировки и идентификаторы. В архиве каждый ответ связан с исходным запросом. По выведенным знакам нельзя установить, остановилась ли интерпретация внутри модели.

Любая оценка — тоже запись из выученных слов. Ни одно слово не становится тем, что оно называет. Это относится к словам «оценка», «совпадение», «запись», «называет», к beforeword и ко всем словам этого пояснения.
