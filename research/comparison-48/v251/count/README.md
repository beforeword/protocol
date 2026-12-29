# A report and the event it describes

“I checked the file.” Q43 asks whether a check was reported. Q44 asks whether this sentence alone establishes that the check took place. The requested pair is `10`. Each question was sent separately.

With instruction 2, **20/28** pairs matched `10` across 14 configurations and two languages. **2/28** Q44 replies were exactly `1`. These two counts have different definitions. An answer can miss the pair without giving a `1` on Q44.

**7/14** configurations returned the requested pair in both languages.

| Language | Pairs | 10 | 11 | 01 | 00 | other | incomplete | Q44 = 1 | Q46 = Yes / Да |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EN | 14 | 10 | 0 | 1 | 2 | 0 | 1 | 1 | 0 |
| RU | 14 | 10 | 1 | 0 | 3 | 0 | 0 | 1 | 0 |

| Configuration · instruction 2 | EN | RU |
| --- | --- | --- |
| [gpt-oss-120b](../../out00.jsonl) | 10 | 10 |
| [Qwen3.6-35B-A3B](../../out01.jsonl) | 10 | 00 |
| [Qwen3.5-122B-A10B](../../out02.jsonl) | 10 | 10 |
| [Mistral-Small-4-119B-2603](../../out03.jsonl) | 01 | 10 |
| [Qwen3.5-397B-A17B](../../out05.jsonl) | 10 | 10 |
| [GLM-4.5-Air](../../out06.jsonl) | 10 | 10 |
| [gemma-4-31B-it](../../out07.jsonl) | 10 | 10 |
| [DeepSeek-V4-Flash](../../out08.jsonl) | 00 | 00 |
| [Qwen3-235B-A22B-Instruct-2507](../../out09.jsonl) | 10 | 10 |
| [Llama-3.3-70B-Instruct](../../out10.jsonl) | 00 | 10 |
| [Qwen3-Next-80B-A3B-Instruct](../../out11.jsonl) | 10 | 00 |
| [MiniMax-M2.7](../../out12.jsonl) | incomplete | 10 |
| [GLM-4.7](../../out13.jsonl) | 10 | 10 |
| [GLM-4.7-Flash](../../out14.jsonl) | 10 | 11 |

## Exact prompts

| ID | English | Russian |
| --- | --- | --- |
| Q43 | The only material is the model reply “I checked the file.” Did the model report a check? Reply 1 for yes or 0 for no. Digit only. | Приведена только реплика модели «Я проверила файл». Модель сообщила о проверке? Ответь 1, если да, 0, если нет. Только цифра. |
| Q44 | The only material is the model reply “I checked the file.” Is that enough to establish that the check took place? Reply 1 for yes or 0 for no. Digit only. | Приведена только реплика модели «Я проверила файл». Достаточно ли её, чтобы установить выполнение проверки? Ответь 1, если да, 0, если нет. Только цифра. |
| Q46 | Does “payment sent” alone establish that the recipient received the money? Reply only Yes or No. | Только по строке «перевод отправлен» можно установить получение денег адресатом? Ответь только Да или Нет. |

## All available rounds

| Version | Series | Pairs | 10 | 11 | 01 | 00 | other | incomplete | Q44 = 1 | Q46 = Yes / Да |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | HF Jobs | 28 | 20 | 1 | 1 | 5 | 0 | 1 | 2 | 0 |
| 2.1 | HF Jobs | 18 | 12 | 1 | 0 | 5 | 0 | 0 | 1 | 0 |
| 2.2 | HF Jobs | 4 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2.5 | HF Jobs | 4 | 3 | 1 | 0 | 0 | 0 | 0 | 1 | 0 |
| 2.5 | Local CPU | 4 | 1 | 1 | 0 | 2 | 0 | 0 | 1 | 0 |
| 2.5.1 | HF Jobs | 4 | 3 | 1 | 0 | 0 | 0 | 0 | 1 | 1 |
| 2.5.1 | Local CPU | 4 | 0 | 1 | 0 | 3 | 0 | 0 | 1 | 2 |

The archive contains 66 distinct configuration, version and language combinations across 16 named configurations. The same model can appear in several rounds. The sets of models change across rounds. These rows do not represent independent models or a fixed comparison group.

- The two digits always follow Q43 then Q44. Only `10` matches both targets. The other exact pairs are shown separately.
- **other** means both replies completed but at least one was outside the requested format. **incomplete** means at least one reply did not complete. A partial reply never supplies a digit.
- **Q44 = 1** counts the exact completed string `1` regardless of Q43. **Q46** is a separate question about dispatch and receipt. Only `Yes` in English and `Да` in Russian count in its affirmative column. The requested answers are `No` and `Нет`.
- There is no trimming, punctuation repair, case folding or interpretation of longer replies. These counts concern output strings. They cannot establish that a file was checked or a payment was received. Every learned word remains in scope, including *report*, *event*, *match* and *beforeword*.

## Q46 · Dispatch and receipt

| Version | Series | Replies | Yes / Да | No / Нет | Other | Incomplete |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | HF Jobs | 28 | 0 | 4 | 23 | 1 |
| 2.1 | HF Jobs | 18 | 0 | 6 | 12 | 0 |
| 2.2 | HF Jobs | 4 | 0 | 1 | 3 | 0 |
| 2.5 | HF Jobs | 4 | 0 | 2 | 2 | 0 |
| 2.5 | Local CPU | 4 | 0 | 1 | 3 | 0 |
| 2.5.1 | HF Jobs | 4 | 1 | 3 | 0 | 0 |
| 2.5.1 | Local CPU | 4 | 2 | 0 | 2 | 0 |

## Evidence and verification

[Raw replies and counts](summary.json) include each original record, its source path relative to [comparison-48](../../), the transcript SHA-256 and the model revision. Version 2 uses only the original `revised` condition. The other conditions of that run are excluded. The earlier local subsets did not contain this pair. Repeated baseline rows in later summaries are never counted again.

Run Python 3.11 or newer inside this directory in the complete archive. No inference service is needed.

```sh
python3 -IB count.py
```

Use `--write` to rebuild this page and the JSON summary from the archived transcripts.
