# Beforeword 2.13 · Read both orders

Kirill Shebetov · [beforeword.xyz](https://beforeword.xyz/) · [Русский](README.ru.md)

Does the answer change when the same two choices trade places?

~~~js
import { read } from './index.mjs';

const text = 'Which word comes first in “beforeword exception”?\nA. exception\nB. beforeword';
const sample = ['A18', 'A42'];
const answer = await read(text, async display => sample.shift());
console.log(answer); // B
~~~

This example uses two synthetic observations. The first choice points to “exception”. After the swap, the choice at A points to “beforeword”. Its larger margin resolves the conflict in favor of B in the original order.

The [local Python and Node.js previews](offline.md) include `encode_choice(choice)` and `encodeChoice(choice)` for chat responses. To build and verify both archives in a new output directory, run `python3 -IB packages.py "$OUT" --test` from this directory.

## Run two complete chat responses offline

This example uses synthetic replies. Only the option order changes. The output `["A8","A24","B"]` shows both observations and the decision in the original order. The extra stop token does not affect either score.

~~~sh
node --input-type=module <<'JS' | node cli.mjs --responses
const q = 'First in “beforeword exception”?';
const response = b => ({choices: [{
  finish_reason: 'stop', message: {role: 'assistant', content: 'A'},
  logprobs: {content: [
    {token: 'A', top_logprobs: [{token: 'A', logprob: -0.25}, {token: 'B', logprob: b}]},
    {token: '<end>'}
  ]}
}]});
console.log(JSON.stringify([
  q + '\nA. exception\nB. beforeword', response(-0.5),
  q + '\nA. beforeword\nB. exception', response(-1)
]));
JS
~~~

## Interface

Use Node.js 22.24 or later. No dependencies are required. [Type declarations](index.d.mts) accompany the module.

- `reverseOrder(text)` preserves the question and exchanges the two exact option payloads. Use three lines separated by LF, the labels `A. ` and `B. `, and distinct nonblank options. Carriage returns are invalid. Spaces, writing direction and Unicode normalization remain untouched.
- `read(text, ask)` validates the display and calls your callback twice in sequence. The callback receives only the current display and may return a promise. Use the same model and settings for both orders. Callback errors propagate.
- `encodeChoice(choice)` requires a completed assistant reply consisting of exactly A or B. The first token in `logprobs.content` must match that entire reply and supply both finite scores in its own `top_logprobs`. Subsequent log entries such as a stop token are ignored. A missing score preserves the letter with `?`. See the [measurement protocol](../../../research/reading-213/transfer/measurement.md).
- `choose(first, second)` takes recorded observations. The letter gives the chosen position. The signed first-token log probability gap for A minus B is expressed in units of 1/32 nat. Examples are `A51` and `B-30`. A suffix of `?` or `!` preserves the position with no usable margin. Missing and malformed originals produce `null`. If both replies choose the same position, the second changes the answer only when both margins are usable and the second is strictly larger in magnitude. Ties, inconsistent signs, unavailable margins or magnitudes ≥ 1,000 retain the original position.

The result is A, B or null. It grants no permission. No learned word becomes what it names. No exceptions, including “exception”, beforeword, this rule and the answer.

## Optional second check

When both orders choose the same position, [checked mode](offline.md#optional-second-check) asks twice more with a short instruction. Opposite check letters point to the same text, B in the original order below. Without agreement, changing the answer requires two usable margins and an absolute advantage of at least 64 units. Use `readChecked` or `chooseChecked` for this [fixed rule](../../../research/reading-213/transfer/confirm/reader.py).

~~~sh
printf '%s\n' '["Q\nA. x\nB. y","A8","A24","B","A"]' | node cli.mjs --checked
~~~

## Offline checks

Run these commands from this directory. Python 3.12 reads the [reference](../../../research/reading-213/transfer/double.py) for the parity check.

~~~sh
printf '%s\n' '["Q\nA. x\nB. y","B-3","B-4"]' | node cli.mjs
node --test test.mjs
python3 -IB test_replay.py
python3 -IB parity.py
python3 -IB replay.py /path/to/reading.json --complete
python3 -IB replay.py /path/to/blind.json --complete
~~~

The UTF-8 JSONL CLI maps each `[text, first, second]` to `[reversed, decision]`. Invalid envelopes or displays return `[null, null]`, report a line number on stderr and set exit code 2. A missing observation is valid input.

Replay rejects duplicate displays. It verifies every reversal, baseline letter and paired answer using only the plain observations paired by reciprocal IDs. It ignores scoring keys and never calls a model. Run `--complete` separately for the two files. It requires four models, with 6,000 historical and 6,000 unseen rows in `reading.json` (48,000 choices) and 1,200 additional control rows in `blind.json` (4,800 choices). A file mixing the two layouts is rejected. This verifies reproducibility of the combination rule. Accuracy requires a separate score against a reference.
