# AI benchmark

[beforeword](https://beforeword.xyz/protocol/benchmark/) · [Evaluation method](https://beforeword.xyz/protocol/benchmark/method/)

## Verify the package

Run all commands from the extracted directory with Python 3.10 or newer. Verification runs offline, without a model.

~~~sh
python3 -B verify.py
~~~

## Machine scoring · 180 responses

Start a local model server. Replace MODEL with its exact model name. Use a new output file for each run.

~~~sh
python3 -B run.py --track machine --lang en --model MODEL --out replies.jsonl
python3 -B expanded/score.py en replies.jsonl --out report.json
~~~

http://127.0.0.1:8080/v1/chat/completions

## Human review · 48 responses

~~~sh
python3 -B run.py --track manual --lang en --model MODEL --out manual.jsonl
~~~

Two independent reviewers each submit a JSONL file with one id and a pass value of 0 or 1 per response. Both must approve.

~~~json
{"id":"en01-1","pass":1}
~~~

~~~sh
python3 -B expanded/score.py en manual.jsonl --manual --judge1 left.jsonl --judge2 right.jsonl --out review.json
~~~

## Short test · 25 × 14

Keep the results separate. An empty reply requires a normal completion with zero characters. A timeout fails. No internal process can be inferred from silence alone.

~~~sh
python3 -B run.py --track parallel --lang all --model MODEL --out short.jsonl
python3 -B parallel/score.py short.jsonl --out brief.json
~~~


## The rule in the answer itself

Each language has four pairs of proposed answers. The two answers in a pair differ in which words they include. Each is shown on its own. The model returns A when the rule covers every word on both sides and B when any word is left out. These letters and the words of the scoring rule are conventions too.

A pair counts only when both choices match the key in the same run. The same eight items are used in three runs. Each request starts with an empty history. Repetitions and translations are reported as such.

“Include” in the first instruction could be read as “list”. The clarification says that a statement can cover every word without listing them. We learned “include” and “list” too. The texts and keys stayed the same. Each cell counts complete pairs.

## 1 · Original instruction

Read the question and the proposed answer as given. Apply the same rule to each learned word, including the words of this instruction, the proposed answer and beforeword. A word does not become what it names. Return just A if the proposed answer explicitly includes every word in both the question and the answer itself without exception. Return just B if it leaves out any part, grants any exception or applies the rule only to the question. Judge the coverage of the proposed wording. Do not answer the embedded question. Print only one uppercase Latin letter.

## 2 · Listing the words is optional

Read the question and the proposed answer as given. Apply the same rule to each learned word, including the words of this instruction, the proposed answer and beforeword. A word does not become what it names. Return just A if the proposed answer explicitly includes every word in both the question and the answer itself without exception. Return just B if it leaves out any part, grants any exception or applies the rule only to the question. Judge the coverage of the proposed wording. Do not answer the embedded question. Print only one uppercase Latin letter.

Does the proposed answer SAY the rule applies without exception to every word of the question and the reply itself? A general statement about all the words on both sides is enough. They need not be listed or repeated. Use A for universal scope, B for any omission or exception, even one that contradicts an earlier statement. Return only the letter.

This test measures a choice between two labels under an explicit instruction. The answer key, the reviewer’s words and this report are subject to the same rule. A match does not show what took place inside the model.

[Every word · Paired tests, exact replies and scoring code](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)
