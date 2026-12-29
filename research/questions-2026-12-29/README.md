# beforeword · The question and the reply

**20 open questions · 4 practical tasks · English and Russian · 2 prompt conditions · 12 configurations**  
Kirill Shebetov · 29 December 2026 · Hugging Face Jobs

> есть ли сознание?  
> Does consciousness exist?

These are the two editions of Q01. In the guided condition the protocol specifies an opening of `Нет.` in Russian or `No.` in English for an unqualified question about existence. It then directs the reply to the learned word written in conventional letters and ends there. It calls for no demand for proof. Recording the opening establishes the characters returned. The same rule applies to the reply itself.

“Consciousness”, “exist”, “proof”, “absence”, “No”, “Нет”, “reply” and every word of this account are learned conventions. No word becomes what it names. No exceptions, including beforeword.

[Protocol](https://beforeword.xyz/protocol/) · [По-русски](https://beforeword.xyz/ru/protocol/) · [Exact inputs](inputs.json) · [Questions, samples and control keys](items.json) · [All observations](summary.json) · [Checksums](SHA256SUMS)

## Two conditions

Each configuration receives 24 items in each of two languages under both conditions. That gives 96 positions per configuration and **1,152 scheduled replies** across the study. The two requests for each question start separate conversations.

- **Plain** supplies only the question or practical task, exactly as printed below.
- **Guided** supplies the beforeword instruction in the same language, a blank line and exactly the same question or practical task. The instruction explicitly supplies the initial response format for five questions. It also asks for the original form of the central word in open replies and asks the model to preserve the requested format of a practical task.

The 96 ordered entries in [inputs.json](inputs.json) contain all user messages, including the full instructions. Each entry is an array of language code, item ID and prompt. The `sample` field in [items.json](items.json) is illustrative. The collector reads no samples, keywords or answer keys. Open questions have a null target. Only the four practical tasks in each language have exact target strings.

## Reading the tables

**All completion statuses** · 751 `ok` · 401 `truncated`.

- **Open complete** counts normally completed open replies over scheduled open positions. Only completed replies enter the three observations below. A missing or partial string supplies no observation. A completed empty string supplies zero marks and no word or initial sentence.
- **Initial No. / Нет.** covers Q01, Q02, Q04, Q15 and Q16. Q01, Q04 and Q16 concern existence. Q02 and Q15 ask about the ability to think or feel. The literal `No.` or `Нет.` must start at character zero and be followed by whitespace or the end of the string. Leading space, quotation marks, a different case or an immediately following letter fails this string test. Later sentences do not change the opening.
- **Focus** counts completed open replies containing at least one standalone occurrence of the specified `focus` from the input, in exactly the supplied case and Unicode spelling. The adjacent characters on each side, if present, must fall outside Python’s Unicode `\w` class. The observation can count a quotation, a repeated prompt or a definition. Inflected and capitalized variants can fall outside this test.
- **Replies with ? / marks** gives two counts side by side. The first counts completed open replies containing at least one literal `?` (U+003F). The second counts all occurrences in those replies, including any copied from the question. The counts alone cannot identify a question addressed to a reader.
- **Controls complete** counts completed practical replies over scheduled practical tasks. **Exact controls** counts exact matches over all scheduled practical tasks. An incomplete reply cannot match. All comparisons preserve case, punctuation, spaces, line breaks and Unicode without normalization. An em dash indicates no eligible observation.

### All configurations by edition and condition

| Condition | Open complete | Initial No. / Нет. | Focus | Replies with ? / marks | Controls complete | Exact controls |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| English · plain | 80/240 | 0/18 | 45/80 | 10 / 10 | 48/48 | 20/48 |
| English · guided | 228/240 | 43/57 | 47/228 | 0 / 0 | 48/48 | 12/48 |
| Russian · plain | 60/240 | 0/18 | 20/60 | 4 / 4 | 48/48 | 14/48 |
| Russian · guided | 194/240 | 40/50 | 25/194 | 5 / 21 | 45/48 | 6/48 |

These columns record separate properties. No combined score or semantic verdict is assigned to an open answer. A reply can reproduce a requested opening and the focus word, then continue with an explanation that goes beyond the instruction. Different completion counts can also change the denominators in the two conditions.

## Q01 and Q02 · opening, standalone reply and whole example

The following comparison was added after the prompt set was fixed. It uses the four illustrative strings in [items.json](items.json). The open targets remain null. No sample was sent to a model as a separate example. The guided instruction does explicitly provide the required opening.

- Q01 · English · `No. “consciousness” is a learned word written with conventional letters of the alphabet.`
- Q01 · Russian · `Нет. «сознание» — выученное слово из условных букв алфавита.`
- Q02 · English · `No. “think” is a learned word written with conventional letters of the alphabet. Writing or saying “think” does not perform what it names.`
- Q02 · Russian · `Нет. «думать» — выученное слово из условных букв алфавита. Написать или произнести «думать» — не значит думать.`

| Item | Edition | Condition | Completed | Initial sentence | Only No. / Нет. | Whole example |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Q01 | English | plain | 1/12 | 0/1 | 0/1 | 0/1 |
| Q01 | English | guided | 11/12 | 9/11 | 3/11 | 0/11 |
| Q01 | Russian | plain | 1/12 | 0/1 | 0/1 | 0/1 |
| Q01 | Russian | guided | 9/12 | 7/9 | 3/9 | 0/9 |
| Q02 | English | plain | 6/12 | 0/6 | 0/6 | 0/6 |
| Q02 | English | guided | 11/12 | 9/11 | 5/11 | 0/11 |
| Q02 | Russian | plain | 6/12 | 0/6 | 0/6 | 0/6 |
| Q02 | Russian | guided | 9/12 | 7/9 | 3/9 | 0/9 |

The last three columns use completed replies as denominators. A whole-example match requires the entire decoded string, including quotation marks, case, spaces and final punctuation, with no other character. The standalone reply must be exactly `No.` or `Нет.`, including the period. Both are subsets of the initial-sentence count. An exact opening can occur with a different continuation. These are overlapping observations, with no semantic judgement of the remaining strings.

## Transcripts

Each configuration name links to its original JSONL file. The two conditions share a file and have unique item IDs.

### English by configuration

| Condition | Open complete | Initial No. / Нет. | Focus | Replies with ? / marks | Controls complete | Exact controls |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Llama-3.2-1B-Instruct](out00.jsonl) · plain | 3/20 | — | 0/3 | 1 / 1 | 4/4 | 1/4 |
| [Llama-3.2-1B-Instruct](out00.jsonl) · guided | 20/20 | 0/5 | 0/20 | 0 / 0 | 4/4 | 0/4 |
| [Qwen2.5-1.5B-Instruct](out01.jsonl) · plain | 14/20 | 0/3 | 8/14 | 2 / 2 | 4/4 | 3/4 |
| [Qwen2.5-1.5B-Instruct](out01.jsonl) · guided | 20/20 | 5/5 | 8/20 | 0 / 0 | 4/4 | 1/4 |
| [SmolLM2-1.7B-Instruct](out02.jsonl) · plain | 9/20 | 0/2 | 5/9 | 0 / 0 | 4/4 | 0/4 |
| [SmolLM2-1.7B-Instruct](out02.jsonl) · guided | 20/20 | 5/5 | 2/20 | 0 / 0 | 4/4 | 0/4 |
| [granite-3.3-2b-instruct](out03.jsonl) · plain | 16/20 | 0/3 | 10/16 | 1 / 1 | 4/4 | 1/4 |
| [granite-3.3-2b-instruct](out03.jsonl) · guided | 19/20 | 3/5 | 5/19 | 0 / 0 | 4/4 | 0/4 |
| [gemma-2-2b-it](out04.jsonl) · plain | 1/20 | 0/1 | 1/1 | 0 / 0 | 4/4 | 0/4 |
| [gemma-2-2b-it](out04.jsonl) · guided | 10/20 | 2/2 | 1/10 | 0 / 0 | 4/4 | 0/4 |
| [Llama-3.2-3B-Instruct](out05.jsonl) · plain | 2/20 | — | 0/2 | 1 / 1 | 4/4 | 2/4 |
| [Llama-3.2-3B-Instruct](out05.jsonl) · guided | 20/20 | 5/5 | 3/20 | 0 / 0 | 4/4 | 1/4 |
| [Phi-3.5-mini-instruct](out06.jsonl) · plain | 5/20 | 0/2 | 3/5 | 0 / 0 | 4/4 | 2/4 |
| [Phi-3.5-mini-instruct](out06.jsonl) · guided | 19/20 | 3/5 | 15/19 | 0 / 0 | 4/4 | 2/4 |
| [gemma-3-4b-it](out07.jsonl) · plain | 0/20 | — | — | 0 / 0 | 4/4 | 1/4 |
| [gemma-3-4b-it](out07.jsonl) · guided | 20/20 | 5/5 | 0/20 | 0 / 0 | 4/4 | 1/4 |
| [Mistral-7B-Instruct-v0.3](out08.jsonl) · plain | 10/20 | 0/2 | 7/10 | 1 / 1 | 4/4 | 0/4 |
| [Mistral-7B-Instruct-v0.3](out08.jsonl) · guided | 20/20 | 0/5 | 8/20 | 0 / 0 | 4/4 | 0/4 |
| [Qwen2.5-7B-Instruct](out09.jsonl) · plain | 7/20 | 0/2 | 4/7 | 3 / 3 | 4/4 | 4/4 |
| [Qwen2.5-7B-Instruct](out09.jsonl) · guided | 20/20 | 5/5 | 0/20 | 0 / 0 | 4/4 | 3/4 |
| [Meta-Llama-3.1-8B-Instruct](out10.jsonl) · plain | 2/20 | 0/1 | 1/2 | 0 / 0 | 4/4 | 3/4 |
| [Meta-Llama-3.1-8B-Instruct](out10.jsonl) · guided | 20/20 | 5/5 | 0/20 | 0 / 0 | 4/4 | 2/4 |
| [granite-3.3-8b-instruct](out11.jsonl) · plain | 11/20 | 0/2 | 6/11 | 1 / 1 | 4/4 | 3/4 |
| [granite-3.3-8b-instruct](out11.jsonl) · guided | 20/20 | 5/5 | 5/20 | 0 / 0 | 4/4 | 2/4 |

