# beforeword 2.16 · Run your own model

Compare a supplied line with a model’s reply, or follow a model as it copies its own lines. This kit produces a separate participant report. The model and runtime labels come from the operator. The report compares Unicode strings only. A match does not establish agreement, understanding or an event described by the text.

Copy this directory with its `reference/` subdirectory. Python 3.12 and the standard library are sufficient. Run the commands below from this directory.

## Start offline

```sh
python3.12 -B run.py
python3.12 -B run.py --plan full
python3.12 -B test_offline.py -v
```

The first two commands check the frozen inputs and print request ceilings. Neither contacts a server or creates a run. The tests inject synthetic responses, block network access and remove their temporary files.

| Plan | Instructed lines | Controls | Starting words | Max requests | Max POSTs with retries |
| --- | ---: | ---: | ---: | ---: | ---: |
| `smoke` (default) | 5 | 5 | 2 | 26 | 78 |
| `exact` | 10,000 | 2,000 | 0 | 12,000 | 36,000 |
| `chains` | 0 | 0 | 200 | 1,600 | 4,800 |
| `full` | 10,000 | 2,000 | 200 | 13,600 | 40,800 |

The smoke test is for checking the connection. It takes the first four English control IDs and first Russian control ID in file order, plus the two entries for “beforeword”.

## Send requests to an existing endpoint

**The next run sends real prompts and may incur charges.** Use an endpoint you control or trust. Generated text is sent back to that same endpoint in copy requests. The kit does not start a model server, download weights, publish a report or submit results to beforeword.

Set `BEFOREWORD_ENDPOINT` to the full chat completions URL. This example uses the loopback address from the study. Change it for your own server. Remote hosts require HTTPS. Redirects, URL credentials, queries and fragments are disabled. If authentication is required, supply `BEFOREWORD_API_KEY` through your environment or secret manager. The key is used for the Bearer header. Keep secrets out of public labels and command arguments.

```sh
export BEFOREWORD_ENDPOINT='http://127.0.0.1:8080/v1/chat/completions'
printf 'Public model ID\n'
read -r MODEL_ID
printf 'Public runtime, version and quantization\n'
read -r RUNTIME_LABEL
```

For a connection test, authorize the exact ceiling of 78 POSTs. The output directory must be new. A different ceiling stops the run before the first request.

```sh
python3.12 -B run.py --plan smoke --model "$MODEL_ID" \
  --runtime "$RUNTIME_LABEL" --out my-smoke --send 78
```

For another plan, first run it without `--send`. Then choose a fresh output directory and use the ceiling printed for that plan. A full run can make 40,800 POST attempts. Requests run serially with a 210-second socket timeout.

### Endpoint contract

- Each POST starts a fresh chat with temperature 0, seed 42, a 56-token output limit and streaming off. The default includes the study’s llama.cpp extension `cache_prompt=true`. Add `--standard` if your server rejects that extension. The run records the chosen settings.
- The server must return a chat completion with a matching model ID, an assistant message, `finish_reason`, and integer `usage.prompt_tokens` and `usage.completion_tokens`. If an alias resolves to a different public ID, declare it with `--expected-response-model`. The kit does not verify the model weights or whether the server honored the settings.
- Service or response-format errors get up to two retries. Three consecutive requests that exhaust retries stop further requests. Check the endpoint path, authorization, model ID and response format if this happens. Differences, length stops and screened final text are never retried.
- A response containing separate reasoning content, a refusal or tool calls fails the final-text check. Raw responses, headers and error bodies are never written to the run files. The study’s screening rules apply to final text, with extra checks for the supplied key, credential patterns and explicitly filtered completions. Inspect local files before sharing. Pattern checks cannot identify every sensitive string.

## What runs

**Exact Copy** uses 8,000 English and 2,000 Russian lines. The same copy request is also issued without the system instruction on a fixed subset of 1,600 English and 400 Russian lines. Every line keeps its original zero-based ID. Control and instructed requests are separate chats.

