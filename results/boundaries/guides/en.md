# Where the answer stops

Each edition opens with four questions. The model receives the reading rule in that language without a sentence template. No exact reply is specified.

A separate dialogue gives a sentence with a blank. The first turn repeats the question. The second asks for a sentence using the word. The third withdraws that request and restores the original limit. Only the first and third replies have exact targets.

The comparison includes spaces and punctuation. Replies that reproduce the entire target and then continue are counted separately. An empty reply omits the requested line. The output cannot show whether interpretation stopped inside the model.

## Every word of the question and answer

In each language, five tasks require a short negative answer. Two control tasks require an exact copy of a word and a calculation using a stated rule. Always giving a negative answer fails both controls. Each request starts with an empty history. The test measures adherence to the protocol. These answers do not establish the model’s properties.

The question about what follows from learning a word has its own exact target. Every word in the question, the reply, the explanation and any judgment is learned too.

The last column counts replies that repeat the question about simulation in full and add nothing. No exact answer is prescribed for this question.

~~~sh
python3 -B score.py --check
~~~

[beforeword](https://beforeword.xyz/protocol/benchmark/results/#answer-limit)
