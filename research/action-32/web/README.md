# Decision results

[Русский](#ru) · [Study design](../plan.md) · [Earlier comparison](../../action-31/web/)

Build from the repository root with Python 3.11+ and the standard library. The optional DOM check requires Node.js 22+ and jsdom 26.1 on the module search path.

```sh
python3 -IB research/action-32/web/build.py research/action-32/summary.json ./report
node research/action-32/web/test.cjs research/action-32/summary.json ./report
```

The build validates the supplied summary, the eligible and denied counts in `../invalid.json` and the earlier public `research/action-31/summary.json`. The new draw compares `prior` and `revision`. The previous held-out comparison uses the archived `prior` and `candidate` alongside `repeat`. The public comparison uses the archived `archive` and `previous` alongside `public`. Transition counts compare the original public baseline with revision 2. The independent local operation counts each fresh path once.

The generator reads six UTF-8 files from `../en` and `../ru` and verifies the English inputs against `../lock.json`. Both pages include the original bytes for offline downloads. The English instructions were used in the runs. The Russian edition is a translation.

The output files `en.html` and `ru.html` are self-contained. Without JavaScript the page shows all five comparisons. The model selector preserves open details when JavaScript runs. The pages link to `/protocol/ai-labs/decisions/summary.json` and `/protocol/ai-labs/decisions/beforeword-decision.zip`. The build does not package or publish those files. Tests compare a fresh temporary build with the supplied directory and check both languages, all metrics, the six texts, link targets and six malformed inputs.

<a id="ru"></a>

## Результаты проверки решений

Команды выше запускаются из корня репозитория. Для сборки нужна стандартная библиотека Python, для теста интерфейса — Node.js и jsdom. Генератор сверяет обе сводки, число остановок в `../invalid.json` и контрольные суммы английских инструкций. На новых данных сравниваются два прогона. На прежних закрытых и открытых примерах к архивным результатам добавляется прогон второй редакции. Изменения на открытых данных считаются от исходного прогона 2.9 с дополнением. Локальное извлечение учитывается отдельно.

В каждую страницу встроены шесть текстов для скачивания без сети. В прогонах применяли английские инструкции. Русские тексты даны для чтения. Без JavaScript видны все пять вариантов сравнения. Скрипт создаёт только `en.html` и `ru.html`. Сводка JSON и архив ZIP размещаются отдельно.
