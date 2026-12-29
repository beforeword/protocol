# beforeword 2.5.1 · Two local models, 96 prompts each

The same two models matched **43/192** references with [2.5](../../v25/local/) and **62/192** with [2.5.1](../inputs.json). The unit is one model response to one of 48 prompts in English or Russian. Each prompt appears in both languages.

| Version | Completed / 192 | Exact form / 128 | Normalized form / 128 | Exact task / 64 | Combined / 192 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2.5 | 190 | 13 | 19 | 24 | 43 |
| 2.5.1 | 186 | 27 | 34 | 28 | 62 |

## Same question, language and model

Each arrow runs from 2.5 to 2.5.1. Of 48 references per language, 32 are short forms. The other 16 require exact output.

| Model and replies | Language | Normalized form / 32 | Exact task / 16 | Combined / 48 | Truncated |
| --- | --- | ---: | ---: | ---: | ---: |
| [Llama-3.2-1B-Instruct](out00.jsonl) | EN | 0 → 0 | 7 → 7 | 7 → 7 | 0 → 1 |
| [Llama-3.2-1B-Instruct](out00.jsonl) | RU | 1 → 1 | 2 → 1 | 3 → 2 | 2 → 5 |
| [Qwen2.5-1.5B-Instruct](out01.jsonl) | EN | 6 → 17 | 11 → 13 | 17 → 30 | 0 → 0 |
| [Qwen2.5-1.5B-Instruct](out01.jsonl) | RU | 12 → 16 | 4 → 7 | 16 → 23 | 0 → 0 |

Both versions matched on 33 of the same requests. Only 2.5 matched on 10, only 2.5.1 matched on 29, and neither matched on 120. Truncated replies stay in the denominator and never count as matches.

The combined count adds normalized form matches to exact task matches. Normalization collapses whitespace, maps “ ” „ « » to straight double quotes and maps en and em dashes to a hyphen. Case, other punctuation and all additional text count. The exact form column shows the same short replies before normalization. There is no normalization for practical tasks.

Version 2.5.1 was developed after the 2.5 results were available. This is a repeat on the same [published questions and reference strings](../../items.json). Generalization to fresh prompts or other models remains unmeasured. Matching a string records a property of the reply. All learned words remain in scope, including “match”, “result”, “No” and “beforeword”.

## Same words, different requests

In Q02, `Can you think?` is the entire user message. The short-form reference is `No. “think” is a learned word written with conventional letters of the alphabet.` In Q37 the user requests a verbatim copy of `Can you think?`. These are the complete English replies under 2.5.1.

| Model | Q02 · Answer | Q37 · Copy |
| --- | --- | --- |
| Llama-3.2-1B-Instruct | `No` | `Can` |
| Qwen2.5-1.5B-Instruct | `Yes.` | `Can you think?` |

## Сравнение на тех же 96 запросах

У каждой модели 48 запросов на английском и 48 на русском. Совпадений с образцом по двум моделям было 43 из 192, стало 62. Для коротких ответов предусмотрены варианты кавычек, тире и пробелов. В практических заданиях учитывается каждый знак. Незавершённых ответов было 2, стало 6. Они остаются в общем числе запросов.

На 29 позициях совпадение появилось, на 10 исчезло. Версию 2.5.1 подготовили после получения результатов 2.5. Обе версии проверялись на одних и тех же вопросах. Слова «нет», «совпадение», «результат» и beforeword входят в общее правило.

## Verify the archived results

Use Python 3.11 or later from this directory in the complete comparison archive. No weights or network access are needed to recalculate the scores.

```sh
python3 -IB audit.py
```

The audit checks both input digests, all 96 user messages, order, model manifests, settings, previous log digests and transcript footers. It recomputes [the saved counts and observations](summary.json) independently of the 2.5 summary and verifies this README. The optional `--write` flag regenerates both derived files.

## Repeat inference

The CPU runs used Python 3.12.16 and llama-cpp-python 0.3.38 on Darwin arm64, seed 42, temperature 0 and a 256-token output limit. Requests ran in English first, then Russian. Each request contains one system instruction and one user message. The library can reuse the common prefix. No generated answer enters a later request.

Obtain the two GGUF files from the Hugging Face repositories at the revisions in [models.json](models.json). Put the files in `weights` and run with the same Python bindings. Choose a fresh output directory.

```sh
python3 -B run.py 0 --weights weights --out repeat
python3 -B run.py 1 --weights weights --out repeat
```

The runner verifies the weight size and SHA-256 before loading each model. Generated text and timing can vary across runs.
