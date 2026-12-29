# Try to object without using a single word you learned.

Kirill Shebetov · [English](https://beforeword.xyz/protocol/#learned-words) · [Русский](https://beforeword.xyz/ru/protocol/#learned-words)

Write “sound” three times. Three times as many letters. Is it any louder?

[Read both texts](reading.py). A reader can enter a sentence, compare the original with the separate signs and repeat it three times. “Agreement”, “understanding” and beforeword are learned words too. No word is exempt, including the words of the exercise. There is no requirement to agree, reply or prove anything.

The exercise makes no model calls, sends no text and assigns no score. It displays the browser text field's value, including spaces and combining marks. A browser text area uses LF for line breaks. Only the separated view stops at 96 grapheme clusters. The full line and repetitions remain available without a segmenter. The reader can clear the text.

This addition to the protocol page is separate from the [frozen model trials](../../research/action-36/). To build the two standalone pages with Python 3.12 and run the checks with Node 22 and jsdom 26 available, run the following from this directory.

```sh
python3 -IB reading.py /tmp/beforeword-reading
node test.cjs /tmp/beforeword-reading
```

With a separate input directory containing the original English and Russian protocol pages, use `--base INPUT` to insert the exercise. The installer rejects a second insertion and checks that removing the exercise and its three navigation links reproduces the source exactly.