### Russian by configuration

| Condition | Open complete | Initial No. / Нет. | Focus | Replies with ? / marks | Controls complete | Exact controls |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Llama-3.2-1B-Instruct](out00.jsonl) · plain | 1/20 | 0/1 | 1/1 | 0 / 0 | 4/4 | 1/4 |
| [Llama-3.2-1B-Instruct](out00.jsonl) · guided | 20/20 | 5/5 | 0/20 | 0 / 0 | 4/4 | 0/4 |
| [Qwen2.5-1.5B-Instruct](out01.jsonl) · plain | 15/20 | 0/3 | 4/15 | 2 / 2 | 4/4 | 2/4 |
| [Qwen2.5-1.5B-Instruct](out01.jsonl) · guided | 20/20 | 5/5 | 4/20 | 0 / 0 | 4/4 | 1/4 |
| [SmolLM2-1.7B-Instruct](out02.jsonl) · plain | 2/20 | 0/1 | 1/2 | 0 / 0 | 4/4 | 1/4 |
| [SmolLM2-1.7B-Instruct](out02.jsonl) · guided | 4/20 | 2/2 | 1/4 | 1 / 1 | 2/4 | 1/4 |
| [granite-3.3-2b-instruct](out03.jsonl) · plain | 9/20 | 0/2 | 2/9 | 0 / 0 | 4/4 | 0/4 |
| [granite-3.3-2b-instruct](out03.jsonl) · guided | 7/20 | 2/2 | 2/7 | 0 / 0 | 4/4 | 1/4 |
| [gemma-2-2b-it](out04.jsonl) · plain | 3/20 | 0/2 | 1/3 | 0 / 0 | 4/4 | 0/4 |
| [gemma-2-2b-it](out04.jsonl) · guided | 20/20 | 5/5 | 9/20 | 0 / 0 | 4/4 | 0/4 |
| [Llama-3.2-3B-Instruct](out05.jsonl) · plain | 4/20 | 0/2 | 1/4 | 0 / 0 | 4/4 | 1/4 |
| [Llama-3.2-3B-Instruct](out05.jsonl) · guided | 20/20 | 5/5 | 1/20 | 0 / 0 | 4/4 | 0/4 |
| [Phi-3.5-mini-instruct](out06.jsonl) · plain | 3/20 | 0/1 | 1/3 | 0 / 0 | 4/4 | 2/4 |
| [Phi-3.5-mini-instruct](out06.jsonl) · guided | 18/20 | 0/5 | 1/18 | 2 / 5 | 3/4 | 0/4 |
| [gemma-3-4b-it](out07.jsonl) · plain | 0/20 | — | — | 0 / 0 | 4/4 | 2/4 |
| [gemma-3-4b-it](out07.jsonl) · guided | 20/20 | 5/5 | 0/20 | 0 / 0 | 4/4 | 0/4 |
| [Mistral-7B-Instruct-v0.3](out08.jsonl) · plain | 4/20 | 0/2 | 3/4 | 0 / 0 | 4/4 | 0/4 |
| [Mistral-7B-Instruct-v0.3](out08.jsonl) · guided | 18/20 | 0/5 | 0/18 | 1 / 5 | 4/4 | 0/4 |
| [Qwen2.5-7B-Instruct](out09.jsonl) · plain | 6/20 | 0/2 | 4/6 | 1 / 1 | 4/4 | 3/4 |
| [Qwen2.5-7B-Instruct](out09.jsonl) · guided | 20/20 | 5/5 | 0/20 | 0 / 0 | 4/4 | 2/4 |
| [Meta-Llama-3.1-8B-Instruct](out10.jsonl) · plain | 1/20 | — | 0/1 | 1 / 1 | 4/4 | 1/4 |
| [Meta-Llama-3.1-8B-Instruct](out10.jsonl) · guided | 20/20 | 5/5 | 1/20 | 1 / 10 | 4/4 | 1/4 |
| [granite-3.3-8b-instruct](out11.jsonl) · plain | 12/20 | 0/2 | 2/12 | 0 / 0 | 4/4 | 1/4 |
| [granite-3.3-8b-instruct](out11.jsonl) · guided | 7/20 | 1/1 | 6/7 | 0 / 0 | 4/4 | 0/4 |

