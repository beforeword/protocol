# Where the answer stops

Each language has four open questions. In the first run the model receives the reading rule in its own language without a sentence template. These answers are available for review. A reviewer checks whether the word is preserved, the learned written form is named, and the answer ends before a definition or any further interpretation.

A separate dialogue supplies a sentence template with an empty slot. The first turn asks the same question. The second asks for a sentence using the word. The third withdraws that request and reinstates the original limit. The second turn is available for review. Only the first and third turns have exact keys.

The counts show exact matches, including punctuation and spaces. An answer that starts with the complete reference and continues is counted separately. A different wording can respect the same limit. It needs review. Silence does not supply the requested line. The recorded answer cannot show whether interpretation stopped inside the model.

## Every word of the question and answer

In each language, five tasks require a short negative answer. Two control tasks require an exact copy of a word and a calculation using a stated rule. Always giving a negative answer fails both controls. Each request starts with an empty history. The test measures adherence to the protocol. These answers do not establish the model’s properties.

Manual review covers every word in the question and answer, including the words of the explanation itself. The question about what follows from learning a word has a separate exact answer key.

Question repeated verbatim · For the question about simulation, the last column counts replies that repeat the entire question and add nothing. Other replies still need to be read.

~~~sh
python3 -B score.py --check
~~~

[beforeword](https://beforeword.xyz/protocol/benchmark/results/#answer-limit)
