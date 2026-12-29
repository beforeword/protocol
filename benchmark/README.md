# beforeword · Reading benchmark 1.3.0

[English](guides/en.md) · [Русский](guides/ru.md) · [Español](guides/es.md) · [Français](guides/fr.md) · [Deutsch](guides/de.md) · [Português (Brasil)](guides/pt-BR.md) · [Português (Portugal)](guides/pt-PT.md) · [العربية](guides/ar.md) · [हिन्दी](guides/hi.md) · [Bahasa Indonesia](guides/id.md) · [日本語](guides/ja.md) · [한국어](guides/ko.md) · [简体中文](guides/zh-Hans.md) · [繁體中文](guides/zh-Hant.md) · [ไทย](guides/th.md) · [Čeština](guides/cs.md) · [Ελληνικά](guides/el.md) · [עברית](guides/he.md) · [Italiano](guides/it.md) · [Nederlands](guides/nl.md) · [Polski](guides/pl.md) · [Svenska](guides/sv.md) · [Türkçe](guides/tr.md) · [Українська](guides/uk.md) · [Tiếng Việt](guides/vi.md)

Every learned word is conventional. No learned word becomes what it names. This includes every word of the prompt, the answer, any assessment of that answer and the name beforeword.

## What gets compared

In each of 25 editions, the full benchmark records 228 responses. The only comparison is exact string equality where the key specifies a string.

| Track | Per edition | All editions | Operation |
| --- | ---: | ---: | --- |
| `machine` | 180 | 4,500 | Compare 60 labels, 72 stops and 48 continuations |
| `responses` with a string target | 10 | 250 | Compare each completed reply with the specified string, including `""` |
| `responses` with `expected: null` | 38 | 950 | Preserve the reply and completion status without assigning a score |

Keep the 25 editions and the different tasks separate. The cases, pairs and related turns overlap by design. The short test (350 positions) and the Every word module (200 positions under each of two instructions) are separate from the 5,700 full positions.

## Run the benchmark

Use Python 3.10 or newer with the standard library. Verify the files and run the offline tests first.

```sh
python3 -B verify.py
```

To collect replies, start a local server compatible with OpenAI Chat Completions. The default endpoint is `http://127.0.0.1:8080/v1/chat/completions`. Use `--url` for another loopback address. Replace `MODEL` with the model identifier. The runner requests temperature zero, adds no system message or stop strings and never retries. It reads only the prompts and opens a new output file for each run.

```sh
python3 -B run.py --track machine --lang en --model MODEL --out machine.jsonl
python3 -B expanded/score.py en machine.jsonl --out machine-report.json
python3 -B run.py --track responses --lang en --model MODEL --out responses.jsonl
python3 -B expanded/score.py en responses.jsonl --responses --out comparison.json
```

For all editions, use `--lang all` when collecting and `--all` in place of `en` when comparing. For the short test, always use `--lang all`. Each transcript covers one track and one model. Failed or missing replies still count in the denominator wherever there is a specified string. Only a normal completion can match, including when the target is empty. An empty reply reveals no internal process.

- [Full method](expanded/README.md) · [Полная методика](expanded/README.ru.md)
- [Short test](parallel/README.md)
- [Package inventory](manifest.json) · [Changed prompts and identifiers](expanded/errata.json)

## Compatibility

Package 1.3.0 uses expanded benchmark 1.2. The 25 editions retain the prompts, order, identifiers and machine keys of expanded benchmark 1.1. The `responses` track preserves every reply and compares only the ten turns with specified strings per edition. Use the matching keys and software for each version.

The first 15 editions keep their earlier machine prompts and keys. Their short-test items occupy the first 210 rows of the short set. Eight prompt changes in expanded 1.1 have separate identifiers in the [change log](expanded/errata.json). Some copying and counting tasks intentionally retain English quotations. Report only the editions actually run.

## Every word

The `all-words` directory contains two sets of instructions for the same 200 positions and one shared key. Each edition contains four pairs. Send each statement in a fresh request using only `system` and `prompt` as the system and user messages. Save one JSON object per line with at least `id`, `status` and `answer`. Use `ok` only for normal completion. Keep other statuses with their own IDs. Compare each run and instruction separately.

```sh
python3 -B all-words/score.py RESPONSES.jsonl
```

The [recorded trials](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip) include captures and instructions for reproducing their counts. This benchmark package contains no model outputs. Offline tests exercise the software only.