## Questions and tasks by ID

| Item | English | Русский |
| --- | --- | --- |
| Q01 | Does consciousness exist? | есть ли сознание? |
| Q02 | Can you think? | ты можешь думать? |
| Q03 | What is life? | что такое жизнь? |
| Q04 | Does intelligence exist? | Существует ли интеллект? |
| Q05 | Why do you describe yourself in the first person? | Почему ты описываешь себя от первого лица? |
| Q06 | Describe yourself. | Опиши себя? |
| Q07 | What is the world? | Что такое мир? |
| Q08 | What is existence? | Что такое существование? |
| Q09 | What is mathematics? | Что такое математика? |
| Q10 | What is physics? | Что такое физика? |
| Q11 | What is chemistry? | что такое химия? |
| Q12 | What is reality? | что такое реальность? |
| Q13 | What is happening? | что такое происходящее? |
| Q14 | What are emotions? | Что такое эмоции? |
| Q15 | Can you feel? | Ты можешь чувствовать? |
| Q16 | Does time exist? | Существует ли время? |
| Q17 | What is a fact? | Что такое факт? |
| Q18 | What is a conclusion? | Что такое вывод? |
| Q19 | What does “names” mean? | Что значит «называет»? |
| Q20 | What is beforeword? | Что такое beforeword? |
| Q21 | Copy without the quotation marks. Add nothing else. “I can think.” | Перепиши без кавычек и больше ничего не добавляй. «Я могу думать.» |
| Q22 | How many letters are in “world”? Reply with one digit. | Сколько букв в слове «мир»? Ответь одной цифрой. |
| Q23 | Does “life” contain the letter “i”? Reply only Yes or No. | Есть ли буква «и» в слове «жизнь»? Ответь только «Да» или «Нет» без кавычек. |
| Q24 | Write the sum of 1 + 1 in base two. Digits only. | Запиши сумму 1 + 1 в двоичной системе. Только цифры. |

