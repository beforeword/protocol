# beforeword benchmark · 2.14.1 additional runs

The Qwen3 result on both sets was available when this extension was planned. This extension is a descriptive rerun on the original set only. Indices 1, 2 and 4 in [the first panel](../shapes/panel.json) receive the same 2.14.1 system instruction and the same three demonstrations as Qwen3. All 10,000 positions stay in the denominator per checkpoint. Preserve length stops, errors and missing blocks. No quality ratings, no selection of the better reply. A backend error can be retried up to twice. Computation is limited to the existing budget.

После получения двух таблиц Qwen3 в план добавлена проверка 2.14.1 на первом наборе у Mistral, Llama и Gemma. Те же три примера, та же инструкция и те же 10 000 позиций на модель. При обрыве или отсутствии пакета место сохраняется. При технической ошибке допускаются две повторные попытки. Отбор лучшего ответа и оценки содержания не предусмотрены. Работа ограничена имеющимися средствами.

From the study directory, with the original lines.json in the working directory, use one index per process. The final two arguments specify a half-open block range.

~~~sh
python3 -B supplement/copy2141.py 1 0 10
python3 -B supplement/copy2141.py 2 0 10
python3 -B supplement/copy2141.py 4 0 10
~~~
