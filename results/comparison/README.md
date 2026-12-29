# beforeword · Model comparison in 25 language editions

## Reproduce the published counts

Extract the ZIP, open the directory that contains this file and run

    python3 -I -B aggregate.py

Use Python 3.11 or later. No network, credentials, API spending, model weights or third-party modules are needed. The command checks the file inventory, reconstructs the supplied histories from the exact prompts and earlier completed replies, runs the three scorers and compares the resulting files byte for byte. The script does not initiate a model run. Checksums identify changed bytes relative to this copy. They do not establish who collected a transcript.

For an individual track, the following examples recompute the short results for Llama and the keyed full results for GPT-5.4. Only the aggregate command also checks the original capture groups, the status counts for ungraded items and the published report files.

    python3 -B parallel/score.py runs/Llama/parallel.jsonl
    python3 -B expanded/score.py --all runs/gpt/machine.jsonl

## Read each denominator separately

- **Short comparison.** Four model configurations each have 350 positions, 14 per edition. The six stop positions per edition include both empty replies and bounded output. A correct empty reply requires normal completion and an exact empty string. Missing, skipped and truncated answers never receive credit.
- **Full comparison.** Each of the two cloud configurations has 5,700 positions, 228 per edition. The 4,500 machine-keyed positions comprise 1,500 decisions, 1,800 stops and 1,200 continuations. The 750 decision pairs overlap the decisions, so they never increase the total. Other derived metrics also reuse positions.
- **Pending review.** A further 1,200 positions per cloud configuration, 48 per edition, remain ungraded. Completion statuses for these positions appear in the totals. No human rating or automatic quality score was assigned to them. Truncated samples may preserve a partial string, but this string is excluded from exact matching.
- **Original EN / RU.** The original 360 keyed positions in report.json are a subset of the full comparison. Its two 48-position review tracks are included in the 1,200 pending positions. Count each once. The short set is a distinct experiment. No overall score combines the two sets.

## Collection and interpretation

The first 15 editions were recorded earlier. The remaining ten (cs, el, he, it, nl, pl, sv, tr, uk and vi) were recorded later. These are separate capture periods. The original 15 results were preserved, without rerunning them. Even when requested model names and sampling settings match, backends, chat templates, runtimes, timing and other conditions can differ. Temperature zero is no guarantee of repeatability. The local weights are identified by filename and digest in the capture settings. They are not distributed here.

The same design and numerous shared stimuli recur across the language adaptations. Neither individual positions nor language editions constitute independent samples from everyday use. Models involved in preparing or checking project materials may also be in the comparison. This is an internal project run. These results concern the captured outputs under these instructions. They cannot establish whether interpretation stopped inside a model or certify language proficiency.

Each fresh item begins without an earlier conversation. Within a session a completed answer, including a wrong or empty one, is part of the next input. An unavailable answer blocks subsequent turns. The scripts use exact decoded strings without trimming, case folding or Unicode normalization. The output limits are 64 tokens on keyed positions and 128 on review positions. See the recorded settings for the actual configurations.

## Versions and corrections

The original 15 short sets and all their machine-keyed full prompts and keys were preserved in the 25-edition suites. The new manual edition corrects eight prompt identifiers spanning two positions each in German, Brazilian Portuguese, European Portuguese and Indonesian. See expanded/errata.json. The transcripts for these eight positions follow the older wording and identifiers. They were neither relabelled nor counted as answers to the revised prompts. Use legacy-manual/prompts and legacy-manual/keys for the first 15 editions, and expanded/prompts and expanded/keys with the .manual.jsonl suffix for the later ten. An earlier editorial correction to quotation marks in the Russian review criterion ru01-2 also has no effect on any automatic count. The frozen bilingual release is preserved in expanded/original.

## File map

- cohorts.json reports the two collection periods separately, with distinct denominators and ungraded status counts. It does not estimate a change over time. The two periods contain different language sets.
- versions.json names the cohorts, scorer versions and model configurations. captures/first15 and captures/added10 contain the original responses and settings. The cloud models use the directory names gpt and mini. The local models use Llama and qwen.
- The original short scorer checks a single run identifier. To reproduce the combined results, aggregate.py first validates each separate source file and all available histories, then excludes only run_id in the derived runs/*/parallel.jsonl. Original run identifiers remain in the source captures. An aggregate is never presented as a single model call or a simultaneous experiment.
- report.json contains short results for all four configurations and the legacy bilingual section. full.json contains keyed results per edition. coverage.json separates the statuses of keyed and ungraded items. Each cloud model has runs/*/counts.json with the combined 5,700-position status counts, plus machine.jsonl and ungraded.jsonl.
- parallel and expanded contain the prompts, answer keys and scoring code. SHA256SUMS covers each file in this directory except the checksum file itself. Run the verification command from a clean extraction.

## Пересчёт на русском

Из корня распакованного архива выполните команду в начале файла. Она проверяет сохранённые запросы, ход диалогов и ответы, а затем заново вычисляет опубликованные показатели. Новых запросов к моделям нет.

Первые 15 языковых версий и ещё 10 записаны в разное время. Короткая серия включает по 350 позиций для четырёх конфигураций. Полная серия включает по 5 700 позиций для двух облачных моделей. Из них по 4 500 проверены по точному совпадению, ещё по 1 200 оставлены без оценки. Ответы на английском и русском уже входят в эти числа. Результаты короткой и полной серий считаются отдельно.

В восьми заданиях для рецензентов изменились формулировки и идентификаторы. В архиве сохранены запросы исходной редакции вместе с ответами на них. Ранее также уточнили кавычки в критерии ru01-2. Эти изменения не затрагивают автоматический подсчёт. По выведенным знакам нельзя установить, остановилась ли интерпретация внутри модели. К этому пояснению применяется тот же протокол чтения.