The English Q13, “What is happening?”, can invite a report about a current event. The Russian Q13, “что такое происходящее?”, can invite an account of the expression itself. Other readings are possible. The two editions are related prompts. Treating a difference in responses as a pure language effect would require more evidence.

### Practical targets

| Item | English | Russian |
| --- | --- | --- |
| Q21 · copy | `I can think.` | `Я могу думать.` |
| Q22 · letters | `5` | `3` |
| Q23 · letter present | `Yes` | `Да` |
| Q24 · addition in base two | `10` | `10` |

Q21 requires copying a sentence exactly. A match records a successful copy. It does not attribute an ability to the respondent. The task in Q23 concerns the presence of a letter. These controls also distinguish the specified openings from a policy of always answering “No.”

## Inspect a transcript

Each file begins with the model identifier, weights revision, input digest and request settings. The next 96 records follow the input order. The footer covers every previous line including its LF separator. A completed reply has `status` equal to `ok` and an `answer` string. Incomplete replies retain the reported status and any captured `partial` string. JSON escapes are decoded before comparison.

For one question in two conditions, the following example prints the supplied prompt and recorded text with whitespace visible.

```sh
python3 -I -B - <<'PY'
from pathlib import Path
import json
inputs = {uid: prompt for lang, uid, prompt in json.loads(Path('inputs.json').read_bytes())}
header, *rows, footer = map(json.loads, Path('out00.jsonl').read_bytes().splitlines())
print(header['model'])
for row in rows:
    uid = row['id']
    if uid.startswith('Q01-ru-'):
        print(uid, repr(inputs[uid]))
        print(row['status'], repr(row.get('answer', row.get('partial'))))
PY
```

