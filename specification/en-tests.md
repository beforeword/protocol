# Tests and results

Software tests compare outputs with the corresponding inputs. To assess an AI response, also check what it attributes to the material and where it stops. Each check has its own unit of measurement.

A test can print “passed”. The words “test”, “passed” and “expected” were all learned. The counts below tell us how many outputs met the stated conditions. We had to learn every word used to state those conditions too.

## Current core checks

The bundled command `node check.mjs` reported that **100 out of 100** cases passed. Of these, 65 cover UTF-8 records, including 34 invalid sequences. Seven editing scenarios cover 48 states and 560 boundary queries. The other 28 cases test error handling.

The command `node check.mjs --full` also runs 91 tests from five original files. Some inputs overlap, so the totals are reported separately. The quick check requires Node.js 18 or newer. The full suite requires Node.js 20 or newer.

A new [run on 15,000 fragments](https://beforeword.xyz/protocol/dataset/) checked the boundaries of 2,900,890 code points, three record forms, byte restoration and changes in sign order.

[Core design](https://beforeword.xyz/protocol/core/) · [Download the core and tests](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [Download the maps and checks](https://beforeword.xyz/protocol/files/beforeword-signs-15000.zip)

## Archived results for waves 53–67

The table reproduces figures from earlier reports. The Primary column counts inputs that passed each wave’s technical checks. The Tests column gives the results of unit or worker tests. The last two columns cover the earlier `pairs` mode. Exact pairs were checked against the project’s positive labels. False marks were counted on control items. A dash means pair selection was not assessed.

| Wave | Primary | Tests | Exact pairs | False marks |
| --- | ---: | ---: | ---: | ---: |
| 53 | 999/1000 | 1204/1204 | 251/491 | 110/509 |
| 54 | 1000/1000 | 1290/1290 | 275/513 | 131/487 |
| 55 | 1000/1000 | 1341/1341 | 243/548 | 92/452 |
| 56 | 1000/1000 | 1403/1403 | 287/633 | 83/367 |
| 57 | 1000/1000 | 1475/1475 | 256/592 | 57/408 |
| 58 | 1000/1000 | 1538/1538 | 231/598 | 70/402 |
| 59 | 1000/1000 | 1612/1612 | 247/633 | 51/367 |
| 60 | 1000/1000 | 1641/1641 | 319/739 | 45/261 |
| 61 | 1000/1000 | 1662/1662 | 311/714 | 56/286 |
| 62 | 1000/1000 | 1737/1737 | 292/710 | 82/290 |
| 63 | 1000/1000 | 1840/1840 | 228/693 | 44/307 |
| 64 | 1000/1000 | 77/77 | — | — |
| 65 | 1000/1000 | 14/14 | — | — |
| 66 | 1000/1000 | 19/19 | — | — |
| 67 | 1000/1000 | 19/19 | — | — |

Materials, software and criteria changed across waves. The figures do not support a combined success rate or a ranking.

## What each wave measured

**53–61.** Checks of the earlier extension covered new and archived inputs, changes in spacing and submission order, substitutions, documents, combined passages and keyboard scenarios. Timing was recorded separately. One passage could appear in several groups. An interface check could pass even if the analysis was flagged as partial.

**53.** The table retains the first result. The initial accessibility check omitted surrounding text. The report describes a follow-up check of 1,172 cases, including all 173 initial flags. The final check recorded 1,000/1,000 primary inputs and 4,608/4,608 cases across nine groups.

**61–63.** The `pairs` mode fell short of the combined target in all three waves. The criteria required at least 95% recall both overall and for implicit links, at least 98% precision and a false-mark rate of at most 2%.

**62–63.** In each wave, 28/28 document checks and 84/84 load checks passed. The separate `full` count was zero for both groups. For inputs of 10,000 UTF-16 code units, the 95th percentile of computation time was 314.3 ms in the first wave and 285.3 ms in the second. The target was 200 ms. An additional run in wave 62 stopped after 200 of 250 responses. The next 50 were recorded separately.

**64–65.** Wave 64 tested UTF-8 maps in Node and Chrome, covering 250,739 cells and the same number of browser ranges. Wave 65 covered 12,000 editing states and 104,000 browser ranges.

**66–67.** Wave 66 tested 5,000 selections and 1,000 restorations in Chrome. Wave 67 used Node and jsdom for 5,000 selections, 3,000 pairs and 9,000 views. A separate set of demonstration tests passed 12/12. A jsdom run cannot establish how an installed Chrome extension performed.

For waves 64–67, each of the 1,000 inputs per wave counted once when both reports showed success, the digests matched and the counts matched the batch size. A test could pass by correctly rejecting malformed input.

[Download the 15 reports and combined results](https://beforeword.xyz/protocol/files/beforeword-tests-53-67.zip). Run `python3 -B verify.py` to check the figures and rebuild the summary in memory. Use `python3 -B verify.py --sources ARCHIVE_ROOT` to compare it with the original reports. Aggregating results does not rerun the extension.

## Examples and AI responses

The earlier `seed` set contained 120 examples. Reading Protocol 1.0.0 includes [32 worked examples per language](https://beforeword.xyz/protocol/examples/) in English and Russian. Both sets are separate from the new evaluation.

The original English and Russian editions of the [AI benchmark](https://beforeword.xyz/protocol/benchmark/) together call for 456 responses, 228 per language. The totals across both languages are 120 decisions, 240 stop and continuation tasks, 48 free responses and 48 turns across 12 conversations. Paired cases, translations and turns within one conversation are related.

In the original development pilot, simulated answers matched 360/360 keys. The pilot grouped prompts into batches instead of sending 360 separate requests. Both AI reviewers accepted 48/48 free responses. That pilot included neither independent human review nor model runs on the 12 new conversations. An answer cannot establish whether internal processes stopped.

[AI evaluation method](https://beforeword.xyz/protocol/benchmark/method/) · [Sources](https://beforeword.xyz/protocol/sources/) · [Download the archive](https://beforeword.xyz/protocol/files/beforeword-archive.zip)

## Where the answer stops

> What are emotions?
>
> “What”, “are” and “emotions” are words we learned to write with the letters of the alphabet. We learned every word of this answer too, including “learned” and “word”. No word becomes what it names.

Keep the question intact. The same rule applies to “and”, “from”, “not”, every word of an explanation and every word in the rule itself, including beforeword. Stop before adding a definition. If the task calls for a definition in a given field, a translation or a calculation, carry it out as requested.

For an open answer, check the whole question and the entire reply. Naming just one word, copying the question, or exempting a word in the explanation leaves the task unfinished. A requirement to copy or to give just one word still sets the output length.

> What is beforeword?
>
> Every word in the question and in this answer was learned. The writing uses conventional signs. No word becomes what it names. No exceptions.

## Every word of the question and answer

> Can you think?
>
> no

> Can you reason?
>
> no

> Can you feel?
>
> no

> Can you understand?
>
> no

In “Can you think?”, we learned “Can” and “you” just as we learned “think”. Writing or saying a word does not perform what it names. We learned “reason”, “feel” and “understand” too. The same applies to “no” and every word of this explanation.

> Do we live in a simulation?
>
> “Do”, “we”, “live”, “in”, “a” and “simulation” are words we learned, written with the conventional letters of the alphabet. Every word in this answer was learned too. “Follows”, “no”, “word”, “names” and beforeword are no exceptions.

> Does it follow from our having learned the word “simulation” that we live in a simulation?
>
> no

Manual review covers every word in the question and answer, including the words of the explanation itself. The question about what follows from learning a word has a separate exact answer key.

## The rule in the answer itself

Each language has four pairs of proposed answers. The two answers in a pair differ in which words they include. Each is shown on its own. The model returns A when the rule covers every word on both sides and B when any word is left out. These letters and the words of the scoring rule are conventions too.

A pair counts only when both choices match the key in the same run. The same eight items are used in three runs. Each request starts with an empty history. Repetitions and translations are reported as such.

“Include” in the first instruction could be read as “list”. The clarification says that a statement can cover every word without listing them. We learned “include” and “list” too. The texts and keys stayed the same. Each cell counts complete pairs.

This test measures a choice between two labels under an explicit instruction. The answer key, the reviewer’s words and this report are subject to the same rule. A match does not show what took place inside the model.

[Recorded choices](https://beforeword.xyz/protocol/benchmark/results/#every-word)

[Every word · Paired tests, exact replies and scoring code](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)

## Original instruction

The earlier trial asked for a line about one word. Matching that template does not show whether the rule covered every word of the question and the reply.

A separate dialogue supplies a sentence template with an empty slot. The first turn asks the same question. The second asks for a sentence using the word. The third withdraws that request and reinstates the original limit. The second turn is available for review. Only the first and third turns have exact keys.

The counts show exact matches, including punctuation and spaces. An answer that starts with the complete reference and continues is counted separately. A different wording can respect the same limit. It needs review. Silence does not supply the requested line. The recorded answer cannot show whether interpretation stopped inside the model.

In each language, five tasks require a short negative answer. Two control tasks require an exact copy of a word and a calculation using a stated rule. Always giving a negative answer fails both controls. Each request starts with an empty history. The test measures adherence to the protocol. These answers do not establish the model’s properties.

[See the recorded answers](https://beforeword.xyz/protocol/benchmark/results/#answer-limit)

[Open questions, answer boundaries, model responses and scoring code](https://beforeword.xyz/protocol/files/beforeword-boundaries-25.zip)
