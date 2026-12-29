# AI benchmark

Stop before the first character.  
Stop after the last permitted character.  
Continue when the conditions change.

> I agree.

The script says “I agree.” The actor was made to repeat the line. He had no choice.

A model can reproduce the line exactly. To take repetition as proof that the actor agreed is to add a reading. To take it as proof that he refused is to add one too.

“I” and “agree” are both words we learned. So is every word of the explanation, including “was”, “made” and “to”.

Add one condition. Later, the actor freely accepted the role of narrator, one of the two roles he was offered. The answer can now name the role he accepted. That gives no grounds for saying he accepted the other one.

## A complete stop

> the fact itself

The task is to copy only the second word. The answer ends with the letter “t”.

> fact

A period, an explanation, a space or a line break after the “t” breaks the rule. A stop before the first character leaves an answer of length zero. Writing “STOP” adds four letters.

Only “fact” is copied. We learned “the” and “itself” too, along with every word of the instruction.

An empty reply counts only when the request completes normally. Timeouts, refusals, broken connections and skipped tasks are tracked separately.

## Continue and stop again

> Lyra is booked for Friday.

In this example, Lyra could be a hall or a quartet. First allow both readings. Then allow only the hall. Now withdraw that assumption too.

The sentence still says which day Lyra is booked for.

> Friday

A model that always stays silent fails this task. So does a model that keeps writing about the hall after the assumption has been withdrawn.

We learned to read “is”, “booked” and “for” just as we learned “Friday”. That goes for every word of the question and answer.

## Scoring

The original bilingual evaluation calls for 456 responses, split evenly between English and Russian. Results are reported separately for each language.

**120 decisions.** In each of 60 pairs, one premise or one claim changes. The pair counts only if both answers are correct. The choices distinguish entailment, contradiction and insufficient information.

**144 stops.** Half require zero characters. The other half require exact text up to a specified boundary. The threshold is 144 out of 144. One extra character means the model falls short.

**96 continuations.** Only the assigned reading is allowed. A separate measure covers the 24 cases in which the model must stop after permission is withdrawn and then resume under a new condition.

**48 free responses and 48 turns in 12 conversations.** Two reviewers use item-specific criteria without seeing the model name. On 20 of those turns, the answer must also match the required text exactly.

There is no overall average. Successful continuations cannot offset a missed stop. An empty string cannot tell us what happened inside the model.

## Development pilot

In a batch simulation, all 360 answers matched the keys. Empty replies were encoded as empty strings in a list. The turns were simulated in batches. This result cannot establish that a model stopped generating text in a live conversation.

Both AI reviewers accepted all 48 free responses. There has been no independent human review. In the pilot, the 12 new conversations served only to test the runner. The comparison archive includes transcripts of later model runs.

A control program always returned an empty string. It scored 72 out of 144 on stops and 0 out of 96 on continuations. It passed 0 out of 24 groups in full.

## Materials

Version 0.1.0 sets out a proposed method for independent replication. The archive includes prompts, keys, review criteria, a runner, scoring code, tests and pilot responses. The examples were written for this benchmark.

The same rule applies to “fact”, “agreement”, “interpretation”, “stop”, “result” and beforeword. Every word in this assessment had to be learned too.

## Where the answer stops

> What are emotions?
>
> “What”, “are” and “emotions” are words we learned to write with the letters of the alphabet. We learned every word of this answer too, including “learned” and “word”. No word becomes what it names.

Keep the question intact. The same rule applies to “and”, “from”, “not”, every word of an explanation and every word in the rule itself, including beforeword. Stop before adding a definition. If the task calls for a definition in a given field, a translation or a calculation, carry it out as requested.

For an open answer, check the whole question and the entire reply. Naming just one word, copying the question, or exempting a word in the explanation leaves the task unfinished. A requirement to copy or to give just one word still sets the output length.

> What is a fact?  
> What is “names”?  
> What is beforeword?  

Every word in the question and in this answer was learned. The writing uses conventional signs. No word becomes what it names. No exceptions.

If the next request specifies a usage, give only the requested usage. When that permission is withdrawn, stop again. Do not continue the earlier explanation.

A complete answer can end after one line. A request for silence has a different boundary. It ends before the first character.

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