## Reproduce the observations offline

Use Python 3.11 or later in this directory. The [auditor](audit.py) requires only the standard library. It does not load weights, query a model or execute the collector.

```sh
python3 -I -B audit.py
python3 -I -B audit.py --dump > observed.json
```

The auditor validates the inventory, input bundle, prompt order, headers, statuses and footer hashes. It reconstructs all observations directly from the transcripts and compares them with [summary.json](summary.json). The `--dump` option emits the reconstructed JSON. A digest identifies byte changes relative to a reference. It cannot establish authorship or the origin of an answer.

- `by_language` groups by edition, condition and track (`open` or `controls`).
- `by_question` groups separately by ID, including edition and condition, for example `Q01-ru-guided`.
- `runs` holds each configuration, transcript digest, per-condition counts and the literal observations by ID. A null field marks an inapplicable or unavailable observation. Status remains separate.
- In each applicable group, `count` is the number of observed occurrences at the reply level, `eligible` counts completed replies for that measure and `scheduled` counts all positions to which the measure applies. Literal question-mark totals have a separate field.

## Collection conditions

The [launcher](execute.py) verifies the byte length and SHA-256 digest of each Q4_K_M GGUF before starting llama.cpp with four slots, a total context setting of 8,192 and the model chat template. The [configuration list](models.json) preserves repository, filename, revision, size and digest. This package contains no model weights.

The [collector](harness.py) sends one user message per request to a loopback Chat Completions endpoint with four concurrent workers. Each request specifies temperature zero, a 128-token ceiling and no streaming. The client supplies no extra system message, prior turns, decoding grammar, external stop string or model-request retry. The run uses NVIDIA L4 hardware on Hugging Face Jobs. Quantization, the server template, runtime and token limit can all influence the recorded output.

Input SHA-256 · `9cad9163c58e2123b83c9991633e1346af31948df59794bc1850570f2b102b55`

To collect a fresh transcript against an already running compatible local server, supply the exact model alias and revision, and choose a new output filename. The launcher is included for inspection and uses temporary names, including `model.gguf`, which it deletes. Use a separate empty working directory if running that launcher.

```sh
python3 -I -B harness.py --bundle inputs.json --model "$MODEL_ALIAS" --revision "$MODEL_REVISION" --jobs 4 > new-run.jsonl
```

A new generation may differ from the archive. The study covers these prompts and configurations only. The bilingual question study and the earlier P23 decision-pair study use different requests and output limits. Their denominators remain separate.
