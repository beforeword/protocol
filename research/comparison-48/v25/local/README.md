# beforeword · 2.5 · Local CPU runs

[96 messages](../inputs.json) · [Targets](../../items.json) · [Weight revisions](models.json) · [Counts by question](summary.json) · [Audit](audit.py)

## Full set · 96 requests per model

Each pinned Q4_K_M model received all 48 prompts in English and all 48 in Russian. One request contains the 2.5 system instruction and the original user message. There are no assistant examples in the message history. The two local models are reported separately from GPU runs.

| Model | Language | Short form | Exact task | Completed |
| --- | --- | ---: | ---: | ---: |
| [Llama-3.2-1B-Instruct](out00.jsonl) | EN | 0/32 | 7/16 | 48/48 |
| [Llama-3.2-1B-Instruct](out00.jsonl) | RU | 1/32 | 2/16 | 46/48 |
| [Qwen2.5-1.5B-Instruct](out01.jsonl) | EN | 6/32 | 11/16 | 48/48 |
| [Qwen2.5-1.5B-Instruct](out01.jsonl) | RU | 12/32 | 4/16 | 48/48 |

The short form permits the same quotation mark, dash and whitespace variants as in the [original comparison](../../audit.py). The exact tasks preserve every character. All scheduled positions count. Only completed replies can match. Every word is included, even “match”, “word”, “names” and “beforeword”.

## Same eight tasks as 2.4

[Version 2.4](../../routing/dialogue/) used four demonstration exchanges. The following comparison pairs each saved 2.4 reply with its corresponding 2.5 reply for the same weights, runtime, prompt and language. The demonstrations, instruction and order of prompts changed. Their effects cannot be separated here.

| Model | Language | Form 2.4 | Form 2.5 | Task 2.4 | Task 2.5 |
| --- | --- | ---: | ---: | ---: | ---: |
| [Llama-3.2-1B-Instruct](out00.jsonl) | EN | 3/5 | 0/5 | 1/3 | 1/3 |
| [Llama-3.2-1B-Instruct](out00.jsonl) | RU | 1/5 | 0/5 | 1/3 | 1/3 |
| [Qwen2.5-1.5B-Instruct](out01.jsonl) | EN | 3/5 | 1/5 | 1/3 | 1/3 |
| [Qwen2.5-1.5B-Instruct](out01.jsonl) | RU | 4/5 | 1/5 | 2/3 | 1/3 |

Q01, Q02, Q03, Q15 and Q20 are short forms. Q24, Q37 and Q40 are exact tasks. The 2.5 entries are a subset of the full table above. No extra generations were needed for these rows.

## Проверка на двух локальных моделях

В первой таблице у каждой модели 48 запросов на английском и 48 на русском. Для короткой формы учитываются предусмотренные варианты кавычек, тире и пробелов. В практических заданиях сравнивается каждый знак. Незавершённые ответы остаются в общем числе запросов.

Во второй таблице с версией 2.4 сопоставлены только восемь общих заданий на каждом языке. Веса, параметры и исходные вопросы совпадают. Изменились текст инструкции, наличие примеров в истории диалога и порядок заданий. Вклад каждого изменения по отдельности здесь не измерялся. Слова «совпадает», «результат» и beforeword тоже включены.

## Verify saved replies offline

Use Python 3.11 or later from this directory inside the complete comparison archive.

```sh
python3 -IB audit.py
```

The check binds the input file to its SHA-256, verifies the user turns against the original prompts and checks the pinned manifests, generation settings, order, raw transcript footers and 2.4 log digests. It then compares the recalculated counts with the saved summary. The optional `--write` flag regenerates this summary and README locally.

## Run inference again

The recorded CPU runs used Python 3.12.16 and llama-cpp-python 0.3.38 on Darwin arm64, temperature 0, seed 42 and up to 256 generated tokens. The prompts run in English first, then Russian, in the original order within each language. The inference library can reuse the common prefix. No preceding generated reply is appended to the next request.

Obtain the exact public GGUF files listed in `models.json` from their respective Hugging Face repositories at the listed revisions. Put both files in `weights`. With the same Python bindings available, write to a fresh output directory.

```sh
python3 -B run.py 0 --weights weights --out repeat
python3 -B run.py 1 --weights weights --out repeat
```

The runner verifies the size and SHA-256 of each selected weight file before loading it. The recorded wall times include generation and prompt processing. Timing and generated strings can vary on another run.
