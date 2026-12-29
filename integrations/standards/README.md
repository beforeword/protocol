# beforeword/1.0 · Draft for discussion

[Русский](#ru) · [RFCXML v3](draft-shebetov-beforeword-protocol-00.xml) · [Wire specification](../../specification/en-spec.md) · [Reference code](../../core/dist/record.js)

**29 December 2026.** This repository contains an author's technical draft. No submission has been made to the IETF or W3C. No group, adoption, endorsement or standards status is claimed.

## Public implementation challenge

[Implement from the draft](CHALLENGE.md) · [Inputs](lab/inputs.jsonl) · [Expected outputs](lab/expected.jsonl) · [Lab report](REPORT.md) · [Separate session tests](../interop/README.md)

An outside team can implement the maps from the document and 230 public input rows without using project code. The test checks UTF-8 rejection offsets, UTF-16 input, three map forms, scalar spans, inverse boundaries, map validation and exact byte recovery. A new counterexample is welcome even when the team implements only one operation.

For a project-side check, run these commands in this directory. The Python fixture generator reads the XML examples. The Node adapter exercises the local reference implementation. Agreement between those two programs is an internal check. No outside reproduction is claimed.

```sh
python3 -IB lab/vectors.py
python3 -IB lab/verify.py --self-test
node lab/reference.mjs < lab/inputs.jsonl | python3 -IB lab/verify.py -
```

## Check the examples

Run these commands from the repository root. Python 3.11+ and Node.js 22+ suffice for the first check. The second also needs `xml2rfc` on PATH. Tested with 3.35.0.

```sh
python3 -IB integrations/standards/check.py
python3 -IB integrations/standards/check.py --render
```

The first command reads JSON directly from the XML and compares three representations, recovered bytes, scalar boundaries and invalid cases with the JavaScript reference. The second also renders text and HTML offline into a temporary directory. To keep the previews, run the following in this directory.

```sh
mkdir -p preview
xml2rfc --no-network --date 2026-12-29 --cache preview --path preview \
  --text --html draft-shebetov-beforeword-protocol-00.xml
```

## What a formal submission would involve

The source uses `ipr="none"` for local review. The proposed filename and the stream setting are formatting choices. A formal Internet-Draft submission is a separate action. Before uploading anything, the author would review the [IETF author guidance](https://authors.ietf.org/submitting-your-internet-draft), select the applicable IPR declaration and stream, confirm the date, choose a public verification address and run submission checks. The [Datatracker submission tool](https://datatracker.ietf.org/submit/) requests confirmation by email. Local rendering cannot complete that process. Posting an Internet-Draft would still leave adoption and publication as an RFC undecided.

## Suggested W3C Community Group description

**Working name** — Text Selection Coordinates Community Group
**Suggested short name** — `textcoordinates` (availability unchecked)

A reader highlights one symbol in a browser. A text editor counts two UTF-16 units for it. A service stores four UTF-8 bytes. How can all three return to the same span after the document crosses an interface?

The proposed group would bring together browser, editor, accessibility and annotation developers, multilingual readers and implementers. Participants would compare existing approaches, including Web Annotation selectors, LSP positions and beforeword record maps. The first deliverable would be a set of small public fixtures with expected boundaries, round trips and failures. A second would describe when source markup, rendered text and normalized copies require separate identifiers. The group would examine privacy costs of quotes and length patterns. Anyone could contribute an independent implementation or a counterexample without adopting a particular vocabulary.

This is proposed text for discussion. An organizer would first check for existing groups, find people willing to work on the topic, review participation terms and propose the group through W3C. The [W3C Community Group FAQ](https://www.w3.org/community/about/faq/) describes review and the five-person support step. A Community Group can develop reports and tests. W3C standards follow a separate process.

<a id="ru"></a>
## Русский

[Исходный XML](draft-shebetov-beforeword-protocol-00.xml) · [Спецификация](../../specification/ru-spec.md)

**29 декабря 2026 года.** Здесь размещён авторский технический проект. Заявки в IETF и W3C не подавались. Создание группы, одобрение проекта и статус стандарта не заявлены.

### Открытое задание для разработчиков

[Реализовать по проекту](CHALLENGE.ru.md) · [Входные данные](lab/inputs.jsonl) · [Ожидаемые ответы](lab/expected.jsonl) · [Отчёт лаборатории](REPORT.md) · [Отдельная проверка сеансов](../interop/README.ru.md)

Сторонняя команда может реализовать карты по описанию и 230 открытым входным строкам без кода проекта. Проверяются смещения ошибок UTF-8, вход UTF-16, три вида карт, интервалы, обратный поиск границ, проверка карт и точное восстановление байтов. Можно представить контрпример и для одной операции.

Команды в английском разделе выше запускаются из этого каталога. Генератор Python читает примеры из XML. Адаптер Node вызывает реализацию проекта. Совпадение результатов двух программ относится к внутренней проверке. Внешнее воспроизведение не заявлено.

### Как проверить

Из корня репозитория запусти `python3 -IB integrations/standards/check.py`. Нужны Python 3.11 или новее и Node.js 22 или новее. Проверка извлекает JSON из XML и сопоставляет с эталонным кодом три карты, восстановленные байты, границы и случаи отклонения.

Команда `python3 -IB integrations/standards/check.py --render` дополнительно создаёт текст и HTML во временном каталоге без сети. Нужен доступный в PATH `xml2rfc`. Проверено с версией 3.35.0. Для сохранения файлов выполни приведённую выше команду с каталогом `preview`.

### Что потребуется для официальной подачи

В локальном исходнике указан режим `ipr="none"`. Имя файла и параметр потока используются при оформлении. Перед подачей автору нужно сверить [правила IETF](https://authors.ietf.org/submitting-your-internet-draft), выбрать применимые условия о правах и поток, уточнить дату, определить публичный адрес для подтверждения и пройти проверку подачи. [Datatracker](https://datatracker.ietf.org/submit/) запрашивает подтверждение по электронной почте. Локальная сборка этого не выполняет. Даже публикация в качестве Internet-Draft сама по себе не означает принятия проекта или выхода RFC.

### Проект описания W3C Community Group

**Рабочее название** — Text Selection Coordinates Community Group
**Короткое имя** — `textcoordinates` (доступность не проверялась)

Читатель выделил в браузере один символ. В редакторе он занимает две единицы UTF-16, в хранилище — четыре байта UTF-8. Как после передачи между программами вернуться ровно к тому же фрагменту?

Предлагается объединить разработчиков браузеров, редакторов, средств доступности и аннотаций, читателей на разных языках и авторов независимых реализаций. Участники смогут сопоставить селекторы Web Annotation, позиции LSP и карты beforeword. Первый результат — небольшие открытые примеры с ожидаемыми границами, проверкой обратного преобразования и случаями ошибок. Второй — описание ситуаций, когда исходной разметке, отображаемому тексту и нормализованной копии нужны разные идентификаторы. Отдельный вопрос — что о тексте раскрывают цитаты и последовательности длин. Для участия достаточно предложить реализацию или контрпример. Принимать чью-либо терминологию не требуется.

Это текст для обсуждения. Организатору предстоит проверить существующие группы, найти желающих участвовать, сверить условия и отдельно подать предложение через W3C. В [правилах W3C Community Groups](https://www.w3.org/community/about/faq/) описаны рассмотрение и этап поддержки пятью людьми. Такая группа может создавать отчёты и тесты. Для стандартов W3C предусмотрена отдельная процедура.
