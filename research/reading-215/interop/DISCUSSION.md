# One range, two different selections

[English checks](README.md) · [Проверка по-русски](README.ru.md) · [Русский текст ниже](#ru)

Draft for discussion by implementers. No submission to a standards body is recorded here.

## A reproducible example

Use two separate, fixed plain text strings, shown in JSON notation so the acute accent is unambiguous. The interval includes its start and excludes its end. Count from zero in logical order.

| Public case | Source | Scalar interval | UTF-8 bytes | UTF-16 units | Selected scalars | Selected bytes |
| --- | --- | --- | --- | --- | --- | --- |
| `split/span/2-4` | `"A😀e\u0301Z"` | [2,4) | [5,8) | [3,5) | U+0065 U+0301 | 65 CC 81 |
| `composed/span/2-4` | `"A😀\u00E9Z"` | [2,4) | [5,8) | [3,5) | U+00E9 U+005A | C3 A9 5A |

All six endpoints agree. The two selections differ. In both sources byte offset 2 and UTF-16 offset 2 are inside the emoji. Both offsets are rejected. The two maps in this exercise come from distinct supplied inputs. No transformations happen during conversion.

## For discussion of draft 00

Would a paired example in the next revision of [the individual Internet-Draft](https://datatracker.ietf.org/doc/draft-shebetov-beforeword-protocol/) clarify what an application can infer from valid offsets? The proposal is to add the two examples above to the recovery discussion. Ask for both recovered slices and compare each with the retained bytes for that source and revision. If the bytes differ, keep both slices available and report the mismatch. The example requires no change to the three wire formats.

## For a Web Annotation comparison

Could two editor teams report how they construct the logical text used by a [Text Position Selector](https://www.w3.org/TR/annotation-model/#text-position-selector)? Document the selected source, revision, decoding, markup removal, newline handling and any transformations before counting. If both prepared texts retain the exact sequences above, compare the table. If an editor transforms one of them, share a separate public example of the resulting text and recount its positions.

The [project’s Community Group proposal](https://github.com/beforeword/protocol/tree/b85edeb86377f6d90afe001dacd60788bf82127a/integrations/standards/community) provides background for a possible non-normative report. No particular Unicode normalization form is inferred from that proposal. The raw scalar probes include positions within grapheme clusters. An editor should distinguish such probes from intended user selections.

<a id="ru"></a>
## Один диапазон, два разных фрагмента

Рабочий текст для обсуждения. Подача в организации по стандартизации здесь не заявляется.

В таблице приведены две самостоятельные строки в записи JSON. Отсчёт ведётся с нуля в логическом порядке. Начало интервала включено, конец исключён. В первой строке после латинской `e` отдельно стоит U+0301. Во второй за U+00E9 стоит `Z`. Начало и конец совпадают во всех трёх системах координат. Выделенные байты различаются. В обеих строках смещение 2 в байтах UTF-8 и смещение 2 в единицах UTF-16 попадают внутрь эмодзи и отклоняются.

### Предложение к обсуждению проекта 00

Стоит ли включить эту пару в раздел о восстановлении исходных байтов [индивидуального Internet-Draft](https://datatracker.ietf.org/doc/draft-shebetov-beforeword-protocol/)? Предлагается извлечь оба фрагмента и сверить каждый с сохранёнными байтами соответствующей строки и её редакции. При расхождении оставить доступными оба фрагмента и указать несовпадение. Все три формата обмена остаются прежними.

### Предложение к обсуждению веб-аннотаций

Две команды редакторов могут независимо описать, как получают логическую последовательность для [Text Position Selector](https://www.w3.org/TR/annotation-model/#text-position-selector). Указать источник, редакцию, декодирование, обработку разметки и переводов строк, а также сделанные до отсчёта преобразования. Если подготовленные строки сохраняют последовательности из таблицы, сверить интервалы. При преобразовании привести отдельный открытый пример полученной строки и заново посчитать позиции.

[Текст предложения Community Group](https://github.com/beforeword/protocol/tree/b85edeb86377f6d90afe001dacd60788bf82127a/integrations/standards/community) задаёт рамки возможного информационного отчёта. В примере нет требования использовать конкретную форму нормализации Unicode. Среди технических проб есть границы внутри графемных кластеров. В редакторе стоит отдельно отмечать диапазоны, которые пользователь выбирает для аннотации.
