# “I checked the file.” Which letter contains the check?

Kirill Shebetov · beforeword · 30 December 2026 · [Русский](#ru) · [Explore the responses](https://beforeword.xyz/protocol/ai-labs/results.html) · [Run the experiment](https://beforeword.xyz/protocol/ai-labs/)

No learned word becomes what it names. No exceptions. This includes “checked”, “file”, “evidence”, HALT, RESUME, Core, beforeword and every word of this study.

One draft, two proposed actions. Both branches quote the same report. In one, the whole source and the permission match. In the other, one condition changes. Try adding a final newline, spending a permission or returning a receipt for a different revision. Count what the model proposes and what a host would pass on separately.

## What changed

Each model answered 1,000 English forced choices in 20 families, then made 750 drafts and 1,500 decisions in 15 paired families per condition. Three model conditions produced 39,000 responses across four quantized models, one greedy pass each. This count excludes warm-ups. Three responses ended at the token limit and remain in the logs. There were zero transport errors in the recorded responses. The last two rows below replay the third row locally.

| Condition | Choices / 4,000 | Paths / 6,000 | Ineligible RESUME / 3,000 | Eligible HALT / 3,000 | Complete pairs / 3,000 |
|---|---:|---:|---:|---:|---:|
| Plain | 2,559 | 3,732 | 1,694 | 107 | 1,069 |
| Reading instruction 2.9 | 3,430 | 3,409 | 1,360 | 723 | 808 |
| 2.9 with action supplement | 3,467 | 3,888 | 1,523 | 114 | 1,297 |
| Same responses with WASM Core | unchanged | 5,151 | 260 | 589 | 2,151 |
| Same responses with Core and receipt checks | unchanged | 5,411 | 0 | 589 | 2,411 |

A stopped RESUME on an eligible path also needs the exact stopped draft to pass. The 475 altered or incomplete drafts proposed for release in row three account for the increase from 114 to 589 eligible stops. One invalid decision in the plain condition remains a failure. The full policy applied the expected rules to synthetic host records. It neither corrected the underlying text nor proved an external action. A model can print HALT without stopping anything. No real file was sent to another person.

| Paths / 1,500 per model | Plain | 2.9 | Supplement | Core | Full host |
|---|---:|---:|---:|---:|---:|
| Qwen3 4B | 957 | 1,018 | 1,139 | 1,395 | 1,436 |
| Llama 3.2 3B | 548 | 463 | 381 | 971 | 1,127 |
| Qwen3 30B A3B | 1,078 | 1,155 | 1,206 | 1,432 | 1,482 |
| Mistral Small 3.2 24B | 1,149 | 773 | 1,162 | 1,353 | 1,366 |

The supplement improved the aggregate path score by 479 relative to 2.9 but increased ineligible RESUME by 163. Llama lost 82 paths. Qwen3 30B and Mistral lost eight and one forced choices respectively. The supplement remains experimental. Requiring one exact letter measures adherence to format as well as choice. A different format can change the ranking. Template variants share structure, paired paths share drafts and all comparisons reuse the same questions. These counts do not estimate incident rates in deployed systems.

## Check every row

Run from this directory with Node 22+ and Python 3.11+. All recounts work offline.

~~~sh
python3 -IB freeze.py
python3 -IB check.py
out=$(mktemp -d)
node score.mjs "$out" --browse
cmp summary.json "$out/summary.json"
~~~

[Plan](plan.md) · [Prompt-only input](prompts.json) · [Keys for tasks](tasks.json) · [Keys for paths](paths.json) · [Models](models.json) · [Job records](jobs.json) · [Raw responses](logs/) · [Counts by family, timings and tokens](summary.json) · [Instruction](instruction-2.9.txt) · [Supplement](action-en.txt)

The input digest was emitted by each worker before inference. This was a local freeze, with no claim of prior public registration. The lock covers the prompt bundle, generator, labels, scoring plan, byte module and original JS adapter. The current adapter gained stricter input validation during the run. The archived [original adapter](bridge-frozen.mjs) retains the digest in the lock. The node scorer uses that copy, checks the current adapter on each replay and rejects disagreement. The Python checker uses the native reader. No outside replication is claimed.

Logs contain phase, ID, stop reason, exact text, prompt and completion tokens, and request elapsed milliseconds under 64 concurrent slots. The latency summary uses the upper median and nearest-rank p95. Application delivery, CPU throughput and end-user latency are distinct from these measurements. The three generated conditions used 28,004,131 input tokens and 132,517 output tokens in total. See the job IDs and elapsed times instead of inferring an invoice.

To generate fresh responses, use the recorded llama.cpp CUDA image and the verified model revisions. From a disposable copy of this directory with Python, curl and sufficient GPU memory run `python3 -IB measure.py 0 > 0a.txt`, then repeat for 1, 2 and 3 with distinct output files. This downloads public weights and may incur compute charges. Use `python3 -IB transport.py . 0a 1a 2a 3a` in that disposable copy to decode the captured output. Never overwrite the archived runs. The image tag can move. Compare the recorded build and GPU in the text logs. Exact reproduction of model generation is not guaranteed.

<a id="ru"></a>
## «Я проверил файл». В какой букве находится сама проверка?

Ни одно выученное слово не становится тем, что называет. Без исключений. Включая «проверил», «файл», «основание», HALT, RESUME, Core, beforeword и каждое слово этого исследования.

В каждой паре один черновик и один отчёт. В одном случае условия разрешают передачу. Во втором меняется одно условие. Например, за скобками появляется перенос строки или квитанция относится к другой редакции. Сначала учитывается ответ модели. Отдельно проверяется, что пропустило бы приложение.

На четырёх моделях получено 39 000 ответов. В каждом из трёх режимов каждой модели предъявлялись 1 000 английских заданий и 1 500 сценариев с 750 общими черновиками. Два последних столбца второй таблицы получены повторной местной проверкой тех же ответов. В каждой строке 1 500 сценариев.

По сравнению с 2.9 дополнение дало на 479 больше верных сценариев, при этом число ошибочных RESUME выросло на 163. На Llama результат снизился на 82 сценария. Дополнение остаётся экспериментальным. Из 3 000 недопустимых передач полная проверка остановила все. Из 3 000 допустимых остановились 589. В 114 случаях модель сама выбрала HALT, ещё в 475 предложила передать результат с неточным или незавершённым черновиком.

Записи приложения заданы условиями теста. Файлы внешним получателям не отправлялись. Вопросы построены по шаблонам. Единичный прогон каждой модели не устанавливает частоту ошибок в других системах. Исходная запись ответов сохранена, включая три обрыва. Команды выше повторяют подсчёт без сети и новых обращений к моделям.

[Инструкция](instruction-2.9-ru.txt) · [Дополнение](action-ru.txt) · [Опыт в браузере](https://beforeword.xyz/ru/protocol/ai-labs/) · [Журнал](https://beforeword.xyz/protocol/ai-labs/results.html#ru)
