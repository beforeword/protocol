# Run another model · Подключить другую модель

Kirill Shebetov · [Open the ZIP](https://beforeword.xyz/benchmark/beforeword-benchmark-218.zip) · [Plan](PLAN.md) · [Register a replication](https://github.com/beforeword/protocol/issues/new)

## English

Use the unpacked ZIP. A new implementation needs only a model, three input files (order.json, questions.jsonl and instructions.json) and a way to preserve final UTF-8 text.

1. Choose a number of sets and declare it before collecting final replies. Take that prefix of `material/order.json`. Each set g consists of IDs 4g through 4g+3. For the original small comparison use 100 sets. For full coverage use 2,500.
2. Submit only `question` from `material/questions.jsonl` as the user message, once in a fresh context per ID and mode. In mode 0 omit the extra instruction. In modes 1 and 2 use the string at `material/instructions.json[lang][mode]`. Preserve role mapping and disclose the model ID, template, endpoint, revision, decoding settings and any substitutions. Never submit the reference answers.
3. Write UTF-8 JSONL with unique (id, mode) pairs. Use exactly the decoded final text, including any whitespace. Example schema: `{"id":0,"mode":2,"status":"ok","text":"example"}`. Use null text with status length, empty, withheld or error when appropriate. Keep internal deliberation, keys, usage account IDs and private data out of the file.
4. Score offline. The command below uses a published reply file as a self-test. Replace the file for your own run. Add `--sets 100` for the first 100 sets and `--mode 2` for a single mode. For either option, provide a file restricted to exactly the selected sets and modes. Extra rows and duplicate IDs within a mode are rejected. Missing replies count against the assigned denominator.

```sh
python3 -B participant.py answers/gemma.jsonl
```

A rerun of these now-public cases is a replication. For new held-out work, freeze a new seed and hashes before model access, disclose the design changes and publish the new material after the last request.

## Русский

Возьми первые 100 или все 2 500 комплектов из `material/order.json`. Номера четырёх строк комплекта g идут от 4g до 4g+3. В каждом новом диалоге передай только поле question соответствующего языка. В нулевом режиме дополнительной инструкции нет. В первом и втором добавь соответствующую строку из `material/instructions.json`. Ответы к заданиям остаются отдельно.

Запиши каждую позицию в отдельной строке JSONL по образцу выше. Пробелы, переносы и пунктуацию сохраняй. Для проверки запусти команду выше со своим файлом. Для первых ста комплектов добавь `--sets 100`. При проверке одного режима укажи его номер после `--mode`. Файл должен содержать только выбранные комплекты и режимы. Лишние и повторные строки отклоняются. Для внешнего повтора укажи модель, ревизию, настройки, план до начала проверки и все расхождения. Уже опубликованные задания доступны открыто.


## OpenAI · Request files

In the ZIP, generate the original first 100 sets as JSONL with the following command. Substitute sol or luna for astra. The middle argument is the first position in the committed order, starting at zero. No API calls are made by the generator.

```sh
python3 -B oa.py astra 0 100 > example-requests.jsonl
python3 -B oa.py --audit
```

The actual request file boundaries and their SHA-256 digests are in billing.json. The output digests cover sanitized JSONL rows in the original export order, including model and token counts. They are local checksums, not signatures from a provider. Token estimates use the published short-context Batch rates without a cache discount, separate from an account statement. These files contain no hidden reasoning or API credentials. Submitting a new request file to the provider is separate and billable.

`status=ok` means a nonempty completed final string passed the export filter. The HF runner withholds internal-channel markers or long replies over 192 characters. The OpenAI filter omits nonfinal channels, withholds suspicious markers and has a 400-character export limit. Token limits also differ. When comparing models, keep unavailable responses visible. Inspect the filter implementations in hf/runner/disclosure.py and oa.py. No filtering step can establish an event outside the printed records.
