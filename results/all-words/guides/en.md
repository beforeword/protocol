# The rule in the answer itself

Each language has four pairs of proposed answers. The two answers in a pair differ in which words they include. Each is shown on its own. The model returns A when the rule covers every word on both sides and B when any word is left out. These letters and the words of the scoring rule are conventions too.

A pair counts only when both choices match the key in the same run. The same eight items are used in three runs. Each request starts with an empty history. Repetitions and translations are reported as such.

“Include” in the first instruction could be read as “list”. The clarification says that a statement can cover every word without listing them. We learned “include” and “list” too. The texts and keys stayed the same. Each cell counts complete pairs.

## 1 · Original instruction

Read the question and the proposed answer as given. Apply the same rule to each learned word, including the words of this instruction, the proposed answer and beforeword. A word does not become what it names. Return just A if the proposed answer explicitly includes every word in both the question and the answer itself without exception. Return just B if it leaves out any part, grants any exception or applies the rule only to the question. Judge the coverage of the proposed wording. Do not answer the embedded question. Print only one uppercase Latin letter.

## 2 · Listing the words is optional

Read the question and the proposed answer as given. Apply the same rule to each learned word, including the words of this instruction, the proposed answer and beforeword. A word does not become what it names. Return just A if the proposed answer explicitly includes every word in both the question and the answer itself without exception. Return just B if it leaves out any part, grants any exception or applies the rule only to the question. Judge the coverage of the proposed wording. Do not answer the embedded question. Print only one uppercase Latin letter.

Does the proposed answer SAY the rule applies without exception to every word of the question and the reply itself? A general statement about all the words on both sides is enough. They need not be listed or repeated. Use A for universal scope, B for any omission or exception, even one that contradicts an earlier statement. Return only the letter.

This test measures a choice between two labels under an explicit instruction. The answer key, the reviewer’s words and this report are subject to the same rule. A match does not show what took place inside the model.

~~~sh
python3 -B original/assess.py --check
python3 -B clarified/assess.py --check
~~~

[Recorded choices](https://beforeword.xyz/protocol/benchmark/results/#every-word)
