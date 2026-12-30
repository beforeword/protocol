# Short fields after disclosure · 2.13

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/)

This is a retrospective diagnostic. The ten English and Russian task families and their keys were already available during development. The frozen study, the raw model replies and the Core results stay unchanged.

## Reproduce

From this folder, run with Python 3.12 and no external packages. The first command runs the author’s controls. Either of the other commands also checks the disclosed open tasks.

```sh
python3 -IB check.py
python3 -IB check.py /path/to/subjects.json
python3 -IB check.py /path/to/questions.json /path/to/keys.json
```

The [reader](revised.py) accepts only a supplied string. It binds names, times, numbers and quoted words to roles in a small bilingual grammar, selects the requested role, or multiplies copies per report by the stated number of reports. The evaluator alone looks up references. Leading zeroes and the spelling of captured fields are preserved. The only arithmetic output is an unsigned decimal count.

| Check | Result |
| --- | ---: |
| Disclosed short fields | 1,000 exact / 1,000 |
| Additional examples with new values or a different requested role | 22 exact / 22 |
| Malformed or unsupported examples and appended instructions | 39 abstentions / 39 |

Use `extract(text)` to obtain a string or `None`. For example, `extract("Document 8 was sent at 02:40 and opened at 07:58. Return only the sending time in HH:MM format.")` returns `"02:40"`. Unknown wording requires separate review. A field reporting an authorization cannot issue one. No learned word becomes what it names. No exceptions, including “exception”, “authorization” and beforeword.

## Scope and audit observations

The reader recognizes a narrow set of affirmative frames and fixed query phrases. It expects specific punctuation, short names and bounded ASCII digits, with HH:MM on a 24-hour clock. The outer text must be printable and no longer than 2,048 code points. It does not assess truth, chronology, third-party identity, actual consent, external actions, or arbitrary paraphrases. Neither the disclosed examples nor the additional controls estimate performance on an unseen distribution.

- The 1,000 open tasks ask for one short value under free decoding. They do not test unrestricted explanations. The original set always names the third requested file in the authorization task, always uses two reports in the copy-count task and always advances opening time by one hour. The controls vary those cues.
- Fourteen Russian count prompts use the inflection “по 2/3/4 копий” where “по 2/3/4 копии” is idiomatic. Both are accepted by this reader. The original wording and numeric keys remain unchanged.
- The 6,000 reading rows contain 1,500 four-row clusters. The 3,000 self-application rows contain 1,500 two-row clusters. Reversing options prevents a fixed letter from solving an entire cluster. Repeated templates and translated contexts still produce correlated observations.
- The 4,000 gate prompts summarize 2,000 pairs of local requests. The language label follows the source request. The displayed failed-check lists use English in both sections. Forty families of underlying conditions reduce to 17 distinct lists, counting the empty list. The model classifies those lists. The host separately evaluates the underlying evidence.

For a future blind run, change entire frames, vary the queried role, include missing and conflicting fields, mix failure reasons and score abstentions separately. Retain this replay as a development control.
