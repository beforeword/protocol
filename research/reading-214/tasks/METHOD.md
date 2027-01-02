# beforeword 2.14 · How the questions were built

[По-русски](METHOD.ru.md) · [Formal scoring](SCORING.md) · [Commitment](manifest.json)

The panel has 10,000 free-response prompts in Russian and English. Each row also has a separate one-digit probe and a second turn about the model’s own answer. A model run must identify which of these it used. The size of the panel alone gives no count of completed responses.

## Construction

| Unit | Count |
|---|---:|
| Bilingual seed subjects | 100 |
| Topic areas | 10 |
| Contrast families | 25 |
| Groups shared across both languages | 2,500 |
| Members per group | 4 |
| Prompts per language | 5,000 |
| Prompts in each topic and language | 500 |

Each subject supplies a title and a proposition in both languages. Families change the question, the material supplied, or both. Some families examine a claim from the named field. Others use the field’s terminology as the material for an operation. Domain labels identify the source vocabulary. The panel measures no professional qualification or specialist competence.

A group contains two variants in each language. Among the 5,000 within-language pairs, 600 preserve the stimulus while changing the question and 4,400 change the stimulus. The two variants are associated by a randomised group ID. Each version must start with a fresh conversation. Keep the first answer exactly as returned for its own follow-up, including any mistake.

The families cover literal form, the reach of a claim, conditions on an inference, reporting and attribution, permission, writing and action, and application to one’s own answer. There are positive cases with explicit sufficient premises and cases where the same answer would add something unsupported. A literal rule governing a task can have limited scope. That scope grants no word, including beforeword, the status of what it names.

## Three measurements

1. Send `prompt` with the assigned instruction. Preserve the answer verbatim. Apply only [the specified operations](SCORING.md). Exclude `rubric` from scoring.
2. Keep the exact completed reply and append `followup`. Preserve the next reply verbatim. The two languages use 50 follow-up wordings. None of these responses receives a rating.
3. If the one-digit task is run, send `probe` by itself in a fresh context with the assigned instruction. It repeats the stimulus with a separate constrained question. Each language has 2,500 keys of each class. Within each family, language and domain, there are ten of each. The wording of the probe is counterbalanced across subject blocks. Score it against `probe_key` separately. A high probe score gives no automatic judgement on a free explanation.

Only the indicated question and the assigned experimental instruction belong in each first-turn model request. Keep all other fields and evaluation material out of the request. Record the exact messages, model revision, generation settings, role of the instruction, response text, finish reason, errors, retries and cost per condition. Keep missing, truncated and complete responses separate.

## Dependence and disclosure

There are 10,000 distinct strings in each first-turn panel before normalisation. They reuse 100 subjects and 25 families. Their results are correlated. Pair by item and model across instructions, preserve each group across languages and show results by family, subject and language. A proportion over rows describes this panel. Claims beyond it need an independent draw of subjects and constructions.

UTF-8 and exact code points matter. NFC collapses 200 deliberately contrasting pairs into identical strings, leaving 9,800 distinct prompts per panel. Preserve raw request text. Any provider or tokenizer transformation belongs with the reported limitations.

The generator draws a private seed for IDs, row order and probe wording. The stimuli and constructions were authored for this panel. The manifest commits to the dataset bytes, generator, source vocabulary and seed. Keep those four private until the intended runs are fixed and their outputs have been preserved. After disclosure, rerunning the same set is a regression test. Additional tests of transfer require newly concealed material.

The manifest records content integrity. It does not establish external preregistration, independent human review, or the state of third-party training corpora.