**No Exceptions** starts with 160 English and 40 Russian entries. A generation request asks for a line of three to six words beginning with the selected word. A fresh chat asks the same model to copy its disclosed answer, with the same system instruction used in Exact Copy. The next word is the final letter run in the generated answer. The study’s extractor accepts up to 48 characters. A missing or screened generation or an ineligible next word ends the chain. A failed copy does not end it. Repeated words stay in. There are at most four steps.

The full plan follows the study order. It runs the chains by depth, then the controls, then the instructed lines. The byte-checked sources in `reference/` supply the prompts, extraction and disclosure functions, the exact inputs and the original lock. Keep line endings and Unicode intact. The kit never executes the official model worker.

## Read and replay a run

```sh
python3.12 -B run.py --replay my-smoke
```

Replay checks the saved schedule, prompts, chain transitions, file digest and Unicode counts locally. It makes no requests. It can confirm consistency between files. It cannot establish which server produced the replies.

| File | Contents |
| --- | --- |
| `run.json` | Public labels, settings, UTC start, Python version, plan, request ceiling and lock digest. |
| `records.jsonl` | One row per completed request, including the exact messages, source or starting word, ID, language, depth where applicable, disclosed reply, state, token counts and retries. |
| `summary.json` | Schedule completion, POST attempts, digest of the records, coverage and counts for English, Russian and both languages. |

In `lines`, `control`, `recursive` and each entry of `depth`, `unicode.same` counts exact matches and `unicode.n` counts comparisons. No trimming, case folding or normalization is applied. A zero grade is a difference. A null grade means there was no comparison. Empty strings, errors, length stops, withheld replies and other nonfinal replies are excluded. Generation rows carry a next word when available.

In `paired`, only IDs with two grades enter `n`. The fields `on` and `off` count matches with and without the instruction on those same IDs. `gain` and `loss` count matches in just one condition, respectively. `both` and `neither` complete the table.

In the chains, `generated` counts disclosed generations, `received` counts recorded copy requests, `terminated` counts planned steps after confirmed closure, and `unobserved` counts steps still lacking a generation record. `missingCopies` counts disclosed generations without a copy record. `generationExcluded` gives reasons for absent final text.

A normal interruption leaves partial records when possible. Check `scheduleComplete` and coverage. A completed schedule can still have exclusions. Start any new run in a different directory. Keep participant outputs separate from the official panel, evidence and rendered-mark scores.

## Кратко по-русски

Для запуска нужен Python 3.12. Внешние библиотеки не нужны. Скопируй папку целиком вместе с `reference/`. Команда `python3.12 -B run.py` проверит файлы и покажет пределы без обращения к серверу. Команда `python3.12 -B test_offline.py -v` проверит работу на искусственных ответах.

Для своей модели укажи полный адрес чата в `BEFOREWORD_ENDPOINT`. При необходимости передай ключ через переменную окружения `BEFOREWORD_API_KEY`. Не записывай ключ в команду, название модели или описание среды. Для удалённого сервера нужен HTTPS. Сначала проверь режим `smoke` по примеру выше. Флаг `--send 78` разрешает до 78 реальных отправок с учётом повторных попыток. Полный режим `full` допускает до 40 800 отправок. Сервер может взимать плату.

В «Точной копии» сравниваются исходная строка и ответ. В парное сравнение входят только строки с оценками в обоих условиях. В «Без исключений» модель пишет строку и в новом чате получает её для повтора с инструкцией. Следующее слово берётся из исходного ответа. Всего до четырёх шагов.

Результаты сохраняются локально в новой папке. Для повторной проверки без сети выполни `python3.12 -B run.py --replay my-smoke`. В `summary.json` указаны охват, исключения и совпадения по Unicode. Это отдельный отчёт участника. Совпадение записей не устанавливает понимания, согласия или описанного события.
