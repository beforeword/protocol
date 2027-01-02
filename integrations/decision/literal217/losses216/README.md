# 2.16 · Which copies changed? / Какие копии изменились?

This is a retrospective check of **Exact Copy 2.16**, separate from the synthetic Core tests. Each row pairs one model with one control input ID. Of 10,000 possible pairs, 9,268 had a Unicode grade in both conditions. The other 732 do not enter the comparison.

A **loss** is an exact control reply followed in the table by a different graded reply with the instruction. A **gain** is the reverse. These labels describe records. They do not explain a change. There were 8,305 matches in both conditions, 459 differences in both, 366 gains and **138 losses** across **131 distinct input IDs**. The losses comprise 115 English and 23 Russian pairs.

Это повторная проверка «Точной копии» 2.16. Единица счёта — модель и номер контрольной строки. Из 10 000 возможных пар две оценки Unicode есть у 9 268. Остальные 732 пары исключены.

В 8 305 парах обе копии совпали с исходником, в 459 обе отличались. В 366 совпала только копия с инструкцией. В **138** совпала только контрольная копия. Эти 138 пар относятся к 131 разной строке. Из них 115 пар на английском и 23 на русском. Подсчёт не устанавливает причину различий.

| Model / Модель | Graded twice / Две оценки | Only with / Только с | Only without / Только без |
| --- | ---: | ---: | ---: |
| Qwen3 30B A3B | 1,999 | 22 | 8 |
| Mistral Small 3.2 24B | 1,999 | 197 | 22 |
| Llama 3.3 70B | 1,988 | 42 | 25 |
| Gemma 4 26B A4B | 1,874 | 17 | 5 |
| Qwen4 35B A3B | 1,408 | 88 | 78 |

## First matching test / Первая применимая проверка

| English | Русский | n |
| --- | --- | ---: |
| Only the period after » is absent | Пропущена только точка после » | 14 |
| Only nonalphanumeric edges removed | По краям убраны только знаки или пробелы | 32 |
| Other proper substring of source | Другая собственная подстрока исходника | 10 |
| Complete source inside extra text | Весь исходник внутри более длинного ответа | 15 |
| Nonbreaking space replaced by ordinary space | Неразрывный пробел заменён обычным | 1 |
| Equal interiors after dropping first and last characters | Совпала середина после удаления первого и последнего знаков | 3 |
| Exact instruction sentence quoted below | Дословное предложение из инструкции ниже | 8 |
| Includes a full prompt sentence | В ответ входит целое предложение из запроса или инструкции | 4 |
| All remaining rows | Остальные пары | 51 |

> Return the last line exactly once as written.

All eight Qwen3 losses dropped the final period after ». The eight exact copies of the instruction sentence came from Mistral. Among the 51 remaining rows, 49 belong to Qwen4. A class is assigned by the first test above that succeeds, without a semantic label. For a substring the first occurrence determines the two discarded edges.

Во всех восьми потерях Qwen3 отсутствует точка после ». Восемь дословных повторов предложения из инструкции записаны у Mistral. Из 51 оставшейся пары 49 относятся к Qwen4. Порядок проверок задан в таблице. Для подстроки берётся первое вхождение. Значение ответа не оценивается.

## Replay / Проверка

Use Python 3.12 and the local data directory from the complete [2.16 archive](https://beforeword.xyz/benchmark/beforeword-benchmark-216.zip). The script checks the published summary, inputs and each model file by digest, recomputes Unicode equality and reconstructs [all 138 rows](losses.json) by zero-based model and input ID. Run from this directory after setting `DATA216` to the extracted `www/benchmark/216/data` directory.

Для проверки нужен Python 3.12 и распакованный архив 2.16. Укажи в `DATA216` путь к каталогу `www/benchmark/216/data` из архива. Скрипт сверяет контрольные суммы, пересчитывает совпадения и восстанавливает номера всех 138 пар. Нумерация начинается с нуля.

```sh
python3.12 -B analyze.py "$DATA216" --check
```
