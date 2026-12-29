# beforeword · Reading benchmark 1.1

[English](guides/en.md) · [Русский](guides/ru.md) · [Español](guides/es.md) · [Français](guides/fr.md) · [Deutsch](guides/de.md) · [Português (Brasil)](guides/pt-BR.md) · [Português (Portugal)](guides/pt-PT.md) · [العربية](guides/ar.md) · [हिन्दी](guides/hi.md) · [Bahasa Indonesia](guides/id.md) · [日本語](guides/ja.md) · [한국어](guides/ko.md) · [简体中文](guides/zh-Hans.md) · [繁體中文](guides/zh-Hant.md) · [ไทย](guides/th.md) · [Čeština](guides/cs.md) · [Ελληνικά](guides/el.md) · [עברית](guides/he.md) · [Italiano](guides/it.md) · [Nederlands](guides/nl.md) · [Polski](guides/pl.md) · [Svenska](guides/sv.md) · [Türkçe](guides/tr.md) · [Українська](guides/uk.md) · [Tiếng Việt](guides/vi.md)

## Scope

The full benchmark has 25 editions of 228 response positions. Each edition includes 180 machine-scored positions and 48 positions for independent review. Across editions that is 4,500 machine positions and 1,200 review positions. The separate short test has 14 positions per edition, 350 in total. Report the two tests separately and keep each language visible. Sources, prompt sets, exact keys, criteria, a local runner and scoring software are included. No model results are bundled. Rebuilding or testing the software produces no evidence of model quality.

## Start here

Use Python 3.10 or newer with the standard library. In the extracted folder, run the offline checks.

~~~sh
python3 -B verify.py
~~~

For model runs, use a local server compatible with the OpenAI chat completions format, listening at http://127.0.0.1:8080/v1/chat/completions or another loopback address specified with --url. The runner uses no system prompt, no stop strings and no retries. It requests a temperature of zero. Pick one of the language guides above for the commands and replace MODEL with the server's exact model identifier. The runner opens output files exclusively to avoid replacing earlier responses. It reads the prompts without loading the keys.

- [Full test and scoring](expanded/README.md) · [Полная методика](expanded/README.ru.md)
- [Short test](parallel/README.md)
- [Package inventory](manifest.json) · [Manual corrections](expanded/errata.json)

For a single transcript covering the entire machine or manual track, use --lang all for collection and --all in place of the locale when scoring. A missing response stays in the denominator. For the short test use --lang all. Give reviewers the task, its history, the answer and the matching criterion. Keep model identity hidden. Left and right rating files must come from independent reviewers. The turn ID in each guide is an example, not an observed rating.

## Compatibility

The previous 15 editions retain all original machine prompts, decisions, answer keys and identifiers. Their short-test prompts and keys are the first 210 rows of the new short set. The eight changes to the earlier manual prompts are documented separately. Do not score earlier submissions as though the additional languages had been run. Exact copying and letter-count tasks sometimes keep English quotations. Verify locale-specific wording before drawing linguistic comparisons. All editions share cases and are dependent.

An empty answer requires a successful completion with a string of zero characters. An empty response does not establish what happened within a model. The name beforeword and the language of the evaluation remain subject to the same reading protocol.


## Every word | supplementary contrasts

Version 1.2 adds a separate module. The 228 and 14 position tasks and keys are unchanged. Their reported results belong to those exact tasks. Copying a word from a question tests the copy. The scope of the reading rule still covers the entire question, reply, instructions, judgement and beforeword itself. No learned word becomes what it names. The same applies to the words in this note.

The all-words directory contains two sets of instructions for the same 200 positions with a shared key. Each language has four pairs, presented one statement per request. Send the system and prompt fields only as system and user messages, respectively. Keep new requests independent. Write one JSON object per line with at least id, status and answer. Use status ok only after a normal completion. Record failed positions under their own IDs with a non-ok status. The scorer reports per-language and total counts without trimming any character. Evaluate each instruction and run separately.

    python3 -B all-words/score.py RESPONSES.jsonl

The [recorded trials](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip) supply exact captures and instructions to reproduce the reported counts. No model outputs are bundled here.
