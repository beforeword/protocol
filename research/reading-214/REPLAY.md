# beforeword benchmark · Reproduction / Повтор

[English](README.md) · [Русский](README.ru.md) · [Data / Данные](https://beforeword.xyz/benchmark/beforeword-benchmark-214.zip)

Use the two offline checkers first. The optional GPU commands below download model files and require storage, access to their licenses and a CUDA environment. They can incur charges on a rented host. Copy only public files. No keys are needed for the offline recount. Never upload credentials.

Сначала доступны две программы локальной сверки. Дополнительные команды ниже загружают веса и требуют места, соблюдения лицензий моделей и среды CUDA. На арендованном сервере возможны расходы. Для пересчёта готовых ответов ключи не нужны.

## Offline / Локально

From the directory with the extracted data, programs and reports. Compare all 25 reply files and the two sets of chains. Keep the files named exactly as in the archive. Python 3.12 and Node.js 24 were used. To compare masks see [the renderer](ink/README.md).

В распакованной папке выполните команды ниже с сохранением имён файлов. В проверке использованы Python 3.12 и Node.js 24. Для отдельной сверки начертаний см. [условия вывода](ink/README.ru.md).

~~~sh
python3 -B portable/verify.py data > python.json &&
node portable/verify.mjs data > node.json &&
cmp python.json node.json &&
cmp python.json reports/summary.json &&
python3 -B chaincheck/verify.py data reports/chain_counts.json
~~~

## GPU / Новая генерация

The recorded environment used llama.cpp build 13880 (2836c22f3), /app/llama-server from ghcr.io/ggml-org/llama.cpp:full-cuda on an RTX PRO 6000, 64 slots of 1024 tokens, chat templates, prompt caching, seed 42, temperature 0, and a 56-token completion limit. The image tag can move. Check the build. Pinned GGUF revisions and digests are in [panel.json](shapes/panel.json) and [the additional checkpoint](additional/panel.json). Model outputs can vary across builds and batches. The [template builder](shapes/template.py) reconstructs the gpt-oss final-channel suffix from pinned tokenizer metadata. See [preflight.py](shapes/preflight.py) for exact model options. The digit grammar is used for a warm-up and template checks only in this study.

Проверьте номер сборки и версии файлов выше. При смене сборки или порядка параллельного запуска строки могут измениться. Для gpt-oss используется шаблон с началом итогового канала. Синтетическая проверка шаблона и прогрев сервера отделены от ответов. В запросах серий нет ограничения выдачи одной цифрой.

In a clean writable directory containing the scripts and data below, leave BW_RUN unset. Use a separate output directory for independent repeats. Scripts write exclusively to new files. Run one command at a time. The first example prepares both input payloads and the pinned template.

Начните в отдельной папке с программами и распакованными данными. Переменная BW_RUN должна быть не задана. Не запускайте две генерации одновременно на одном порту. Временные выходные файлы создаются только под новыми именами.

~~~sh
cp data/original/lines.json lines.json
python3 -c 'from pathlib import Path as P; P("retest.json").write_bytes(b"["+P("lines.json").read_bytes()+b","+P("data/fresh/lines.json").read_bytes()+b"]")'
python3 -B shapes/template.py
~~~

| Command / Команда | Scope / Охват |
| --- | --- |
| `python3 -B shapes/pairs.py 0` | Original three conditions for checkpoint 0, repeat separately for indices 1 through 5 / Три исходных режима, индексы от 0 до 5 |
| `python3 -B follow/trial.py 0 1` | Qwen3 chains, original 2.14.1 and three fresh conditions / Цепочки Qwen3 и повтор на двух наборах |
| `python3 -B follow/trial.py 1 0` | Chains only, repeat for 2 through 5 / Только цепочки, индексы от 1 до 5 |
| `python3 -B additional/chain.py` | DeepSeek chains / Цепочки DeepSeek |
| `python3 -B supplement/copy2141.py 1 0 10` | Run separately for indices 1, 2 and 4 / Повтор 2.14.1 на первом наборе у моделей 1, 2 и 4 |

Qwen4 used `shapes/pairs.py 5 0 23` in effect for the first 23 stored batches and [the combined continuation](tail/resume.py) with arguments `5 23 30` for the chain and last seven batches. The original worker was stopped once its assigned batch receipts had arrived. No overlapping stored batches. The table shows the equivalent standalone commands. Use only one of the two arrangements. Per one-thousand-row block, conditions rotate with the block offset. Retries are confined to technical failures.

Для Qwen4 опубликованы первые 23 пакета одного запуска и следующие семь из запуска с цепочкой. В таблице показан эквивалентный запуск без разделения. Применяйте один из двух вариантов. В каждом блоке по 1 000 позиций порядок условий меняется. Повторные попытки ограничены техническими ошибками.

[Batch digests](reports/receipts.json) refer to compressed transport payloads before screening. They document collection. The ZIP manifest permits a separate check of the actual public files after screening. Neither list certifies origin. No hidden or interrupted text is needed to reproduce the tables from the public files.

[Контрольные суммы пакетов](reports/receipts.json) относятся к сжатым пакетам до фильтрации. Для проверки опубликованных файлов в архив включён отдельный список. Эти суммы не удостоверяют происхождение. Пересчёт таблиц не требует доступа к скрытым и оборванным ответам.
